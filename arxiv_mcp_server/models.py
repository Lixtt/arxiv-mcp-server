"""
数据模型定义
"""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field
from datetime import datetime


class ArxivPaper(BaseModel):
    """arXiv论文数据模型"""
    id: str = Field(..., description="论文ID")
    title: str = Field(..., description="论文标题")
    authors: List[str] = Field(..., description="作者列表")
    abstract: str = Field(..., description="论文摘要")
    categories: List[str] = Field(..., description="分类列表")
    published: str = Field(..., description="发布日期")
    updated: str = Field(..., description="更新日期")
    pdf_url: str = Field(..., description="PDF下载链接")
    summary: str = Field(..., description="论文总结")


class SearchOptions(BaseModel):
    """搜索选项"""
    query: str = Field(..., description="搜索查询字符串")
    max_results: int = Field(default=10, description="最大结果数量")
    start: int = Field(default=0, description="起始位置")
    sort_by: Literal["relevance", "lastUpdatedDate", "submittedDate"] = Field(
        default="relevance", description="排序方式"
    )
    sort_order: Literal["ascending", "descending"] = Field(
        default="descending", description="排序顺序"
    )


class DownloadOptions(BaseModel):
    """下载选项"""
    paper_id: str = Field(..., description="arXiv论文ID")
    output_dir: str = Field(default="./papers", description="输出目录")
    filename: Optional[str] = Field(default=None, description="文件名")
    overwrite: bool = Field(default=False, description="是否覆盖已存在的文件")
    include_title: bool = Field(default=True, description="是否在文件名中包含论文标题")


class BatchDownloadOptions(BaseModel):
    """批量下载选项"""
    paper_ids: List[str] = Field(..., description="论文ID列表")
    output_dir: str = Field(default="./papers", description="输出目录")
    overwrite: bool = Field(default=False, description="是否覆盖已存在的文件")


class AnalysisOptions(BaseModel):
    """分析选项"""
    paper_id: str = Field(..., description="arXiv论文ID")
    title: str = Field(..., description="论文标题")
    analysis: str = Field(..., description="分析内容")
    output_dir: str = Field(default="./papers", description="输出目录")
    language: Literal["zh", "en"] = Field(default="zh", description="文档语言")


class CustomAnalysisOptions(AnalysisOptions):
    """自定义分析选项"""
    analysis_type: str = Field(..., description="分析类型")


class SearchPapersRequest(BaseModel):
    """搜索论文请求"""
    query: str
    max_results: Optional[int] = None
    start: Optional[int] = None
    sort_by: Optional[str] = None
    sort_order: Optional[str] = None


class GetPaperByIdRequest(BaseModel):
    """根据ID获取论文请求"""
    paper_id: str


class DownloadPaperRequest(BaseModel):
    """下载论文请求"""
    paper_id: str
    output_dir: Optional[str] = None
    filename: Optional[str] = None
    overwrite: Optional[bool] = None
    include_title: Optional[bool] = None


class BatchDownloadPapersRequest(BaseModel):
    """批量下载论文请求"""
    paper_ids: List[str]
    output_dir: Optional[str] = None
    overwrite: Optional[bool] = None


class ListDownloadedPapersRequest(BaseModel):
    """列出已下载论文请求"""
    output_dir: Optional[str] = None


class GetPaperAdditionalInfoRequest(BaseModel):
    """获取论文额外信息请求"""
    paper_id: str


class SavePaperSummaryRequest(BaseModel):
    """保存论文总结请求"""
    paper_id: str
    title: str
    summary: str
    output_dir: Optional[str] = None
    language: Optional[str] = None


class SavePaperAnalysisRequest(BaseModel):
    """保存论文分析请求"""
    paper_id: str
    title: str
    analysis: str
    output_dir: Optional[str] = None
    language: Optional[str] = None


class SaveCustomAnalysisRequest(BaseModel):
    """保存自定义分析请求"""
    paper_id: str
    title: str
    analysis: str
    analysis_type: str
    output_dir: Optional[str] = None
    language: Optional[str] = None


class ListAnalysisFilesRequest(BaseModel):
    """列出分析文件请求"""
    output_dir: Optional[str] = None


class DownloadedFile(BaseModel):
    """已下载文件信息"""
    filename: str
    filepath: str
    size: int
    modified_time: datetime
    paper_id: str


class AnalysisFile(BaseModel):
    """分析文件信息"""
    filename: str
    filepath: str
    analysis_type: str
    paper_id: str
    language: str
    created_time: datetime
