"""
论文分析服务
"""

import os
import re
import aiofiles
from typing import List
from datetime import datetime
from pathlib import Path
from ..models import (
    AnalysisOptions, CustomAnalysisOptions, 
    AnalysisFile, SavePaperSummaryRequest,
    SavePaperAnalysisRequest, SaveCustomAnalysisRequest
)


class PaperAnalysisService:
    """论文分析服务类"""
    
    def __init__(self):
        pass
    
    async def save_paper_summary(self, request: SavePaperSummaryRequest) -> str:
        """保存论文总结"""
        try:
            output_dir = Path(request.output_dir or "./papers")
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 生成文件名
            clean_title = self._clean_title(request.title)
            filename = f"{clean_title}_{request.paper_id}_summary.md"
            filepath = output_dir / filename
            
            # 生成内容
            content = self._generate_summary_content(request)
            
            # 保存文件
            async with aiofiles.open(filepath, 'w', encoding='utf-8') as f:
                await f.write(content)
            
            return str(filepath)
            
        except Exception as e:
            raise Exception(f"Failed to save paper summary: {e}")
    
    async def save_paper_analysis(self, request: SavePaperAnalysisRequest) -> str:
        """保存论文详细分析"""
        try:
            output_dir = Path(request.output_dir or "./papers")
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 生成文件名
            clean_title = self._clean_title(request.title)
            filename = f"{clean_title}_{request.paper_id}_analysis.md"
            filepath = output_dir / filename
            
            # 生成内容
            content = self._generate_analysis_content(request)
            
            # 保存文件
            async with aiofiles.open(filepath, 'w', encoding='utf-8') as f:
                await f.write(content)
            
            return str(filepath)
            
        except Exception as e:
            raise Exception(f"Failed to save paper analysis: {e}")
    
    async def save_custom_analysis(self, request: SaveCustomAnalysisRequest) -> str:
        """保存自定义分析"""
        try:
            output_dir = Path(request.output_dir or "./papers")
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 生成文件名
            clean_title = self._clean_title(request.title)
            clean_analysis_type = self._clean_title(request.analysis_type)
            filename = f"{clean_title}_{request.paper_id}_{clean_analysis_type}.md"
            filepath = output_dir / filename
            
            # 生成内容
            content = self._generate_custom_analysis_content(request)
            
            # 保存文件
            async with aiofiles.open(filepath, 'w', encoding='utf-8') as f:
                await f.write(content)
            
            return str(filepath)
            
        except Exception as e:
            raise Exception(f"Failed to save custom analysis: {e}")
    
    async def list_analysis_files(self, output_dir: str = "./papers") -> List[AnalysisFile]:
        """列出已保存的分析文件"""
        try:
            output_path = Path(output_dir)
            if not output_path.exists():
                return []
            
            files = []
            for filepath in output_path.glob("*_*.md"):
                if not filepath.name.endswith(('_summary.md', '_analysis.md')):
                    # 自定义分析文件
                    analysis_info = self._parse_custom_analysis_filename(filepath.name)
                else:
                    # 标准分析文件
                    analysis_info = self._parse_standard_analysis_filename(filepath.name)
                
                if analysis_info:
                    stat = filepath.stat()
                    files.append(AnalysisFile(
                        filename=filepath.name,
                        filepath=str(filepath),
                        analysis_type=analysis_info['type'],
                        paper_id=analysis_info['paper_id'],
                        language=analysis_info.get('language', 'zh'),
                        created_time=datetime.fromtimestamp(stat.st_ctime)
                    ))
            
            return sorted(files, key=lambda x: x.created_time, reverse=True)
            
        except Exception as e:
            raise Exception(f"Failed to list analysis files: {e}")
    
    def _clean_title(self, title: str) -> str:
        """清理标题，移除特殊字符"""
        clean_title = re.sub(r'[^\w\s-]', '', title)
        clean_title = re.sub(r'\s+', '_', clean_title)
        return clean_title[:100]  # 限制长度
    
    def _generate_summary_content(self, request: SavePaperSummaryRequest) -> str:
        """生成总结内容"""
        language = request.language or "zh"
        
        if language == "zh":
            content = f"""# 论文总结

## 基本信息
- **论文ID**: {request.paper_id}
- **标题**: {request.title}
- **生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 总结

{request.summary}

---
*此总结由AI助手生成，仅供参考。*
"""
        else:
            content = f"""# Paper Summary

## Basic Information
- **Paper ID**: {request.paper_id}
- **Title**: {request.title}
- **Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary

{request.summary}

---
*This summary was generated by AI assistant for reference only.*
"""
        
        return content
    
    def _generate_analysis_content(self, request: SavePaperAnalysisRequest) -> str:
        """生成分析内容"""
        language = request.language or "zh"
        
        if language == "zh":
            content = f"""# 论文详细分析

## 基本信息
- **论文ID**: {request.paper_id}
- **标题**: {request.title}
- **分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 详细分析

{request.analysis}

---
*此分析由AI助手生成，仅供参考。*
"""
        else:
            content = f"""# Detailed Paper Analysis

## Basic Information
- **Paper ID**: {request.paper_id}
- **Title**: {request.title}
- **Analysis Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Detailed Analysis

{request.analysis}

---
*This analysis was generated by AI assistant for reference only.*
"""
        
        return content
    
    def _generate_custom_analysis_content(self, request: SaveCustomAnalysisRequest) -> str:
        """生成自定义分析内容"""
        language = request.language or "zh"
        
        if language == "zh":
            content = f"""# {request.analysis_type}

## 基本信息
- **论文ID**: {request.paper_id}
- **标题**: {request.title}
- **分析类型**: {request.analysis_type}
- **分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 分析内容

{request.analysis}

---
*此分析由AI助手生成，仅供参考。*
"""
        else:
            content = f"""# {request.analysis_type}

## Basic Information
- **Paper ID**: {request.paper_id}
- **Title**: {request.title}
- **Analysis Type**: {request.analysis_type}
- **Analysis Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Analysis Content

{request.analysis}

---
*This analysis was generated by AI assistant for reference only.*
"""
        
        return content
    
    def _parse_standard_analysis_filename(self, filename: str) -> dict:
        """解析标准分析文件名"""
        # 匹配格式: title_paperid_type.md
        match = re.match(r'(.+)_(\d{4}\.\d{4,5})_(summary|analysis)\.md', filename)
        if match:
            return {
                'type': match.group(3),
                'paper_id': match.group(2)
            }
        return None
    
    def _parse_custom_analysis_filename(self, filename: str) -> dict:
        """解析自定义分析文件名"""
        # 匹配格式: title_paperid_analysistype.md
        match = re.match(r'(.+)_(\d{4}\.\d{4,5})_(.+)\.md', filename)
        if match:
            return {
                'type': match.group(3),
                'paper_id': match.group(2)
            }
        return None
