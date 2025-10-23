# 语音输入功能使用指南

## 功能概述

Excel智能体现在支持语音输入功能，用户可以通过麦克风说出问题，系统将自动识别并转换为文字，然后执行分析任务。

## 技术架构

### 后端 (FastAPI + OpenAI Whisper)

- **WebSocket端点**: `/ws/voice`
- **语音识别**: OpenAI Whisper API (whisper-1 模型)
- **支持格式**: WebM (Opus编码)
- **实时处理**: 接收音频流 → 转录 → 返回文本

### 前端 (React + Web Audio API)

- **录音**: MediaRecorder API
- **通信**: WebSocket
- **UI组件**: 
  - `VoiceInputModal`: 语音输入对话框
  - `useVoiceRecorder`: 录音功能 Hook
  - `useVoiceWebSocket`: WebSocket 通信 Hook

## 使用方法

### 1. 前端使用

1. 打开 Excel 智能体前端界面
2. 点击查询输入框右侧的 🎤 麦克风按钮
3. 在弹出的对话框中点击"开始录音"
4. 允许浏览器访问麦克风（首次使用需要授权）
5. 说出您的问题
6. 点击"停止录音"
7. 系统将自动识别并执行查询

### 2. 后端 WebSocket API

#### 连接

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/voice');
```

#### 消息格式

**客户端发送的消息:**

1. 发送音频数据块:
```json
{
  "type": "audio",
  "data": "<base64编码的音频数据>"
}
```

2. 结束录音:
```json
{
  "type": "end"
}
```

3. 取消录音:
```json
{
  "type": "cancel"
}
```

**服务器返回的消息:**

1. 正在转录:
```json
{
  "type": "transcribing",
  "message": "正在转录语音..."
}
```

2. 转录完成:
```json
{
  "type": "transcription",
  "text": "转录的文本内容"
}
```

3. 错误:
```json
{
  "type": "error",
  "message": "错误信息"
}
```

4. 取消确认:
```json
{
  "type": "cancelled",
  "message": "已取消录音"
}
```

## 配置要求

### 环境变量

必须设置 OpenAI API 密钥:

```bash
export OPENAI_API_KEY="your-api-key-here"
```

### 浏览器要求

- 支持 MediaRecorder API
- 支持 WebSocket
- 支持 getUserMedia (麦克风访问)
- 推荐使用 Chrome、Firefox、Edge 最新版本

### 系统要求

- 麦克风设备
- 网络连接（用于调用 Whisper API）

## 测试

### 运行测试脚本

```bash
# 确保后端正在运行
python backend/app.py

# 在另一个终端运行测试
python test_voice_input.py
```

### 测试内容

1. WebSocket 连接测试
2. 音频数据发送测试
3. 语音识别测试
4. 取消功能测试

### 手动测试

1. 启动后端服务:
```bash
cd /Users/ming/Documents/excel_agent
source venv/bin/activate  # 激活虚拟环境
python backend/app.py
```

2. 启动前端服务:
```bash
cd frontend
npm run dev
```

3. 在浏览器中打开前端界面，测试语音输入功能

## 故障排除

### 问题 1: 无法连接到 WebSocket

**症状**: 前端显示"正在连接到服务器..."

**解决方案**:
- 确认后端服务正在运行 (http://localhost:8000)
- 检查防火墙设置
- 查看浏览器控制台错误信息

### 问题 2: 麦克风权限被拒绝

**症状**: 浏览器提示"请允许访问麦克风权限"

**解决方案**:
- 检查浏览器麦克风权限设置
- 确保使用 HTTPS 或 localhost (浏览器安全要求)
- 重新加载页面并重新授权

### 问题 3: 语音识别失败

**症状**: 显示"语音识别失败"错误

**解决方案**:
- 确认 OPENAI_API_KEY 已正确设置
- 检查网络连接
- 查看后端日志获取详细错误信息
- 确保录音时长足够（建议至少1秒）
- 确保环境相对安静，音量适中

### 问题 4: 录音无声音

**症状**: 录音成功但无法识别

**解决方案**:
- 检查麦克风是否正常工作
- 尝试在系统设置中测试麦克风
- 确认浏览器选择了正确的麦克风设备
- 检查麦克风音量设置

## 性能优化

### 音频质量与文件大小

- 采样率: 44.1kHz (标准音频质量)
- 编码: Opus (高效压缩)
- 格式: WebM (Web标准)

### 成本优化

- Whisper API 按使用时长计费
- 建议: 录音前先思考问题，保持录音简洁
- 典型语音问题识别成本: $0.006 USD / 分钟

## 开发者参考

### 自定义语音识别参数

编辑 `backend/app.py` 中的 `transcribe_audio` 函数:

```python
transcript = openai_client.audio.transcriptions.create(
    model="whisper-1",
    file=audio_file,
    language="zh",  # 可改为 None 启用自动语言检测
    temperature=0,  # 可调整以改变识别结果的随机性
)
```

### 支持的语言

Whisper API 支持多种语言:
- 中文 (zh)
- 英文 (en)
- 日文 (ja)
- 等等...

设置 `language=None` 可启用自动语言检测。

### 扩展功能建议

1. **实时转录**: 实现流式语音识别（需要不同的API）
2. **多语言切换**: 在前端添加语言选择器
3. **录音历史**: 保存和重放历史录音
4. **音频质量选择**: 允许用户选择音频质量

## 相关文件

### 后端
- `backend/app.py` - WebSocket 端点和语音识别逻辑

### 前端
- `frontend/src/hooks/useVoiceWebSocket.ts` - WebSocket 通信 Hook
- `frontend/src/hooks/useVoiceRecorder.ts` - 录音功能 Hook
- `frontend/src/components/VoiceInputModal.tsx` - 语音输入对话框
- `frontend/src/components/QueryInput.tsx` - 集成语音按钮的查询输入组件

### 测试
- `test_voice_input.py` - 语音功能测试脚本

## 常见问题 (FAQ)

**Q: 语音识别准确率如何?**

A: 使用 OpenAI Whisper 模型，在良好的录音条件下（安静环境、清晰发音）准确率非常高。中文识别准确率通常在 95% 以上。

**Q: 是否支持方言?**

A: Whisper 模型主要优化了普通话识别。方言识别准确率可能会降低。

**Q: 录音时长限制?**

A: 技术上没有硬性限制，但建议每次录音不超过 1 分钟以保持良好的用户体验和成本效益。

**Q: 是否需要安装额外的依赖?**

A: 不需要。语音功能使用浏览器原生 API 和 OpenAI API，无需额外安装。

**Q: 数据隐私如何保证?**

A: 音频数据通过 WebSocket 直接发送到后端，然后调用 OpenAI API。请参考 OpenAI 的隐私政策了解详情。录音数据不会在服务器上永久保存。

## 更新日志

### v1.0.0 (2024-10-23)
- ✅ 实现 WebSocket 语音输入端点
- ✅ 集成 OpenAI Whisper API
- ✅ 前端语音录制组件
- ✅ 自动提交识别结果
- ✅ 错误处理和用户提示

