#!/usr/bin/env node

import { spawn } from 'child_process';
import { readFileSync, writeFileSync } from 'fs';

// 启动MCP服务器
const server = spawn('node', ['dist/index.js'], {
    stdio: ['pipe', 'pipe', 'pipe']
});

// 测试消息 - 更全面的测试用例
const testMessages = [
    // 1. 初始化
    {
        jsonrpc: '2.0',
        id: 1,
        method: 'initialize',
        params: {
            protocolVersion: '2024-11-05',
            capabilities: {},
            clientInfo: {
                name: 'test-client',
                version: '1.0.0'
            }
        }
    },
    // 2. 列出可用工具
    {
        jsonrpc: '2.0',
        id: 2,
        method: 'tools/list'
    },
    // 3. 搜索论文
    {
        jsonrpc: '2.0',
        id: 3,
        method: 'tools/call',
        params: {
            name: 'search_papers',
            arguments: {
                query: 'machine learning',
                maxResults: 3
            }
        }
    },
    // 4. 根据ID获取论文详情
    {
        jsonrpc: '2.0',
        id: 4,
        method: 'tools/call',
        params: {
            name: 'get_paper_by_id',
            arguments: {
                paperId: '2301.12345'
            }
        }
    },
    // 5. 下载论文
    {
        jsonrpc: '2.0',
        id: 5,
        method: 'tools/call',
        params: {
            name: 'download_paper',
            arguments: {
                paperId: '2508.10839v1',
                outputDir: './test-papers',
                overwrite: true
            }
        }
    },
    // 6. 批量下载论文
    {
        jsonrpc: '2.0',
        id: 6,
        method: 'tools/call',
        params: {
            name: 'batch_download_papers',
            arguments: {
                paperIds: ['2301.12345', '2302.12345'],
                outputDir: './test-papers',
                overwrite: false
            }
        }
    },
    // 7. 列出已下载的论文
    {
        jsonrpc: '2.0',
        id: 7,
        method: 'tools/call',
        params: {
            name: 'list_downloaded_papers',
            arguments: {
                outputDir: './test-papers'
            }
        }
    },
    // 8. 获取论文额外信息
    {
        jsonrpc: '2.0',
        id: 8,
        method: 'tools/call',
        params: {
            name: 'get_paper_additional_info',
            arguments: {
                paperId: '2301.12345'
            }
        }
    },
    // 9. 保存论文总结
    {
        jsonrpc: '2.0',
        id: 9,
        method: 'tools/call',
        params: {
            name: 'save_paper_summary',
            arguments: {
                paperId: '2301.12345',
                title: 'Test Paper Title',
                summary: 'This is a test summary of the paper.',
                outputDir: './test-papers',
                language: 'zh'
            }
        }
    },
    // 10. 保存论文分析
    {
        jsonrpc: '2.0',
        id: 10,
        method: 'tools/call',
        params: {
            name: 'save_paper_analysis',
            arguments: {
                paperId: '2301.12345',
                title: 'Test Paper Title',
                analysis: 'This is a detailed analysis of the paper.',
                outputDir: './test-papers',
                language: 'en'
            }
        }
    },
    // 11. 保存自定义分析
    {
        jsonrpc: '2.0',
        id: 11,
        method: 'tools/call',
        params: {
            name: 'save_custom_analysis',
            arguments: {
                paperId: '2301.12345',
                title: 'Test Paper Title',
                analysis: 'This is a custom analysis focusing on technical aspects.',
                analysisType: 'technical_analysis',
                outputDir: './test-papers',
                language: 'zh'
            }
        }
    },
    // 12. 列出分析文件
    {
        jsonrpc: '2.0',
        id: 12,
        method: 'tools/call',
        params: {
            name: 'list_analysis_files',
            arguments: {
                outputDir: './test-papers'
            }
        }
    },
    // 13. 测试资源列表
    {
        jsonrpc: '2.0',
        id: 13,
        method: 'resources/list'
    },
    // 14. 测试读取资源
    {
        jsonrpc: '2.0',
        id: 14,
        method: 'resources/read',
        params: {
            uri: 'arxiv://papers'
        }
    },
    // 15. 测试错误处理 - 无效的工具名
    {
        jsonrpc: '2.0',
        id: 15,
        method: 'tools/call',
        params: {
            name: 'invalid_tool',
            arguments: {}
        }
    },
    // 16. 测试错误处理 - 缺少必需参数
    {
        jsonrpc: '2.0',
        id: 16,
        method: 'tools/call',
        params: {
            name: 'search_papers',
            arguments: {}
        }
    }
];

let messageIndex = 0;
let responseCount = 0;
const expectedResponses = testMessages.length;

// 发送消息
function sendMessage() {
    if (messageIndex < testMessages.length) {
        const message = testMessages[messageIndex];
        const messageStr = JSON.stringify(message) + '\n';
        console.log(`\n[${new Date().toISOString()}] Sending message ${messageIndex + 1}/${testMessages.length}:`);
        console.log('📤', messageStr.trim());
        server.stdin.write(messageStr);
        messageIndex++;
    } else {
        // 测试完成，等待所有响应后关闭服务器
        setTimeout(() => {
            console.log(`\n✅ 测试完成！共发送 ${testMessages.length} 条消息，收到 ${responseCount} 条响应`);
            server.kill();
            process.exit(0);
        }, 3000);
    }
}

// 处理服务器响应
server.stdout.on('data', (data) => {
    const responses = data.toString().split('\n').filter(line => line.trim());

    responses.forEach(response => {
        try {
            const parsed = JSON.parse(response);
            responseCount++;
            console.log(`\n[${new Date().toISOString()}] Received response ${responseCount}:`);
            console.log('📥', JSON.stringify(parsed, null, 2));

            // 检查响应状态
            if (parsed.error) {
                console.log('❌ 错误响应:', parsed.error);
            } else if (parsed.result) {
                console.log('✅ 成功响应');
            }

            // 如果是最后一个响应，发送下一个消息
            if (parsed.id === messageIndex) {
                setTimeout(sendMessage, 1000); // 增加延迟以确保服务器有足够时间处理
            }
        } catch (e) {
            console.log('⚠️  Raw response (无法解析):', response);
        }
    });
});

// 处理错误
server.stderr.on('data', (data) => {
    console.error('🚨 Server stderr:', data.toString());
});

server.on('error', (error) => {
    console.error('💥 Failed to start server:', error);
    process.exit(1);
});

server.on('close', (code) => {
    console.log(`\n🔚 Server exited with code ${code}`);
    if (code !== 0) {
        console.log('⚠️  Server exited with non-zero code, some tests may have failed');
    }
});

// 优雅关闭处理
process.on('SIGINT', () => {
    console.log('\n🛑 Received SIGINT, shutting down gracefully...');
    server.kill();
    process.exit(0);
});

process.on('SIGTERM', () => {
    console.log('\n🛑 Received SIGTERM, shutting down gracefully...');
    server.kill();
    process.exit(0);
});

// 开始测试
console.log('🚀 Starting comprehensive MCP server test...');
console.log(`📋 计划测试 ${testMessages.length} 个功能点:`);
testMessages.forEach((msg, index) => {
    const method = msg.method || 'unknown';
    const toolName = msg.params?.name || '';
    console.log(`   ${index + 1}. ${method}${toolName ? ` - ${toolName}` : ''}`);
});

setTimeout(sendMessage, 2000); // 给服务器更多启动时间
