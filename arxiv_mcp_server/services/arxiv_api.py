"""
arXiv API服务
"""

import aiohttp
import xml.etree.ElementTree as ET
from typing import List, Optional
from bs4 import BeautifulSoup
import re
from ..models import ArxivPaper, SearchOptions


class ArxivAPI:
    """arXiv API服务类"""
    
    def __init__(self):
        self.base_url = "http://export.arxiv.org/api/query"
        self.pdf_base_url = "https://arxiv.org/pdf/"
        
    async def search_papers(self, options: SearchOptions) -> List[ArxivPaper]:
        """搜索arXiv论文"""
        params = {
            'search_query': options.query,
            'start': options.start,
            'max_results': options.max_results,
            'sortBy': options.sort_by,
            'sortOrder': options.sort_order
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.base_url, params=params) as response:
                    response.raise_for_status()
                    text = await response.text()
                    return await self._parse_arxiv_response(text)
        except aiohttp.ClientError as e:
            raise Exception(f"Failed to search arXiv: {e}")
    
    async def get_paper_by_id(self, paper_id: str) -> Optional[ArxivPaper]:
        """根据ID获取论文详情"""
        params = {'id_list': paper_id}
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.base_url, params=params) as response:
                    response.raise_for_status()
                    text = await response.text()
                    papers = await self._parse_arxiv_response(text)
                    return papers[0] if papers else None
        except aiohttp.ClientError as e:
            raise Exception(f"Failed to fetch paper: {e}")
    
    def get_pdf_url(self, paper_id: str) -> str:
        """获取论文的PDF下载链接"""
        return f"{self.pdf_base_url}{paper_id}.pdf"
    
    async def get_paper_additional_info(self, paper_id: str) -> dict:
        """获取论文的额外信息"""
        try:
            # 获取论文页面
            paper_url = f"https://arxiv.org/abs/{paper_id}"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(paper_url) as response:
                    response.raise_for_status()
                    text = await response.text()
            
            soup = BeautifulSoup(text, 'html.parser')
            
            additional_info = {
                'paper_id': paper_id,
                'doi': None,
                'references': [],
                'cited_by': [],
                'journal_ref': None,
                'msc_class': None,
                'acm_class': None
            }
            
            # 提取DOI
            doi_elem = soup.find('td', class_='tablecell doi')
            if doi_elem:
                doi_link = doi_elem.find('a')
                if doi_link:
                    additional_info['doi'] = doi_link.text.strip()
            
            # 提取期刊引用
            journal_ref_elem = soup.find('td', class_='tablecell jref')
            if journal_ref_elem:
                additional_info['journal_ref'] = journal_ref_elem.text.strip()
            
            # 提取MSC分类
            msc_elem = soup.find('td', class_='tablecell msc-classes')
            if msc_elem:
                additional_info['msc_class'] = msc_elem.text.strip()
            
            # 提取ACM分类
            acm_elem = soup.find('td', class_='tablecell acm-classes')
            if acm_elem:
                additional_info['acm_class'] = acm_elem.text.strip()
            
            return additional_info
            
        except aiohttp.ClientError as e:
            raise Exception(f"Failed to get additional info: {e}")
    
    async def _parse_arxiv_response(self, xml_data: str) -> List[ArxivPaper]:
        """解析arXiv API响应"""
        try:
            root = ET.fromstring(xml_data)
            
            # 处理命名空间
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            
            papers = []
            for entry in root.findall('.//atom:entry', ns):
                paper = self._parse_entry(entry, ns)
                if paper:
                    papers.append(paper)
            
            return papers
            
        except ET.ParseError as e:
            raise Exception(f"Failed to parse XML response: {e}")
    
    def _parse_entry(self, entry, ns) -> Optional[ArxivPaper]:
        """解析单个论文条目"""
        try:
            # 提取基本信息
            paper_id = entry.find('atom:id', ns).text.split('/')[-1]
            title = entry.find('atom:title', ns).text.strip()
            summary = entry.find('atom:summary', ns).text.strip()
            
            # 提取作者
            authors = []
            for author in entry.findall('atom:author/atom:name', ns):
                authors.append(author.text.strip())
            
            # 提取分类
            categories = []
            for category in entry.findall('atom:category', ns):
                term = category.get('term')
                if term:
                    categories.append(term)
            
            # 提取日期
            published = entry.find('atom:published', ns).text
            updated = entry.find('atom:updated', ns).text
            
            # 构建PDF URL
            pdf_url = self.get_pdf_url(paper_id)
            
            return ArxivPaper(
                id=paper_id,
                title=title,
                authors=authors,
                abstract=summary,
                categories=categories,
                published=published,
                updated=updated,
                pdf_url=pdf_url,
                summary=summary
            )
            
        except Exception as e:
            print(f"Error parsing entry: {e}")
            return None
