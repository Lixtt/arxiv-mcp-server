#!/usr/bin/env python3
"""
arXiv MCP Server 主入口
"""

import asyncio
import sys
import traceback
from .server import ArxivMCPServer


async def main():
    """主函数"""
    try:
        print("Starting arXiv MCP Server...", file=sys.stderr)
        server = ArxivMCPServer()
        await server.run()
    except KeyboardInterrupt:
        print("Server stopped by user", file=sys.stderr)
    except Exception as e:
        print(f"Server error: {e}", file=sys.stderr)
        print("Full traceback:", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        sys.exit(1)


def run():
    """运行服务器"""
    asyncio.run(main())


if __name__ == "__main__":
    run()
