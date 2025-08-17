.PHONY: install test run clean help

# 默认目标
help:
	@echo "arXiv MCP Server Python版本管理命令:"
	@echo "  install     - 安装依赖"
	@echo "  test        - 运行测试"
	@echo "  run         - 运行服务器"
	@echo "  run-module  - 通过模块方式运行服务器"
	@echo "  run-uvx     - 通过uvx运行服务器"
	@echo "  clean       - 清理临时文件"
	@echo "  help        - 显示帮助信息"

# 安装依赖
install:
	pip install -r requirements.txt

# 开发模式安装
install-dev:
	pip install -e .

# 运行测试
test:
	python test_server.py

# 运行服务器
run:
	arxiv-mcp-server

# 通过模块方式运行服务器
run-module:
	python -m arxiv_mcp_server.main

# 使用uvx运行服务器
run-uvx:
	uvx arxiv-mcp-server

# 清理临时文件
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .pytest_cache/

# 格式化代码
format:
	black arxiv_mcp_server/
	black test_server.py

# 类型检查
type-check:
	mypy arxiv_mcp_server/

# 构建包
build:
	python -m build

# 安装uvx
install-uvx:
	pip install uvx
