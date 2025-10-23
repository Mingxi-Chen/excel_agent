#!/bin/bash
# 运行 dismantle_excel.py 的便捷脚本

echo "======================================================"
echo "  Excel 表格拆解工具"
echo "======================================================"
echo ""

# 检查是否设置了 API Key
if [ -z "$OPENAI_API_KEY" ]; then
    echo "❌ 错误：OPENAI_API_KEY 环境变量未设置"
    echo ""
    echo "请先设置 API Key，有两种方法："
    echo ""
    echo "方法1：临时设置（仅本次运行有效）"
    echo "  export OPENAI_API_KEY='your-api-key-here'"
    echo "  ./run_dismantle.sh"
    echo ""
    echo "方法2：创建 .env 文件（推荐）"
    echo "  echo 'OPENAI_API_KEY=your-api-key-here' > .env"
    echo "  source .env"
    echo "  ./run_dismantle.sh"
    echo ""
    echo "方法3：直接运行带参数"
    echo "  OPENAI_API_KEY='your-api-key-here' ./run_dismantle.sh"
    echo ""
    exit 1
fi

# 激活虚拟环境
if [ -d "venv" ]; then
    echo "✅ 激活虚拟环境..."
    source venv/bin/activate
else
    echo "⚠️  警告：虚拟环境不存在"
fi

# 显示配置
echo "📝 配置信息："
echo "  API Key: ${OPENAI_API_KEY:0:10}..."
echo "  Model: ${OPENAI_CHAT_MODEL:-gpt-4o-mini (default)}"
echo ""

# 运行脚本
echo "🚀 开始处理 Excel 文件..."
echo ""
python backend/preprocess/dismantle_excel.py

# 显示结果
echo ""
echo "======================================================"
echo "✅ 处理完成！"
echo "======================================================"
echo "📂 查看输出文件: backend/files/processed/"
echo "📝 查看详细日志: dismantle_excel.log"
echo ""

# 列出输出文件
if [ -d "backend/files/processed" ]; then
    echo "输出文件列表:"
    ls -lh backend/files/processed/*.xlsx 2>/dev/null || echo "  (暂无输出文件)"
fi

