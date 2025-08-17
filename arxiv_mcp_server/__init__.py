"""
arXiv MCP Server

一个功能强大的arXiv论文管理MCP (Model Context Protocol) 服务器，
支持搜索、下载、分析和管理arXiv论文。专为AI助手设计，让大模型能够高效地与arXiv平台交互。
"""

__version__ = "1.0.0"
__author__ = "arXiv MCP Team"
__license__ = "MIT"

from .server import ArxivMCPServer
from .models import ArxivPaper, SearchOptions, DownloadOptions, AnalysisOptions

__all__ = [
    "ArxivMCPServer",
    "ArxivPaper", 
    "SearchOptions",
    "DownloadOptions",
    "AnalysisOptions"
]
