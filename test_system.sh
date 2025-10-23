#!/bin/bash

echo "🧪 测试Excel智能体系统"
echo "================================"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 测试1: 检查Python虚拟环境
echo -e "\n📋 测试1: 检查Python虚拟环境"
if [ -d "venv" ]; then
    echo -e "${GREEN}✅ 虚拟环境存在${NC}"
else
    echo -e "${RED}❌ 虚拟环境不存在${NC}"
    echo "   请运行: python -m venv venv"
    exit 1
fi

# 激活虚拟环境
source venv/bin/activate

# 测试2: 检查Python依赖
echo -e "\n📋 测试2: 检查Python依赖"
MISSING_DEPS=0
for pkg in fastapi uvicorn openai pandas openpyxl faiss-cpu jupyter-client; do
    if pip show "$pkg" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ $pkg${NC}"
    else
        echo -e "${RED}❌ $pkg 未安装${NC}"
        MISSING_DEPS=1
    fi
done

if [ $MISSING_DEPS -eq 1 ]; then
    echo -e "${YELLOW}⚠️  请运行: pip install -r requirements.txt${NC}"
fi

# 测试3: 检查向量索引
echo -e "\n📋 测试3: 检查向量索引"
if [ -f "backend/files/vector_store/faiss_index.bin" ]; then
    echo -e "${GREEN}✅ 向量索引存在${NC}"
else
    echo -e "${RED}❌ 向量索引不存在${NC}"
    echo "   请运行预处理: python -m backend.preprocess.batch_preprocess"
    exit 1
fi

# 测试4: 检查前端依赖
echo -e "\n📋 测试4: 检查前端依赖"
if [ -d "frontend/node_modules" ]; then
    echo -e "${GREEN}✅ 前端依赖已安装${NC}"
else
    echo -e "${RED}❌ 前端依赖未安装${NC}"
    echo "   请运行: cd frontend && npm install"
    exit 1
fi

# 测试5: 检查环境变量
echo -e "\n📋 测试5: 检查环境变量"
if [ -n "$OPENAI_API_KEY" ]; then
    echo -e "${GREEN}✅ OPENAI_API_KEY 已设置${NC}"
else
    echo -e "${YELLOW}⚠️  OPENAI_API_KEY 未设置${NC}"
    echo "   请设置环境变量或创建.env文件"
fi

# 测试6: 检查端口占用
echo -e "\n📋 测试6: 检查端口占用"
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo -e "${YELLOW}⚠️  端口8000已被占用${NC}"
else
    echo -e "${GREEN}✅ 端口8000可用${NC}"
fi

if lsof -Pi :3000 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo -e "${YELLOW}⚠️  端口3000已被占用${NC}"
else
    echo -e "${GREEN}✅ 端口3000可用${NC}"
fi

# 测试7: 检查文件结构
echo -e "\n📋 测试7: 检查文件结构"
REQUIRED_FILES=(
    "backend/app.py"
    "backend/pipeline/llm_client.py"
    "backend/pipeline/query_pipeline.py"
    "frontend/src/App.tsx"
    "frontend/package.json"
)

for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo -e "${GREEN}✅ $file${NC}"
    else
        echo -e "${RED}❌ $file 不存在${NC}"
    fi
done

echo ""
echo "================================"
echo -e "${GREEN}✅ 系统检查完成！${NC}"
echo ""
echo "启动系统:"
echo "  ./start_all.sh"
echo ""
echo "停止系统:"
echo "  ./stop_all.sh"

