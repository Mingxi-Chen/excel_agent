# 🚀 Excel智能体 - 快速启动指南

## 第一次使用？按这5步走！

### Step 1: 检查环境 ✅

```bash
# 运行系统测试
./test_system.sh
```

如果看到所有✅，说明环境OK！

### Step 2: 设置OpenAI API Key 🔑

```bash
# 方式1: 直接export（临时）
export OPENAI_API_KEY="sk-your-api-key-here"

# 方式2: 创建.env文件（推荐）
cat > .env << EOF
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_CHAT_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
EOF
```

### Step 3: 准备Excel文件 📁

```bash
# 1. 将Excel文件放入这个目录
ls backend/files/original/

# 2. 运行预处理（清洗+索引）
python -m backend.preprocess.batch_preprocess

# 看到这些输出就成功了：
# ✅ 清洗完成: X个文件
# ✅ 元数据构建完成
# ✅ 向量索引构建完成
```

### Step 4: 启动系统 🎯

```bash
# 一键启动（后端+前端）
./start_all.sh

# 你会看到：
# ✅ 后端API: http://localhost:8000
# ✅ 前端界面: http://localhost:3000
```

### Step 5: 开始使用 🎉

打开浏览器访问：**http://localhost:3000**

在输入框中输入问题，比如：
- "宁夏回族自治区本级的预算支出是多少？"
- "银川市各区的预算支出情况"

系统会：
1. 🔍 自动找到相关Excel文件
2. 💻 生成Python分析代码
3. ⚡ 执行代码获取结果
4. 📊 展示分析结论

## 🛑 停止系统

```bash
./stop_all.sh
```

## ❓ 常见问题

### Q: 提示"无法连接到后端服务器"
**A**: 检查后端是否启动：
```bash
curl http://localhost:8000/health
```

### Q: 提示"向量索引不存在"
**A**: 需要先运行预处理：
```bash
python -m backend.preprocess.batch_preprocess
```

### Q: OpenAI API调用失败
**A**: 检查API Key是否正确设置：
```bash
echo $OPENAI_API_KEY
```

### Q: 前端显示404
**A**: 确保在frontend目录安装了依赖：
```bash
cd frontend && npm install
```

## 📖 更多帮助

- 完整文档：查看 `README.md`
- API文档：http://localhost:8000/docs
- 测试系统：`./test_system.sh`

## 🎯 示例问题

试试这些问题：

**数据查询类**:
- "XX市的预算支出是多少？"
- "XX区域的销售数据"
- "列出所有地区的统计信息"

**数据分析类**:
- "哪个地区的XX指标最高？"
- "XX指标排名前5的是哪些？"
- "XX指标的平均值是多少？"

**趋势分析类**:
- "XX指标的增长趋势如何？"
- "对比XX和YY的数据"
- "XX指标同比变化情况"

---

Have fun! 🎊

