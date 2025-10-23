# 🎤 语音输入功能快速启动指南

## 5分钟体验语音输入

### 前置条件

1. ✅ 已完成基础环境配置（参见 [QUICKSTART.md](QUICKSTART.md)）
2. ✅ 已设置 `OPENAI_API_KEY` 环境变量
3. ✅ 有可用的麦克风设备
4. ✅ 使用现代浏览器（Chrome/Firefox/Edge/Safari）

### 步骤 1: 启动服务

#### 终端 1 - 启动后端

```bash
cd /Users/ming/Documents/excel_agent
source venv/bin/activate
python backend/app.py
```

等待看到：
```
✅ All components initialized successfully
INFO:     Uvicorn running on http://0.0.0.0:8000
```

#### 终端 2 - 启动前端

```bash
cd /Users/ming/Documents/excel_agent/frontend
npm run dev
```

等待看到：
```
  ➜  Local:   http://localhost:5173/
```

### 步骤 2: 打开浏览器

访问: http://localhost:5173/

### 步骤 3: 测试语音输入

1. **点击麦克风按钮** 🎤
   - 位置：查询输入框右侧

2. **授权麦克风访问**（首次使用）
   - 浏览器会弹出权限请求
   - 点击"允许"

3. **开始录音**
   - 在对话框中点击"开始录音"按钮
   - 看到红色麦克风图标闪烁
   - 录音计时器开始计时

4. **说出您的问题**
   - 示例: "宁夏回族自治区本级的预算支出是多少"
   - 或: "银川市的预算支出总计是多少"
   - 或: "帮我分析各地区预算支出的情况"

5. **停止录音**
   - 点击"停止录音"按钮
   - 看到"正在识别..."状态

6. **查看结果**
   - 转录结果会显示在对话框中
   - 2秒后自动关闭对话框
   - 系统自动执行查询分析

### 步骤 4: 查看分析结果

系统会依次展示：
1. 📁 找到的相关文件
2. 📋 分析计划
3. 💻 生成的 Python 代码
4. 📊 执行结果数据
5. 💡 分析结论和数据溯源

## 🎯 测试建议

### 简单问题（推荐首次测试）
- "宁夏的预算支出是多少"
- "银川市的数据"
- "查看预算支出"

### 复杂问题
- "各地区预算支出排名前五的是哪些"
- "比较银川市和吴忠市的预算支出"
- "分析预算支出的增长趋势"

## ⚠️ 常见问题

### Q: 点击麦克风按钮没有反应？
**A:** 检查：
1. 后端是否正在运行
2. 浏览器控制台是否有错误
3. 是否授权了麦克风权限

### Q: 显示"无法连接到语音服务"？
**A:** 确认：
1. 后端服务正常运行: `curl http://localhost:8000/health`
2. WebSocket 端口未被占用
3. 防火墙没有阻止连接

### Q: 录音后显示"语音识别失败"？
**A:** 检查：
1. `OPENAI_API_KEY` 是否正确设置
2. 网络连接是否正常
3. 录音时长是否足够（建议至少1秒）
4. 后端日志中的详细错误信息

### Q: 识别结果不准确？
**A:** 建议：
1. 确保环境相对安静
2. 说话清晰、语速适中
3. 麦克风距离适当
4. 使用普通话（模型优化方向）

## 🔍 查看日志

### 后端日志
在后端终端查看详细的处理过程：
```
INFO - Processing query: 宁夏的预算支出是多少
INFO - Phase 0: Searching for relevant files
INFO - Phase 1: Generating analysis plan
...
```

### 前端日志
在浏览器开发者工具控制台查看：
```javascript
// F12 或 Cmd+Option+I 打开开发者工具
// 切换到 Console 标签
```

### WebSocket 连接测试
使用 Python 测试脚本：
```bash
python test_voice_input.py
```

## 📊 性能指标

典型的语音输入完整流程：

1. 录音: 5-15秒（用户说话）
2. 转录: 2-5秒（Whisper API）
3. 查询分析: 10-30秒（检索+生成+执行）
4. **总计**: 约20-50秒

## 💰 成本估算

- **Whisper API**: $0.006/分钟
- **典型语音查询**: 10秒 ≈ $0.001
- **GPT-4o-mini**: 按 token 计费
- **总成本**: 约 $0.01-0.05/查询

## 🎨 UI 元素说明

### 麦克风按钮状态
- 灰色: 可用
- 禁用（浅灰）: 加载中或后端未连接
- 悬停: 高亮显示

### 录音对话框状态
| 状态 | 图标 | 描述 |
|------|------|------|
| 空闲 | 灰色麦克风 | 等待开始 |
| 录音中 | 红色闪烁麦克风 | 正在录音 |
| 识别中 | 旋转的麦克风 | 正在转录 |
| 成功 | 绿色对勾 | 识别成功 |
| 错误 | 红色感叹号 | 发生错误 |

## 🚀 高级用法

### 1. 修改语言设置
编辑 `backend/app.py`:
```python
# 第 542 行
language="zh"  # 改为 None 启用自动检测
```

### 2. 调整音频质量
编辑 `frontend/src/hooks/useVoiceRecorder.ts`:
```typescript
// 第 35-39 行
audio: {
  echoCancellation: true,
  noiseSuppression: true,
  sampleRate: 44100,  // 可调整采样率
}
```

### 3. 自定义超时时间
编辑 `frontend/src/hooks/useVoiceWebSocket.ts`:
```typescript
// 第 96 行
}, 3000);  // 重连延迟（毫秒）
```

## 📚 更多资源

- 📖 [完整使用指南](VOICE_INPUT_GUIDE.md)
- 📊 [功能实现总结](VOICE_FEATURE_SUMMARY.md)
- 📝 [主文档](README.md)
- 🔧 [API 文档](http://localhost:8000/docs)

## ✅ 测试检查清单

- [ ] 后端启动成功
- [ ] 前端启动成功
- [ ] 打开浏览器界面
- [ ] 点击麦克风按钮
- [ ] 授权麦克风权限
- [ ] 开始录音
- [ ] 说出测试问题
- [ ] 停止录音
- [ ] 看到转录结果
- [ ] 查询自动执行
- [ ] 看到分析结果

---

**🎉 恭喜！如果所有步骤都成功，说明语音输入功能已完全可用！**

有问题？查看 [故障排除指南](VOICE_INPUT_GUIDE.md#故障排除)

