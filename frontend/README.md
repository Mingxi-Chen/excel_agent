# Excel智能体前端

基于React + TypeScript + Vite的现代化前端应用。

## 功能特性

- 🎨 现代化UI设计（Tailwind CSS）
- ⚡ 实时流式响应（SSE）
- 🔍 语义搜索Excel文件
- 💻 代码实时生成和高亮显示
- 📊 数据分析结果展示
- 🎭 流畅的动画效果（Framer Motion）

## 技术栈

- **框架**: React 18 + TypeScript
- **构建工具**: Vite
- **样式**: Tailwind CSS
- **动画**: Framer Motion
- **图标**: Lucide React
- **代码高亮**: React Syntax Highlighter
- **Markdown渲染**: React Markdown

## 快速开始

### 安装依赖

```bash
npm install
```

### 开发模式

```bash
npm run dev
```

访问 http://localhost:3000

### 构建生产版本

```bash
npm run build
```

### 预览构建结果

```bash
npm run preview
```

## 项目结构

```
src/
├── api/              # API客户端
├── components/       # React组件
├── hooks/           # 自定义Hooks
├── types/           # TypeScript类型定义
├── utils/           # 工具函数
├── App.tsx          # 主应用组件
├── main.tsx         # 应用入口
└── index.css        # 全局样式
```

## 环境变量

创建 `.env.development` 文件：

```
VITE_API_URL=http://localhost:8000
```

## 与后端集成

确保后端服务运行在 `http://localhost:8000`，前端会通过Vite代理转发API请求。

## 主要组件

- **Header**: 页面头部
- **QueryInput**: 查询输入框
- **CodeDisplay**: 代码显示组件
- **DataDisplay**: 数据展示组件
- **ResultDisplay**: 结果分析组件
- **LoadingSpinner**: 加载状态
- **ErrorMessage**: 错误提示

## License

MIT

