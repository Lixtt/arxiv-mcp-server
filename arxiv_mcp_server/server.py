"""
arXiv MCP Server
"""

import asyncio
import json
from typing import Any, Dict, List
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolRequest, CallToolResult, ListToolsRequest, ListToolsResult,
    Tool, TextContent
)

from .models import (
    SearchOptions, DownloadOptions, BatchDownloadOptions,
    SavePaperSummaryRequest, SavePaperAnalysisRequest, SaveCustomAnalysisRequest
)
from .services import ArxivAPI, DownloadService, PaperAnalysisService


class ArxivMCPServer:
    """arXiv MCP服务器"""
    
    def __init__(self):
        self.arxiv_api = ArxivAPI()
        self.download_service = DownloadService()
        self.analysis_service = PaperAnalysisService()
        
        # 创建MCP服务器
        self.server = Server("arxiv-mcp-server")
        
        # 注册工具处理器
        self._register_tool_handlers()
    
    def _register_tool_handlers(self):
        """注册工具处理器"""
        
        @self.server.list_tools()
        async def handle_list_tools() -> ListToolsResult:
            """列出可用工具"""
            return ListToolsResult(
                tools=[
                    Tool(
                        name="search_papers",
                        description="搜索arXiv论文",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "query": {
                                    "type": "string",
                                    "description": "搜索查询字符串"
                                },
                                "maxResults": {
                                    "type": "number",
                                    "description": "最大结果数量 (默认: 10)",
                                    "default": 10
                                },
                                "start": {
                                    "type": "number",
                                    "description": "起始位置 (默认: 0)",
                                    "default": 0
                                },
                                "sortBy": {
                                    "type": "string",
                                    "enum": ["relevance", "lastUpdatedDate", "submittedDate"],
                                    "description": "排序方式",
                                    "default": "relevance"
                                },
                                "sortOrder": {
                                    "type": "string",
                                    "enum": ["ascending", "descending"],
                                    "description": "排序顺序",
                                    "default": "descending"
                                }
                            },
                            "required": ["query"]
                        }
                    ),
                    Tool(
                        name="get_paper_by_id",
                        description="根据ID获取论文详情",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "paperId": {
                                    "type": "string",
                                    "description": "arXiv论文ID (例如: 2301.12345)"
                                }
                            },
                            "required": ["paperId"]
                        }
                    ),
                    Tool(
                        name="download_paper",
                        description="下载论文PDF",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "paperId": {
                                    "type": "string",
                                    "description": "arXiv论文ID"
                                },
                                "outputDir": {
                                    "type": "string",
                                    "description": "输出目录 (默认: ./papers)"
                                },
                                "filename": {
                                    "type": "string",
                                    "description": "文件名 (可选)"
                                },
                                "overwrite": {
                                    "type": "boolean",
                                    "description": "是否覆盖已存在的文件 (默认: false)"
                                },
                                "includeTitle": {
                                    "type": "boolean",
                                    "description": "是否在文件名中包含论文标题 (默认: true)"
                                }
                            },
                            "required": ["paperId"]
                        }
                    ),
                    Tool(
                        name="batch_download_papers",
                        description="批量下载论文PDF",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "paperIds": {
                                    "type": "array",
                                    "items": {"type": "string"},
                                    "description": "论文ID列表"
                                },
                                "outputDir": {
                                    "type": "string",
                                    "description": "输出目录 (默认: ./papers)"
                                },
                                "overwrite": {
                                    "type": "boolean",
                                    "description": "是否覆盖已存在的文件 (默认: false)"
                                }
                            },
                            "required": ["paperIds"]
                        }
                    ),
                    Tool(
                        name="list_downloaded_papers",
                        description="列出已下载的论文文件",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "outputDir": {
                                    "type": "string",
                                    "description": "下载目录 (默认: ./papers)"
                                }
                            }
                        }
                    ),
                    Tool(
                        name="get_paper_additional_info",
                        description="获取论文的额外信息",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "paperId": {
                                    "type": "string",
                                    "description": "arXiv论文ID"
                                }
                            },
                            "required": ["paperId"]
                        }
                    ),
                    Tool(
                        name="save_paper_summary",
                        description="保存论文总结",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "paperId": {
                                    "type": "string",
                                    "description": "arXiv论文ID"
                                },
                                "title": {
                                    "type": "string",
                                    "description": "论文标题"
                                },
                                "summary": {
                                    "type": "string",
                                    "description": "AI生成的总结内容"
                                },
                                "outputDir": {
                                    "type": "string",
                                    "description": "输出目录 (默认: ./papers)"
                                },
                                "language": {
                                    "type": "string",
                                    "enum": ["zh", "en"],
                                    "description": "文档语言 (默认: zh)"
                                }
                            },
                            "required": ["paperId", "title", "summary"]
                        }
                    ),
                    Tool(
                        name="save_paper_analysis",
                        description="保存论文详细分析",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "paperId": {
                                    "type": "string",
                                    "description": "arXiv论文ID"
                                },
                                "title": {
                                    "type": "string",
                                    "description": "论文标题"
                                },
                                "analysis": {
                                    "type": "string",
                                    "description": "AI生成的详细分析内容"
                                },
                                "outputDir": {
                                    "type": "string",
                                    "description": "输出目录 (默认: ./papers)"
                                },
                                "language": {
                                    "type": "string",
                                    "enum": ["zh", "en"],
                                    "description": "文档语言 (默认: zh)"
                                }
                            },
                            "required": ["paperId", "title", "analysis"]
                        }
                    ),
                    Tool(
                        name="save_custom_analysis",
                        description="保存自定义分析",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "paperId": {
                                    "type": "string",
                                    "description": "arXiv论文ID"
                                },
                                "title": {
                                    "type": "string",
                                    "description": "论文标题"
                                },
                                "analysis": {
                                    "type": "string",
                                    "description": "AI生成的分析内容"
                                },
                                "analysisType": {
                                    "type": "string",
                                    "description": "分析类型（如：技术分析、创新点分析等）"
                                },
                                "outputDir": {
                                    "type": "string",
                                    "description": "输出目录 (默认: ./papers)"
                                },
                                "language": {
                                    "type": "string",
                                    "enum": ["zh", "en"],
                                    "description": "文档语言 (默认: zh)"
                                }
                            },
                            "required": ["paperId", "title", "analysis", "analysisType"]
                        }
                    ),
                    Tool(
                        name="list_analysis_files",
                        description="列出已保存的分析文件",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "outputDir": {
                                    "type": "string",
                                    "description": "分析文件目录 (默认: ./papers)"
                                }
                            }
                        }
                    )
                ]
            )
        
        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> CallToolResult:
            """处理工具调用"""
            try:
                if name == "search_papers":
                    return await self._handle_search_papers(arguments)
                elif name == "get_paper_by_id":
                    return await self._handle_get_paper_by_id(arguments)
                elif name == "download_paper":
                    return await self._handle_download_paper(arguments)
                elif name == "batch_download_papers":
                    return await self._handle_batch_download_papers(arguments)
                elif name == "list_downloaded_papers":
                    return await self._handle_list_downloaded_papers(arguments)
                elif name == "get_paper_additional_info":
                    return await self._handle_get_paper_additional_info(arguments)
                elif name == "save_paper_summary":
                    return await self._handle_save_paper_summary(arguments)
                elif name == "save_paper_analysis":
                    return await self._handle_save_paper_analysis(arguments)
                elif name == "save_custom_analysis":
                    return await self._handle_save_custom_analysis(arguments)
                elif name == "list_analysis_files":
                    return await self._handle_list_analysis_files(arguments)
                else:
                    raise ValueError(f"Unknown tool: {name}")
            except Exception as e:
                return CallToolResult(
                    content=[TextContent(type="text", text=f"Error: {str(e)}")]
                )
    
    async def _handle_search_papers(self, arguments: Dict[str, Any]) -> CallToolResult:
        """处理搜索论文请求"""
        options = SearchOptions(
            query=arguments["query"],
            max_results=arguments.get("maxResults", 10),
            start=arguments.get("start", 0),
            sort_by=arguments.get("sortBy", "relevance"),
            sort_order=arguments.get("sortOrder", "descending")
        )
        
        papers = await self.arxiv_api.search_papers(options)
        
        result = {
            "papers": [paper.dict() for paper in papers],
            "total": len(papers)
        }
        
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
        )
    
    async def _handle_get_paper_by_id(self, arguments: Dict[str, Any]) -> CallToolResult:
        """处理获取论文详情请求"""
        paper = await self.arxiv_api.get_paper_by_id(arguments["paperId"])
        
        if paper:
            result = paper.dict()
        else:
            result = {"error": "Paper not found"}
        
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
        )
    
    async def _handle_download_paper(self, arguments: Dict[str, Any]) -> CallToolResult:
        """处理下载论文请求"""
        options = DownloadOptions(
            paper_id=arguments["paperId"],
            output_dir=arguments.get("outputDir", "./papers"),
            filename=arguments.get("filename"),
            overwrite=arguments.get("overwrite", False),
            include_title=arguments.get("includeTitle", True)
        )
        
        filepath = await self.download_service.download_paper(options)
        
        result = {
            "success": True,
            "filepath": filepath,
            "paper_id": arguments["paperId"]
        }
        
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
        )
    
    async def _handle_batch_download_papers(self, arguments: Dict[str, Any]) -> CallToolResult:
        """处理批量下载论文请求"""
        options = BatchDownloadOptions(
            paper_ids=arguments["paperIds"],
            output_dir=arguments.get("outputDir", "./papers"),
            overwrite=arguments.get("overwrite", False)
        )
        
        filepaths = await self.download_service.batch_download_papers(options)
        
        result = {
            "success": True,
            "filepaths": filepaths,
            "total_downloaded": len(filepaths),
            "total_requested": len(arguments["paperIds"])
        }
        
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
        )
    
    async def _handle_list_downloaded_papers(self, arguments: Dict[str, Any]) -> CallToolResult:
        """处理列出已下载论文请求"""
        output_dir = arguments.get("outputDir", "./papers")
        files = await self.download_service.list_downloaded_papers(output_dir)
        
        # 修复datetime序列化问题
        files_data = []
        for file in files:
            file_dict = file.dict()
            # 将datetime对象转换为ISO格式字符串
            if 'modified_time' in file_dict and file_dict['modified_time']:
                file_dict['modified_time'] = file_dict['modified_time'].isoformat()
            files_data.append(file_dict)
        
        result = {
            "files": files_data,
            "total": len(files)
        }
        
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
        )
    
    async def _handle_get_paper_additional_info(self, arguments: Dict[str, Any]) -> CallToolResult:
        """处理获取论文额外信息请求"""
        info = await self.arxiv_api.get_paper_additional_info(arguments["paperId"])
        
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(info, ensure_ascii=False, indent=2))]
        )
    
    async def _handle_save_paper_summary(self, arguments: Dict[str, Any]) -> CallToolResult:
        """处理保存论文总结请求"""
        request = SavePaperSummaryRequest(
            paper_id=arguments["paperId"],
            title=arguments["title"],
            summary=arguments["summary"],
            output_dir=arguments.get("outputDir"),
            language=arguments.get("language")
        )
        
        filepath = await self.analysis_service.save_paper_summary(request)
        
        result = {
            "success": True,
            "filepath": filepath,
            "paper_id": arguments["paperId"]
        }
        
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
        )
    
    async def _handle_save_paper_analysis(self, arguments: Dict[str, Any]) -> CallToolResult:
        """处理保存论文分析请求"""
        request = SavePaperAnalysisRequest(
            paper_id=arguments["paperId"],
            title=arguments["title"],
            analysis=arguments["analysis"],
            output_dir=arguments.get("outputDir"),
            language=arguments.get("language")
        )
        
        filepath = await self.analysis_service.save_paper_analysis(request)
        
        result = {
            "success": True,
            "filepath": filepath,
            "paper_id": arguments["paperId"]
        }
        
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
        )
    
    async def _handle_save_custom_analysis(self, arguments: Dict[str, Any]) -> CallToolResult:
        """处理保存自定义分析请求"""
        request = SaveCustomAnalysisRequest(
            paper_id=arguments["paperId"],
            title=arguments["title"],
            analysis=arguments["analysis"],
            analysis_type=arguments["analysisType"],
            output_dir=arguments.get("outputDir"),
            language=arguments.get("language")
        )
        
        filepath = await self.analysis_service.save_custom_analysis(request)
        
        result = {
            "success": True,
            "filepath": filepath,
            "paper_id": arguments["paperId"],
            "analysis_type": arguments["analysisType"]
        }
        
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
        )
    
    async def _handle_list_analysis_files(self, arguments: Dict[str, Any]) -> CallToolResult:
        """处理列出分析文件请求"""
        output_dir = arguments.get("outputDir", "./papers")
        files = await self.analysis_service.list_analysis_files(output_dir)
        
        # 处理datetime序列化问题
        files_data = []
        for file in files:
            file_dict = file.dict()
            # 将datetime对象转换为ISO格式字符串
            if 'created_time' in file_dict and file_dict['created_time']:
                file_dict['created_time'] = file_dict['created_time'].isoformat()
            files_data.append(file_dict)
        
        result = {
            "files": files_data,
            "total": len(files)
        }
        
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
        )
    
    async def run(self):
        """运行服务器"""
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                initialization_options={
                    "name": "arxiv-mcp-server",
                    "version": "1.0.0"
                }
            )
