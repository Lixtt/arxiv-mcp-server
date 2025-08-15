import axios from 'axios';
import * as fs from 'fs-extra';
import { createWriteStream } from 'fs';
import { promises as fsPromises } from 'fs';
import * as path from 'path';

export interface DownloadOptions {
  outputDir?: string;
  filename?: string;
  overwrite?: boolean;
  includeTitle?: boolean; // 是否在文件名中包含标题
  organizeByPaper?: boolean; // 是否按论文组织文件结构
}

export class DownloadService {
  private defaultOutputDir = './papers';

  /**
   * 下载论文PDF
   */
  async downloadPaper(paperId: string, options: DownloadOptions = {}): Promise<string> {
    const outputDir = options.outputDir || this.defaultOutputDir;
    await fs.ensureDir(outputDir);
    
    let filename = options.filename;
    if (!filename) {
      if (options.includeTitle) {
        // 需要获取论文标题，这里先使用默认格式，后续会通过API获取
        filename = `${paperId}.pdf`;
      } else {
        filename = `${paperId}.pdf`;
      }
    }
    
    const filePath = path.join(outputDir, filename);

    // 确保输出目录存在
    await fs.ensureDir(outputDir);

    // 检查文件是否已存在
    if (await fs.pathExists(filePath) && !options.overwrite) {
      throw new Error(`File already exists: ${filePath}. Use overwrite option to replace.`);
    }

    const pdfUrl = `https://arxiv.org/pdf/${paperId}.pdf`;

    try {
      console.log(`Downloading ${paperId} from ${pdfUrl}...`);
      
      const response = await axios({
        method: 'GET',
        url: pdfUrl,
        responseType: 'stream',
        timeout: 30000, // 30秒超时
        headers: {
          'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
      });

      // 检查响应状态
      if (response.status !== 200) {
        throw new Error(`Failed to download PDF: HTTP ${response.status}`);
      }

      // 检查内容类型
      const contentType = response.headers['content-type'];
      if (!contentType || !contentType.includes('application/pdf')) {
        throw new Error('Response is not a PDF file');
      }

      // 写入文件
      const writer = createWriteStream(filePath);
      response.data.pipe(writer);

      return new Promise((resolve, reject) => {
        writer.on('finish', () => {
          console.log(`Successfully downloaded: ${filePath}`);
          resolve(filePath);
        });
        writer.on('error', reject);
        response.data.on('error', reject);
      });

    } catch (error) {
      console.error('Error downloading PDF:', error);
      throw new Error(`Failed to download PDF for ${paperId}: ${error}`);
    }
  }

  /**
   * 批量下载论文
   */
  async downloadPapers(paperIds: string[], options: DownloadOptions = {}): Promise<string[]> {
    const results: string[] = [];
    const errors: string[] = [];

    console.log(`Starting batch download of ${paperIds.length} papers...`);

    for (const paperId of paperIds) {
      try {
        const filePath = await this.downloadPaper(paperId, options);
        results.push(filePath);
        console.log(`✓ Downloaded: ${paperId}`);
      } catch (error) {
        const errorMsg = `Failed to download ${paperId}: ${error}`;
        errors.push(errorMsg);
        console.error(`✗ ${errorMsg}`);
      }
    }

    console.log(`Batch download completed. Success: ${results.length}, Failed: ${errors.length}`);

    if (errors.length > 0) {
      console.error('Errors:', errors);
    }

    return results;
  }

  /**
   * 获取下载目录中的文件列表
   */
  async listDownloadedPapers(outputDir?: string): Promise<string[]> {
    const dir = outputDir || this.defaultOutputDir;
    
    try {
      if (!await fs.pathExists(dir)) {
        return [];
      }

      const files = await fsPromises.readdir(dir);
      return files.filter(file => file.endsWith('.pdf'));
    } catch (error) {
      console.error('Error listing downloaded papers:', error);
      return [];
    }
  }

  /**
   * 删除已下载的论文
   */
  async deletePaper(paperId: string, outputDir?: string): Promise<boolean> {
    const dir = outputDir || this.defaultOutputDir;
    const filePath = path.join(dir, `${paperId}.pdf`);

    try {
      if (await fs.pathExists(filePath)) {
        await fs.remove(filePath);
        console.log(`Deleted: ${filePath}`);
        return true;
      }
      return false;
    } catch (error) {
      console.error('Error deleting paper:', error);
      return false;
    }
  }

  /**
   * 获取文件大小
   */
  async getFileSize(filePath: string): Promise<number> {
    try {
      const stats = await fsPromises.stat(filePath);
      return stats.size;
    } catch (error) {
      console.error('Error getting file size:', error);
      return 0;
    }
  }

  /**
   * 格式化文件大小
   */
  formatFileSize(bytes: number): string {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  }

  /**
   * 生成安全的文件名
   */
  generateSafeFilename(title: string, paperId: string): string {
    // 清理标题，移除特殊字符，限制长度
    const cleanTitle = title
      .replace(/[<>:"/\\|?*]/g, '') // 移除Windows不允许的字符
      .replace(/\s+/g, '_') // 空格替换为下划线
      .substring(0, 100) // 限制长度
      .trim();
    
    return `${cleanTitle}_${paperId}.pdf`;
  }

  /**
   * 获取输出目录
   */
  private getOutputDir(paperId: string, options: DownloadOptions): string {
    const baseDir = options.outputDir || this.defaultOutputDir;
    
    if (options.organizeByPaper !== false) {
      // 按论文组织：papers/2301.12345/
      return path.join(baseDir, paperId);
    } else {
      // 传统组织：downloads/
      return baseDir;
    }
  }
}
