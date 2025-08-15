import axios from 'axios';
import { parseString } from 'xml2js';
import * as cheerio from 'cheerio';

export interface ArxivPaper {
  id: string;
  title: string;
  authors: string[];
  abstract: string;
  categories: string[];
  published: string;
  updated: string;
  pdfUrl: string;
  summary: string;
}

export interface SearchOptions {
  query?: string;
  maxResults?: number;
  start?: number;
  sortBy?: 'relevance' | 'lastUpdatedDate' | 'submittedDate';
  sortOrder?: 'ascending' | 'descending';
}

export class ArxivAPI {
  private baseUrl = 'http://export.arxiv.org/api/query';
  private pdfBaseUrl = 'https://arxiv.org/pdf/';

  /**
   * 搜索arXiv论文
   */
  async searchPapers(options: SearchOptions): Promise<ArxivPaper[]> {
    const params = new URLSearchParams();
    
    if (options.query) {
      params.append('search_query', options.query);
    }
    
    params.append('start', (options.start || 0).toString());
    params.append('max_results', (options.maxResults || 10).toString());
    params.append('sortBy', options.sortBy || 'relevance');
    params.append('sortOrder', options.sortOrder || 'descending');

    try {
      const response = await axios.get(`${this.baseUrl}?${params.toString()}`);
      return await this.parseArxivResponse(response.data);
    } catch (error) {
      console.error('Error searching arXiv:', error);
      throw new Error(`Failed to search arXiv: ${error}`);
    }
  }

  /**
   * 根据ID获取论文详情
   */
  async getPaperById(id: string): Promise<ArxivPaper | null> {
    const params = new URLSearchParams({
      id_list: id
    });

    try {
      const response = await axios.get(`${this.baseUrl}?${params.toString()}`);
      const papers = await this.parseArxivResponse(response.data);
      return papers.length > 0 ? papers[0] : null;
    } catch (error) {
      console.error('Error fetching paper by ID:', error);
      throw new Error(`Failed to fetch paper: ${error}`);
    }
  }

  /**
   * 获取论文的PDF下载链接
   */
  getPdfUrl(paperId: string): string {
    return `${this.pdfBaseUrl}${paperId}.pdf`;
  }

  /**
   * 解析arXiv API响应
   */
  private parseArxivResponse(xmlData: string): Promise<ArxivPaper[]> {
    return new Promise((resolve, reject) => {
      parseString(xmlData, (err, result) => {
        if (err) {
          reject(err);
          return;
        }

        try {
          const entries = result.feed.entry || [];
          const papers: ArxivPaper[] = entries.map((entry: any) => {
            const authors = Array.isArray(entry.author) 
              ? entry.author.map((author: any) => author.name[0])
              : [entry.author.name[0]];

            const categories = Array.isArray(entry.category)
              ? entry.category.map((cat: any) => cat.$.term)
              : [entry.category.$.term];

            return {
              id: entry.id[0].replace('http://arxiv.org/abs/', ''),
              title: entry.title[0].trim(),
              authors,
              abstract: entry.summary[0].trim(),
              categories,
              published: entry.published[0],
              updated: entry.updated[0],
              pdfUrl: this.getPdfUrl(entry.id[0].replace('http://arxiv.org/abs/', '')),
              summary: entry.summary[0].trim()
            };
          });

          resolve(papers);
        } catch (error) {
          reject(error);
        }
      });
    });
  }

  /**
   * 获取论文的HTML页面内容（用于提取更多信息）
   */
  async getPaperHtml(paperId: string): Promise<string> {
    try {
      const response = await axios.get(`https://arxiv.org/abs/${paperId}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching paper HTML:', error);
      throw new Error(`Failed to fetch paper HTML: ${error}`);
    }
  }

  /**
   * 从HTML页面提取额外信息
   */
  async extractAdditionalInfo(paperId: string): Promise<any> {
    try {
      const html = await this.getPaperHtml(paperId);
      const $ = cheerio.load(html);
      
      const additionalInfo: any = {};
      
      // 提取DOI
      const doiElement = $('a[href*="doi.org"]');
      if (doiElement.length > 0) {
        additionalInfo.doi = doiElement.attr('href');
      }

      // 提取引用信息
      const citations = $('.citation').text();
      if (citations) {
        additionalInfo.citations = citations.trim();
      }

      // 提取相关论文
      const relatedPapers = $('.related-papers a').map((_, el) => {
        const href = $(el).attr('href');
        const text = $(el).text();
        return { href, text };
      }).get();

      if (relatedPapers.length > 0) {
        additionalInfo.relatedPapers = relatedPapers;
      }

      return additionalInfo;
    } catch (error) {
      console.error('Error extracting additional info:', error);
      return {};
    }
  }
}
