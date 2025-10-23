项目是什么
核心功能: 用自然语言查询本地 Excel 文件。系统自动检索最相关的 Excel、让大模型生成分析用的 Python 代码、并在隔离的 Jupyter 内核里安全执行，最后把结果流式返回给前端。
典型流程: “找文件 → 读元数据 → 语义检索 → 生成 Python 分析代码 → 替换真实文件路径 → 在 Jupyter 执行 → 流式返回代码/数据/结论”。
架构概览
预处理流水线 (backend/preprocessing/)
清洗合并单元格与复杂表头，生成结构化元数据和样例数据
计算向量嵌入并用 FAISS 建立检索索引
查询流水线 (backend/pipeline/)
语义检索：基于问题在 FAISS 中找相关 Excel
代码生成：将文件元数据 + 问题交给 OpenAI 生成 Python 代码
代码执行：在 Jupyter 内核里安全运行生成代码，拿到结果
后端 API (backend/app.py)
基于 FastAPI，使用 SSE（Server-Sent Events）分三阶段流式返回：
code: 生成代码的开始/过程/结束
data: 执行数据结果的开始/过程/结束
result: 结论分析的开始/过程/结束
前端 (frontend/ + frontend_server.py)
纯静态 HTML/CSS/JS，使用一个简易 Python HTTP 服务器提供页面
从后端 SSE 接口实时渲染代码/数据/结论
技术栈
后端与接口: FastAPI, Uvicorn, Pydantic, CORS
AI 模型: OpenAI（嵌入 text-embedding-3-small、代码生成 gpt-4o-mini）
向量检索: FAISS
数据处理: pandas, openpyxl, numpy
安全执行: jupyter_client, ipykernel（隔离内核执行生成代码）
前端: 原生 HTML/CSS/JS，SSE 实时渲染
依赖见 requirements.txt
目录要点
backend/preprocessing/
batch_preprocess.py: 一键预处理入口（清洗→元数据→索引）
dismantle_excel.py: Excel 清洗/拆解
build_excel_metadata.py: 提取列名/类型/样例值等元数据
build_vector_store.py: 生成 FAISS 索引
backend/pipeline/
query_index.py: 语义检索
code_generator.py: AI 代码生成
execute_python.py: 在 Jupyter 内核执行代码
backend/files/
original/: 原始 Excel
processed/: 清洗后的 Excel 与元数据、示例输出
vector_store/: FAISS 索引与持久化文件
backend/app.py: FastAPI 应用（SSE 流式接口）
frontend/: 前端静态资源
start.sh: 一键启动后端/前端的脚本（带端口检测、venv 检测）
stop_all.sh: 一键停止