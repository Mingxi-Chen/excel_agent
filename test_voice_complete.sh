#!/bin/bash
# 语音输入功能完整测试脚本

set -e

cd "$(dirname "$0")"

echo "=========================================="
echo "语音输入功能完整测试"
echo "=========================================="
echo

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "❌ 虚拟环境不存在，请先运行: python3 -m venv venv"
    exit 1
fi

# 激活虚拟环境
source venv/bin/activate
echo "✅ 虚拟环境已激活"

# 检查依赖
echo "📦 检查依赖..."
if ! python -c "import websockets" 2>/dev/null; then
    echo "⚠️ 安装 websockets..."
    pip install websockets -q
fi

if ! python -c "import httpx" 2>/dev/null; then
    echo "⚠️ 安装 httpx..."
    pip install httpx -q
fi

# 检查环境变量
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️ 警告: OPENAI_API_KEY 环境变量未设置"
    echo "   语音识别功能需要 OpenAI API 密钥"
fi

# 检查后端是否已运行
echo
echo "🔍 检查后端服务..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ 后端服务已运行"
    BACKEND_RUNNING=1
else
    echo "⚠️ 后端服务未运行，需要手动启动"
    echo
    echo "请在另一个终端运行:"
    echo "  cd $(pwd)"
    echo "  source venv/bin/activate"
    echo "  python backend/app.py"
    echo
    read -p "后端启动后，按回车继续测试..."
    
    # 再次检查
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ 后端服务已运行"
        BACKEND_RUNNING=1
    else
        echo "❌ 后端服务仍未运行，测试终止"
        exit 1
    fi
fi

# 运行测试
echo
echo "=========================================="
echo "开始运行测试"
echo "=========================================="
echo

python test_voice_input.py

echo
echo "=========================================="
echo "测试完成"
echo "=========================================="

