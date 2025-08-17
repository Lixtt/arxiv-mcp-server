#!/usr/bin/env python3
"""
测试服务器 - 用于测试arXiv MCP服务器功能
"""

import asyncio
import json
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from arxiv_mcp_server.server import ArxivMCPServer


class TestServer:
    """测试服务器类"""
    
    def __init__(self):
        self.mcp_server = ArxivMCPServer()
    
    async def test_search_papers(self):
        """测试搜索论文功能"""
        print("=== 测试搜索论文功能 ===")
        
        arguments = {
            "query": "transformer",
            "maxResults": 3,
            "sortBy": "lastUpdatedDate"
        }
        
        try:
            result = await self.mcp_server._handle_search_papers(arguments)
            print("搜索结果:")
            print(result.content[0].text)
        except Exception as e:
            print(f"搜索失败: {e}")
    
    async def test_get_paper_by_id(self):
        """测试根据ID获取论文功能"""
        print("\n=== 测试根据ID获取论文功能 ===")
        
        arguments = {
            "paperId": "1706.03762"  # Attention Is All You Need
        }
        
        try:
            result = await self.mcp_server._handle_get_paper_by_id(arguments)
            print("论文详情:")
            print(result.content[0].text)
        except Exception as e:
            print(f"获取论文失败: {e}")
    
    async def test_get_paper_additional_info(self):
        """测试获取论文额外信息功能"""
        print("\n=== 测试获取论文额外信息功能 ===")
        
        arguments = {
            "paperId": "1706.03762"
        }
        
        try:
            result = await self.mcp_server._handle_get_paper_additional_info(arguments)
            print("额外信息:")
            print(result.content[0].text)
        except Exception as e:
            print(f"获取额外信息失败: {e}")
    
    async def test_save_paper_summary(self):
        """测试保存论文总结功能"""
        print("\n=== 测试保存论文总结功能 ===")
        
        arguments = {
            "paperId": "1706.03762",
            "title": "Attention Is All You Need",
            "summary": "这篇论文提出了Transformer架构，这是第一个完全基于注意力机制的序列到序列模型。该模型在机器翻译任务上取得了显著的效果提升。",
            "language": "zh"
        }
        
        try:
            result = await self.mcp_server._handle_save_paper_summary(arguments)
            print("保存结果:")
            print(result.content[0].text)
        except Exception as e:
            print(f"保存总结失败: {e}")
    
    async def test_save_paper_analysis(self):
        """测试保存论文分析功能"""
        print("\n=== 测试保存论文分析功能 ===")
        
        arguments = {
            "paperId": "1706.03762",
            "title": "Attention Is All You Need",
            "analysis": """## 技术架构分析

### 1. 注意力机制
该论文的核心创新是提出了多头自注意力机制，能够同时关注输入序列的不同位置。

### 2. 编码器-解码器架构
- 编码器：6层相同的层，每层包含多头自注意力和前馈神经网络
- 解码器：6层相同的层，每层包含多头自注意力、编码器-解码器注意力和前馈神经网络

### 3. 位置编码
使用正弦和余弦函数生成位置编码，为模型提供位置信息。

## 实验结果
在WMT 2014英德翻译任务上，Transformer模型取得了28.4的BLEU分数，比之前的最佳结果提升了2个BLEU分数。""",
            "language": "zh"
        }
        
        try:
            result = await self.mcp_server._handle_save_paper_analysis(arguments)
            print("保存结果:")
            print(result.content[0].text)
        except Exception as e:
            print(f"保存分析失败: {e}")
    
    async def test_save_custom_analysis(self):
        """测试保存自定义分析功能"""
        print("\n=== 测试保存自定义分析功能 ===")
        
        arguments = {
            "paperId": "1706.03762",
            "title": "Attention Is All You Need",
            "analysis": """## 创新点分析

### 1. 架构创新
- 首次提出完全基于注意力的序列到序列模型
- 摒弃了传统的循环神经网络和卷积神经网络
- 开创了新的深度学习范式

### 2. 技术创新
- 多头注意力机制的设计
- 位置编码的创新应用
- 残差连接和层归一化的组合

## 局限性分析

### 1. 计算复杂度
- 注意力机制的计算复杂度为O(n²)
- 对长序列的处理能力有限
- 内存消耗较大

### 2. 数据需求
- 需要大量训练数据
- 对数据质量要求较高
- 预训练成本高""",
            "analysisType": "创新点和局限性分析",
            "language": "zh"
        }
        
        try:
            result = await self.mcp_server._handle_save_custom_analysis(arguments)
            print("保存结果:")
            print(result.content[0].text)
        except Exception as e:
            print(f"保存自定义分析失败: {e}")
    
    async def test_list_analysis_files(self):
        """测试列出分析文件功能"""
        print("\n=== 测试列出分析文件功能 ===")
        
        arguments = {
            "outputDir": "./papers"
        }
        
        try:
            result = await self.mcp_server._handle_list_analysis_files(arguments)
            print("分析文件列表:")
            print(result.content[0].text)
        except Exception as e:
            print(f"列出分析文件失败: {e}")
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("开始运行arXiv MCP服务器测试...\n")
        
        # 运行测试
        await self.test_search_papers()
        await self.test_get_paper_by_id()
        await self.test_get_paper_additional_info()
        await self.test_save_paper_summary()
        await self.test_save_paper_analysis()
        await self.test_save_custom_analysis()
        await self.test_list_analysis_files()
        
        print("\n所有测试完成！")


async def main():
    """主函数"""
    test_server = TestServer()
    await test_server.run_all_tests()


if __name__ == "__main__":
    asyncio.run(main())
