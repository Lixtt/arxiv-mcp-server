#!/usr/bin/env node

import { spawn } from 'child_process';
import { readFileSync, writeFileSync } from 'fs';

// 启动MCP服务器
const server = spawn('node', ['dist/index.js'], {
    stdio: ['pipe', 'pipe', 'pipe']
});

// 测试消息
const testMessages = [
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
    {
        jsonrpc: '2.0',
        id: 2,
        method: 'tools/list'
    },
    {
        jsonrpc: '2.0',
        id: 3,
        method: 'tools/call',
        params: {
            name: 'search_papers',
            arguments: {
                query: 'machine learning',
                maxResults: 2
            }
        }
    }
];

let messageIndex = 0;

// 发送消息
function sendMessage() {
    if (messageIndex < testMessages.length) {
        const message = testMessages[messageIndex];
        const messageStr = JSON.stringify(message) + '\n';
        console.log('Sending:', messageStr.trim());
        server.stdin.write(messageStr);
        messageIndex++;
    } else {
        // 测试完成，关闭服务器
        setTimeout(() => {
            server.kill();
            process.exit(0);
        }, 2000);
    }
}

// 处理服务器响应
server.stdout.on('data', (data) => {
    const responses = data.toString().split('\n').filter(line => line.trim());

    responses.forEach(response => {
        try {
            const parsed = JSON.parse(response);
            console.log('Received:', JSON.stringify(parsed, null, 2));

            // 如果是最后一个响应，发送下一个消息
            if (parsed.id === messageIndex) {
                setTimeout(sendMessage, 500);
            }
        } catch (e) {
            console.log('Raw response:', response);
        }
    });
});

// 处理错误
server.stderr.on('data', (data) => {
    console.error('Server error:', data.toString());
});

server.on('error', (error) => {
    console.error('Failed to start server:', error);
});

server.on('close', (code) => {
    console.log(`Server exited with code ${code}`);
});

// 开始测试
console.log('Starting MCP server test...');
setTimeout(sendMessage, 1000);
