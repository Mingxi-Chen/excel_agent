# 📊 Excel智能体

使用自然语言查询和分析Excel文件的智能系统，基于大语言模型（OpenAI）实现代码生成、执行和数据分析。

## ✨ 功能特性

- 🔍 **语义检索**: 基于FAISS向量索引快速找到相关Excel文件
- 💻 **代码生成**: AI自动生成Python数据分析代码
- ⚡ **安全执行**: 在隔离的Jupyter内核中执行代码
- 📈 **流式响应**: 实时展示代码生成、执行和分析过程
- 🎯 **数据溯源**: 明确展示使用了哪些数据列
- 🎨 **现代UI**: 基于React + Tailwind CSS的美观界面
- 🎤 **语音输入**: WebSocket + OpenAI Whisper 实时语音识别

## 🏗️ 架构概览

```
excel_agent/
├── backend/                  # 后端服务
│   ├── app.py               # FastAPI应用（SSE流式接口）
│   ├── pipeline/            # 查询流水线
│   │   ├── llm_client.py   # OpenAI客户端
│   │   ├── query_index.py  # 语义检索
│   │   ├── code_generator.py  # 代码生成
│   │   ├── execute_python.py  # Jupyter内核执行
│   │   ├── data_tracer.py     # 数据溯源
│   │   └── query_pipeline.py  # 完整流水线
│   ├── preprocess/          # 预处理流水线
│   │   ├── dismantle_excel.py      # Excel清洗
│   │   ├── build_excel_metadata.py # 元数据提取
│   │   └── build_vector_store.py   # 向量索引构建
│   └── files/               # 文件存储
│       ├── original/        # 原始Excel文件
│       ├── processed/       # 处理后的文件和元数据
│       └── vector_store/    # FAISS向量索引
├── frontend/                # 前端应用
│   ├── src/
│   │   ├── components/      # React组件
│   │   ├── hooks/           # 自定义Hooks
│   │   ├── api/             # API客户端
│   │   └── types/           # TypeScript类型
│   └── package.json
├── start_all.sh            # 一键启动脚本
├── stop_all.sh             # 一键停止脚本
└── test_system.sh          # 系统测试脚本
```

## 🚀 快速开始

### 1. 环境准备

**Python环境**:
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

# 安装依赖
pip install -r requirements.txt
```

**Node.js环境**:
```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

cd ..
```

### 2. 配置环境变量

创建 `.env` 文件（或设置环境变量）:
```bash
export OPENAI_API_KEY="your_api_key_here"
export OPENAI_CHAT_MODEL="gpt-4o-mini"
export OPENAI_EMBEDDING_MODEL="text-embedding-3-small"
```

### 3. 预处理Excel文件

将Excel文件放入 `backend/files/original/` 目录，然后运行预处理：

```bash
python -m backend.preprocess.batch_preprocess
```

这将：
1. 清洗Excel文件（解除合并单元格、处理多级表头）
2. 提取元数据（列名、类型、样本数据、内容摘要）
3. 构建FAISS向量索引

### 4. 启动系统

**方式一：一键启动（推荐）**
```bash
./start_all.sh
```

**方式二：分别启动**

启动后端:
```bash
cd backend
python app.py
```

启动前端（新终端）:
```bash
cd frontend
npm run dev
```

### 5. 访问应用

- 🎨 **前端界面**: http://localhost:3000
- 📖 **API文档**: http://localhost:8000/docs
- 🔧 **后端API**: http://localhost:8000

## 📖 使用示例

### 通过Web界面

1. 打开 http://localhost:3000
2. 在输入框中输入问题，例如：
   - "宁夏回族自治区本级的预算支出是多少？"
   - "银川市的预算支出总计是多少？"
   - "各地区预算支出排名前5的是哪些？"
3. 点击"查询"按钮
4. 系统会实时展示：
   - 找到的相关文件
   - 生成的分析计划
   - Python代码（实时生成）
   - 执行结果
   - 分析结论和数据溯源

### 通过API

```python
import requests

# 健康检查
response = requests.get('http://localhost:8000/health')
print(response.json())

# 搜索文件
response = requests.post(
    'http://localhost:8000/api/search',
    params={'query': '预算支出', 'top_k': 3}
)
print(response.json())

# 流式查询（SSE）
response = requests.post(
    'http://localhost:8000/api/query',
    json={'query': '银川市的预算支出总计是多少？'},
    stream=True
)

for line in response.iter_lines():
    if line.startswith(b'data: '):
        data = json.loads(line[6:])
        print(data)
```

## 🔧 技术栈

### 后端
- **框架**: FastAPI + Uvicorn
- **AI模型**: OpenAI (GPT-4o-mini, text-embedding-3-small, Whisper)
- **向量检索**: FAISS
- **数据处理**: pandas, openpyxl, numpy
- **代码执行**: jupyter_client, ipykernel
- **流式响应**: Server-Sent Events (SSE)
- **语音识别**: WebSocket + OpenAI Whisper API

### 前端
- **框架**: React 18 + TypeScript
- **构建工具**: Vite
- **样式**: Tailwind CSS
- **UI组件**: Lucide React (图标)
- **动画**: Framer Motion
- **代码高亮**: React Syntax Highlighter
- **Markdown**: React Markdown
- **语音录制**: MediaRecorder API + WebSocket

## 📝 工作流程

1. **预处理阶段**
   - 清洗Excel：解除合并单元格，处理多级表头
   - 提取元数据：列名、数据类型、样本数据
   - 生成摘要：使用AI总结文件内容
   - 建立索引：使用FAISS构建向量索引

2. **查询阶段**
   - 语义检索：将问题转为向量，在索引中查找相关文件
   - 生成计划：AI分析问题并制定分析计划
   - 生成代码：根据文件结构和问题生成Python代码
   - 执行代码：在隔离的Jupyter内核中安全执行
   - 生成结论：AI总结分析结果
   - 数据溯源：识别使用的数据列

3. **流式响应**（SSE三阶段）
   - 阶段1 (code): 流式返回生成的代码
   - 阶段2 (data): 流式返回执行结果
   - 阶段3 (result): 流式返回分析结论和溯源信息

## 🧪 测试

运行系统测试：
```bash
./test_system.sh
```

测试API端点：
```bash
python test_api.py
```

## 🛠️ 开发指南

### 添加新的Excel文件

1. 将Excel文件放入 `backend/files/original/`
2. 运行预处理：`python -m backend.preprocess.batch_preprocess`
3. 重启后端服务

### 自定义代码生成规则

编辑 `backend/pipeline/code_generator.py` 中的 `_build_system_prompt()` 方法。

### 修改UI样式

前端使用Tailwind CSS，可以在各个组件文件中直接修改className。

## 📚 API文档

启动后端后访问：http://localhost:8000/docs

主要端点：
- `GET /health` - 健康检查
- `GET /api/files` - 列出所有Excel文件
- `POST /api/search` - 搜索相关文件
- `POST /api/query` - 流式查询分析（SSE）
- `WebSocket /ws/voice` - 语音输入（实时语音识别）

## 🎤 语音输入功能

### 使用方法

1. 打开前端界面
2. 点击查询输入框右侧的 🎤 麦克风按钮
3. 允许浏览器访问麦克风（首次使用）
4. 点击"开始录音"并说出您的问题
5. 点击"停止录音"
6. 系统将自动识别并执行查询

### 技术实现

- **语音识别**: OpenAI Whisper API
- **通信协议**: WebSocket
- **音频格式**: WebM (Opus编码)
- **支持语言**: 中文、英文等多种语言

### 详细文档

查看完整的语音输入功能文档：[VOICE_INPUT_GUIDE.md](VOICE_INPUT_GUIDE.md)

### 测试语音功能

```bash
# 运行语音功能测试
./test_voice_complete.sh
```

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 License

MIT

## 👏 致谢

- OpenAI API
- FastAPI
- React
- FAISS
- 所有开源贡献者

---

**开发者**: Excel智能体团队  
**版本**: 1.0.0  
**更新**: 2024年

