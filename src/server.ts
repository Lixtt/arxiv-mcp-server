import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
  ListResourcesRequestSchema,
  ReadResourceRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';
import { ArxivAPI, ArxivPaper, SearchOptions } from './services/arxiv-api.js';
import { DownloadService, DownloadOptions } from './services/download-service.js';
import { PaperAnalysisService, AnalysisOptions } from './services/paper-analysis-service.js';
import * as path from 'path';

class ArxivMCPServer {
  private server: Server;
  private arxivAPI: ArxivAPI;
  private downloadService: DownloadService;
  private analysisService: PaperAnalysisService;

  constructor() {
    this.server = new Server(
      {
        name: 'arxiv-mcp-server',
        version: '1.0.0',
      }
    );

    this.arxivAPI = new ArxivAPI();
    this.downloadService = new DownloadService();
    this.analysisService = new PaperAnalysisService();

    this.setupToolHandlers();
    this.setupResourceHandlers();
  }

  private setupToolHandlers() {
    // 搜索论文工具
    this.server.setRequestHandler(ListToolsRequestSchema, async () => {
      return {
        tools: [
          {
            name: 'search_papers',
            description: '搜索arXiv论文',
            inputSchema: {
              type: 'object',
              properties: {
                query: {
                  type: 'string',
                  description: '搜索查询字符串',
                },
                maxResults: {
                  type: 'number',
                  description: '最大结果数量 (默认: 10)',
                  default: 10,
                },
                start: {
                  type: 'number',
                  description: '起始位置 (默认: 0)',
                  default: 0,
                },
                sortBy: {
                  type: 'string',
                  enum: ['relevance', 'lastUpdatedDate', 'submittedDate'],
                  description: '排序方式',
                  default: 'relevance',
                },
                sortOrder: {
                  type: 'string',
                  enum: ['ascending', 'descending'],
                  description: '排序顺序',
                  default: 'descending',
                },
              },
              required: ['query'],
            },
          },
          {
            name: 'get_paper_by_id',
            description: '根据ID获取论文详情',
            inputSchema: {
              type: 'object',
              properties: {
                paperId: {
                  type: 'string',
                  description: 'arXiv论文ID (例如: 2301.12345)',
                },
              },
              required: ['paperId'],
            },
          },
                      {
              name: 'download_paper',
              description: '下载论文PDF',
              inputSchema: {
                type: 'object',
                properties: {
                  paperId: {
                    type: 'string',
                    description: 'arXiv论文ID',
                  },
                  outputDir: {
                    type: 'string',
                    description: '输出目录 (默认: ./downloads)',
                    default: './downloads',
                  },
                  filename: {
                    type: 'string',
                    description: '文件名 (默认: {paperId}.pdf 或 {title}_{paperId}.pdf)',
                  },
                  overwrite: {
                    type: 'boolean',
                    description: '是否覆盖已存在的文件',
                    default: false,
                  },
                  includeTitle: {
                    type: 'boolean',
                    description: '是否在文件名中包含论文标题',
                    default: true,
                  },
                  organizeByPaper: {
                    type: 'boolean',
                    description: '是否按论文组织文件结构（每篇论文一个目录）',
                    default: true,
                  },
                },
                required: ['paperId'],
              },
            },
          {
            name: 'batch_download_papers',
            description: '批量下载论文',
            inputSchema: {
              type: 'object',
              properties: {
                paperIds: {
                  type: 'array',
                  items: { type: 'string' },
                  description: '论文ID列表',
                },
                outputDir: {
                  type: 'string',
                  description: '输出目录',
                  default: './downloads',
                },
                overwrite: {
                  type: 'boolean',
                  description: '是否覆盖已存在的文件',
                  default: false,
                },
              },
              required: ['paperIds'],
            },
          },
          {
            name: 'list_downloaded_papers',
            description: '列出已下载的论文',
            inputSchema: {
              type: 'object',
              properties: {
                outputDir: {
                  type: 'string',
                  description: '下载目录',
                  default: './downloads',
                },
              },
            },
          },
          {
            name: 'get_paper_additional_info',
            description: '获取论文的额外信息（DOI、引用等）',
            inputSchema: {
              type: 'object',
              properties: {
                paperId: {
                  type: 'string',
                  description: 'arXiv论文ID',
                },
              },
              required: ['paperId'],
            },
          },
          {
            name: 'save_paper_summary',
            description: '保存论文总结（由AI模型生成的分析结果）',
            inputSchema: {
              type: 'object',
              properties: {
                paperId: {
                  type: 'string',
                  description: 'arXiv论文ID',
                },
                title: {
                  type: 'string',
                  description: '论文标题',
                },
                summary: {
                  type: 'string',
                  description: 'AI生成的总结内容',
                },
                outputDir: {
                  type: 'string',
                  description: '输出目录 (默认: ./papers)',
                  default: './papers',
                },
                language: {
                  type: 'string',
                  enum: ['zh', 'en'],
                  description: '文档语言',
                  default: 'zh',
                },
              },
              required: ['paperId', 'title', 'summary'],
            },
          },
          {
            name: 'save_paper_analysis',
            description: '保存论文详细分析（由AI模型生成的分析结果）',
            inputSchema: {
              type: 'object',
              properties: {
                paperId: {
                  type: 'string',
                  description: 'arXiv论文ID',
                },
                title: {
                  type: 'string',
                  description: '论文标题',
                },
                analysis: {
                  type: 'string',
                  description: 'AI生成的详细分析内容',
                },
                outputDir: {
                  type: 'string',
                  description: '输出目录 (默认: ./papers)',
                  default: './papers',
                },
                language: {
                  type: 'string',
                  enum: ['zh', 'en'],
                  description: '文档语言',
                  default: 'zh',
                },
              },
              required: ['paperId', 'title', 'analysis'],
            },
          },
          {
            name: 'save_custom_analysis',
            description: '保存自定义分析（由AI模型生成的分析结果）',
            inputSchema: {
              type: 'object',
              properties: {
                paperId: {
                  type: 'string',
                  description: 'arXiv论文ID',
                },
                title: {
                  type: 'string',
                  description: '论文标题',
                },
                analysis: {
                  type: 'string',
                  description: 'AI生成的分析内容',
                },
                analysisType: {
                  type: 'string',
                  description: '分析类型（如：技术分析、创新点分析等）',
                },
                outputDir: {
                  type: 'string',
                  description: '输出目录 (默认: ./papers)',
                  default: './papers',
                },
                language: {
                  type: 'string',
                  enum: ['zh', 'en'],
                  description: '文档语言',
                  default: 'zh',
                },
              },
              required: ['paperId', 'title', 'analysis', 'analysisType'],
            },
          },
          {
            name: 'list_analysis_files',
            description: '列出已保存的分析文件',
            inputSchema: {
              type: 'object',
              properties: {
                outputDir: {
                  type: 'string',
                  description: '分析文件目录',
                  default: './papers',
                },
              },
            },
          },
        ],
      };
    });

    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      const { name, arguments: args } = request.params;

      try {
        switch (name) {
          case 'search_papers':
            return await this.handleSearchPapers(args as SearchOptions);

          case 'get_paper_by_id':
            return await this.handleGetPaperById(args as { paperId: string });

          case 'download_paper':
            return await this.handleDownloadPaper(args as unknown as { paperId: string } & DownloadOptions);

          case 'batch_download_papers':
            return await this.handleBatchDownloadPapers(args as unknown as { paperIds: string[] } & DownloadOptions);

          case 'list_downloaded_papers':
            return await this.handleListDownloadedPapers(args as { outputDir?: string });

          case 'get_paper_additional_info':
            return await this.handleGetAdditionalInfo(args as { paperId: string });

          case 'save_paper_summary':
            return await this.handleSavePaperSummary(args as unknown as { paperId: string; title: string; summary: string } & AnalysisOptions);

          case 'save_paper_analysis':
            return await this.handleSavePaperAnalysis(args as unknown as { paperId: string; title: string; analysis: string } & AnalysisOptions);

          case 'save_custom_analysis':
            return await this.handleSaveCustomAnalysis(args as unknown as { paperId: string; title: string; analysis: string; analysisType: string } & AnalysisOptions);

          case 'list_analysis_files':
            return await this.handleListAnalysisFiles(args as unknown as { outputDir?: string });

          default:
            throw new Error(`Unknown tool: ${name}`);
        }
      } catch (error) {
        return {
          content: [
            {
              type: 'text',
              text: `Error: ${error instanceof Error ? error.message : String(error)}`,
            },
          ],
        };
      }
    });
  }

  private setupResourceHandlers() {
    this.server.setRequestHandler(ListResourcesRequestSchema, async () => {
      return {
        resources: [
          {
            uri: 'arxiv://papers',
            name: 'arXiv Papers',
            description: 'arXiv论文资源',
            mimeType: 'application/json',
          },
        ],
      };
    });

    this.server.setRequestHandler(ReadResourceRequestSchema, async (request) => {
      const { uri } = request.params;

      if (uri === 'arxiv://papers') {
        // 返回最近搜索的论文列表（这里可以扩展为缓存机制）
        return {
          contents: [
            {
              uri,
              mimeType: 'application/json',
              text: JSON.stringify({ message: 'Use search_papers tool to get paper data' }),
            },
          ],
        };
      }

      throw new Error(`Unknown resource: ${uri}`);
    });
  }

  private async handleSearchPapers(args: SearchOptions) {
    const papers = await this.arxivAPI.searchPapers(args);
    
    const papersText = papers.map(paper => 
      `ID: ${paper.id}\n标题: ${paper.title}\n作者: ${paper.authors.join(', ')}\n分类: ${paper.categories.join(', ')}\n发布时间: ${paper.published}\n摘要: ${paper.abstract}\nPDF链接: ${paper.pdfUrl}\n`
    ).join('\n---\n');

    return {
      content: [
        {
          type: 'text',
          text: `找到 ${papers.length} 篇论文:\n\n${papersText}`,
        },
      ],
    };
  }

  private async handleGetPaperById(args: { paperId: string }) {
    const paper = await this.arxivAPI.getPaperById(args.paperId);
    
    if (!paper) {
      return {
        content: [
          {
            type: 'text',
            text: `未找到论文: ${args.paperId}`,
          },
        ],
      };
    }

    const paperText = `ID: ${paper.id}\n标题: ${paper.title}\n作者: ${paper.authors.join(', ')}\n分类: ${paper.categories.join(', ')}\n发布时间: ${paper.published}\n更新时间: ${paper.updated}\n摘要: ${paper.abstract}\nPDF链接: ${paper.pdfUrl}`;

    return {
      content: [
        {
          type: 'text',
          text: paperText,
        },
      ],
    };
  }

  private async handleDownloadPaper(args: { paperId: string } & DownloadOptions) {
    // 如果启用了包含标题的选项，先获取论文信息
    let filename = args.filename;
    if (args.includeTitle && !filename) {
      try {
        const paper = await this.arxivAPI.getPaperById(args.paperId);
        if (paper) {
          filename = this.downloadService.generateSafeFilename(paper.title, args.paperId);
        }
      } catch (error) {
        console.error('Failed to get paper title for filename:', error);
        // 如果获取标题失败，使用默认文件名
        filename = `${args.paperId}.pdf`;
      }
    }

    const filePath = await this.downloadService.downloadPaper(args.paperId, {
      outputDir: args.outputDir,
      filename: filename,
      overwrite: args.overwrite,
      organizeByPaper: args.organizeByPaper,
    });

    const fileSize = await this.downloadService.getFileSize(filePath);
    const formattedSize = this.downloadService.formatFileSize(fileSize);

    return {
      content: [
        {
          type: 'text',
          text: `成功下载论文 ${args.paperId}\n文件路径: ${filePath}\n文件大小: ${formattedSize}`,
        },
      ],
    };
  }

  private async handleBatchDownloadPapers(args: { paperIds: string[] } & DownloadOptions) {
    const filePaths = await this.downloadService.downloadPapers(args.paperIds, {
      outputDir: args.outputDir,
      overwrite: args.overwrite,
    });

    return {
      content: [
        {
          type: 'text',
          text: `批量下载完成\n成功下载: ${filePaths.length}/${args.paperIds.length} 篇论文\n文件路径:\n${filePaths.join('\n')}`,
        },
      ],
    };
  }

  private async handleListDownloadedPapers(args: { outputDir?: string }) {
    const files = await this.downloadService.listDownloadedPapers(args.outputDir);
    
    if (files.length === 0) {
      return {
        content: [
          {
            type: 'text',
            text: '没有找到已下载的论文',
          },
        ],
      };
    }

    const filesText = files.map(file => {
      const paperId = file.replace('.pdf', '');
      return `- ${paperId}`;
    }).join('\n');

    return {
      content: [
        {
          type: 'text',
          text: `已下载的论文 (${files.length} 篇):\n${filesText}`,
        },
      ],
    };
  }

  private async handleGetAdditionalInfo(args: { paperId: string }) {
    const additionalInfo = await this.arxivAPI.extractAdditionalInfo(args.paperId);
    
    if (Object.keys(additionalInfo).length === 0) {
      return {
        content: [
          {
            type: 'text',
            text: `未找到论文 ${args.paperId} 的额外信息`,
          },
        ],
      };
    }

    const infoText = Object.entries(additionalInfo)
      .map(([key, value]) => `${key}: ${JSON.stringify(value)}`)
      .join('\n');

    return {
      content: [
        {
          type: 'text',
          text: `论文 ${args.paperId} 的额外信息:\n${infoText}`,
        },
      ],
    };
  }

  private async handleSavePaperSummary(args: { paperId: string; title: string; summary: string } & AnalysisOptions) {
    try {
      const filePath = await this.analysisService.saveSummary(
        args.paperId,
        args.title,
        args.summary,
        {
          outputDir: args.outputDir,
          language: args.language,
        }
      );

      return {
        content: [
          {
            type: 'text',
            text: `论文总结保存成功！\n\n论文: ${args.title}\n文件路径: ${filePath}`,
          },
        ],
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `保存论文总结时出错: ${error instanceof Error ? error.message : String(error)}`,
          },
        ],
      };
    }
  }

  private async handleSavePaperAnalysis(args: { paperId: string; title: string; analysis: string } & AnalysisOptions) {
    try {
      const filePath = await this.analysisService.saveDetailedAnalysis(
        args.paperId,
        args.title,
        args.analysis,
        {
          outputDir: args.outputDir,
          language: args.language,
        }
      );

      return {
        content: [
          {
            type: 'text',
            text: `论文分析保存成功！\n\n论文: ${args.title}\n文件路径: ${filePath}`,
          },
        ],
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `保存论文分析时出错: ${error instanceof Error ? error.message : String(error)}`,
          },
        ],
      };
    }
  }

  private async handleSaveCustomAnalysis(args: { paperId: string; title: string; analysis: string; analysisType: string } & AnalysisOptions) {
    try {
      const filePath = await this.analysisService.saveCustomAnalysis(
        args.paperId,
        args.title,
        args.analysis,
        args.analysisType,
        {
          outputDir: args.outputDir,
          language: args.language,
        }
      );

      return {
        content: [
          {
            type: 'text',
            text: `自定义分析保存成功！\n\n论文: ${args.title}\n分析类型: ${args.analysisType}\n文件路径: ${filePath}`,
          },
        ],
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `保存自定义分析时出错: ${error instanceof Error ? error.message : String(error)}`,
          },
        ],
      };
    }
  }

  private async handleListAnalysisFiles(args: { outputDir?: string }) {
    try {
      const files = await this.analysisService.listAnalysisFiles(args.outputDir);
      
      if (files.length === 0) {
        return {
          content: [
            {
              type: 'text',
              text: '没有找到已保存的分析文件',
            },
          ],
        };
      }

      const filesText = files.map(file => `- ${file}`).join('\n');

      return {
        content: [
          {
            type: 'text',
            text: `已保存的分析文件 (${files.length} 个):\n${filesText}`,
          },
        ],
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `列出分析文件时出错: ${error instanceof Error ? error.message : String(error)}`,
          },
        ],
      };
    }
  }

  async run() {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error('arXiv MCP Server started');
  }
}

// 启动服务器
const server = new ArxivMCPServer();
server.run().catch(console.error);
