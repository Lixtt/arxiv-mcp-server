"""
下载服务
"""

import os
import re
import aiofiles
import aiohttp
from typing import List, Optional
from datetime import datetime
from pathlib import Path
from ..models import DownloadOptions, BatchDownloadOptions, DownloadedFile
from .arxiv_api import ArxivAPI


class DownloadService:
    """下载服务类"""
    
    def __init__(self):
        self.arxiv_api = ArxivAPI()
    
    async def download_paper(self, options: DownloadOptions) -> str:
        """下载单个论文PDF"""
        try:
            # 获取论文信息
            paper = await self.arxiv_api.get_paper_by_id(options.paper_id)
            if not paper:
                raise Exception(f"Paper not found: {options.paper_id}")
            
            # 创建输出目录
            output_dir = Path(options.output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 生成文件名
            filename = await self._generate_filename(paper, options)
            filepath = output_dir / filename
            
            # 检查文件是否已存在
            if filepath.exists() and not options.overwrite:
                return str(filepath)
            
            # 下载PDF
            pdf_url = self.arxiv_api.get_pdf_url(options.paper_id)
            await self._download_file(pdf_url, filepath)
            
            return str(filepath)
            
        except Exception as e:
            raise Exception(f"Failed to download paper: {e}")
    
    async def batch_download_papers(self, options: BatchDownloadOptions) -> List[str]:
        """批量下载论文PDF"""
        downloaded_files = []
        
        for paper_id in options.paper_ids:
            try:
                download_options = DownloadOptions(
                    paper_id=paper_id,
                    output_dir=options.output_dir,
                    overwrite=options.overwrite
                )
                filepath = await self.download_paper(download_options)
                downloaded_files.append(filepath)
            except Exception as e:
                print(f"Failed to download {paper_id}: {e}")
                continue
        
        return downloaded_files
    
    async def list_downloaded_papers(self, output_dir: str = "./papers") -> List[DownloadedFile]:
        """列出已下载的论文文件"""
        try:
            output_path = Path(output_dir)
            if not output_path.exists():
                return []
            
            files = []
            for filepath in output_path.glob("*.pdf"):
                # 从文件名中提取paper_id
                paper_id = self._extract_paper_id_from_filename(filepath.name)
                
                stat = filepath.stat()
                files.append(DownloadedFile(
                    filename=filepath.name,
                    filepath=str(filepath),
                    size=stat.st_size,
                    modified_time=datetime.fromtimestamp(stat.st_mtime),
                    paper_id=paper_id
                ))
            
            return sorted(files, key=lambda x: x.modified_time, reverse=True)
            
        except Exception as e:
            raise Exception(f"Failed to list downloaded papers: {e}")
    
    async def _generate_filename(self, paper, options: DownloadOptions) -> str:
        """生成文件名"""
        if options.filename:
            return options.filename
        
        # 清理标题，移除特殊字符
        clean_title = re.sub(r'[^\w\s-]', '', paper.title)
        clean_title = re.sub(r'\s+', '_', clean_title)
        clean_title = clean_title[:100]  # 限制长度
        
        if options.include_title:
            return f"{clean_title}_{paper.id}.pdf"
        else:
            return f"{paper.id}.pdf"
    
    async def _download_file(self, url: str, filepath: Path) -> None:
        """下载文件"""
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                response.raise_for_status()
                
                async with aiofiles.open(filepath, 'wb') as f:
                    async for chunk in response.content.iter_chunked(8192):
                        await f.write(chunk)
    
    def _extract_paper_id_from_filename(self, filename: str) -> str:
        """从文件名中提取paper_id"""
        # 匹配arXiv ID格式 (例如: 2301.12345)
        match = re.search(r'(\d{4}\.\d{4,5})', filename)
        if match:
            return match.group(1)
        
        # 如果没有找到，返回文件名（去掉扩展名）
        return Path(filename).stem
