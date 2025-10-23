#!/bin/bash

echo "🛑 停止Excel智能体服务..."

# 停止后端
echo "停止后端服务（端口8000）..."
lsof -ti:8000 | xargs kill -9 2>/dev/null && echo "✅ 后端已停止" || echo "ℹ️  后端未运行"

# 停止前端
echo "停止前端服务（端口3000）..."
lsof -ti:3000 | xargs kill -9 2>/dev/null && echo "✅ 前端已停止" || echo "ℹ️  前端未运行"

echo ""
echo "✅ 所有服务已停止"

