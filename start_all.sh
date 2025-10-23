#!/bin/bash

echo "🚀 启动Excel智能体完整系统"
echo "================================"

# 检查后端
if [ ! -f "backend/app.py" ]; then
    echo "❌ 后端文件不存在"
    exit 1
fi

# 检查前端
if [ ! -d "frontend/node_modules" ]; then
    echo "📦 首次运行，安装前端依赖..."
    cd frontend && npm install && cd ..
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "❌ Python虚拟环境不存在，请先创建: python -m venv venv"
    exit 1
fi

# 启动后端
echo "▶️  启动后端服务..."
source venv/bin/activate
cd backend
python app.py &
BACKEND_PID=$!
cd ..

# 等待后端启动
echo "⏳ 等待后端启动..."
sleep 5

# 检查后端是否成功启动
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "❌ 后端启动失败"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# 启动前端
echo "▶️  启动前端服务..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "✅ 系统启动完成！"
echo "================================"
echo "📍 后端API: http://localhost:8000"
echo "📖 API文档: http://localhost:8000/docs"
echo "🎨 前端界面: http://localhost:3000"
echo ""
echo "按 Ctrl+C 停止所有服务"

# 清理函数
cleanup() {
    echo ""
    echo "🛑 停止所有服务..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    # 杀死可能的子进程
    pkill -P $BACKEND_PID 2>/dev/null
    pkill -P $FRONTEND_PID 2>/dev/null
    echo "✅ 已停止所有服务"
    exit 0
}

# 捕获中断信号
trap cleanup INT TERM

# 等待
wait

