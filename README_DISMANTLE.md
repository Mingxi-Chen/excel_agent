# dismantle_excel.py 运行和测试指南

## 📝 功能说明

`dismantle_excel.py` 是一个智能Excel表格处理工具，主要功能：
1. **解除合并单元格**：自动识别并解除所有合并单元格
2. **智能识别并删除说明性文本**：使用LLM识别表格中的标题、注释等说明性内容
3. **多级表头处理**：自动识别并合并多级表头
4. **批量处理**：支持批量处理多个Excel文件

## 🚀 快速开始

### 1. 环境准备

#### 激活虚拟环境
```bash
cd /Users/ming/Documents/excel_agent
source venv/bin/activate
```

#### 设置OpenAI API Key
```bash
export OPENAI_API_KEY="your-api-key-here"
```

可选：设置模型（默认使用 gpt-4o-mini）
```bash
export OPENAI_CHAT_MODEL="gpt-4o-mini"
```

#### 检查依赖
```bash
pip list | grep -E "openpyxl|pandas|openai"
```

如果缺少依赖，运行：
```bash
pip install -r requirements.txt
pip install openpyxl pandas tabulate
```

### 2. 准备测试数据

确保Excel文件放在正确的目录：
```bash
ls -la backend/files/original/
```

当前有以下测试文件：
- 公共预算支出增长统计.xlsx
- 学生开题答辩组修改意见汇总.xlsx

### 3. 运行脚本

#### 方法一：直接运行（推荐）
```bash
python backend/preprocess/dismantle_excel.py
```

#### 方法二：作为模块运行
```bash
python -m backend.preprocess.dismantle_excel
```

#### 方法三：在Python中导入使用
```python
from backend.preprocess.dismantle_excel import main_unmerge_file

input_file = 'backend/files/original/your_file.xlsx'
output_file = 'backend/files/processed/your_file_output.xlsx'

result = main_unmerge_file(input_file, output_file)
if result:
    print(f"处理成功: {result}")
else:
    print("处理失败")
```

## 🧪 测试方法

### 测试1：单文件测试

创建一个简单的测试脚本：

```python
import logging
from backend.preprocess.dismantle_excel import main_unmerge_file
import os

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# 测试单个文件
input_file = 'backend/files/original/公共预算支出增长统计.xlsx'
output_file = 'backend/files/processed/test_output.xlsx'

print(f"开始处理: {input_file}")
result = main_unmerge_file(input_file, output_file)

if result and os.path.exists(result):
    print(f"✅ 测试成功！输出文件: {result}")
else:
    print("❌ 测试失败")
```

### 测试2：批量处理测试

直接运行脚本会批量处理 `backend/files/original/` 目录下的所有xlsx文件：

```bash
python backend/preprocess/dismantle_excel.py
```

查看输出结果：
```bash
ls -la backend/files/processed/
```

### 测试3：验证输出质量

检查处理后的Excel文件：
1. 合并单元格是否已解除
2. 说明性文本是否已删除
3. 多级表头是否正确合并
4. 数据完整性是否保持

```python
import pandas as pd

# 读取处理后的文件
output_file = 'backend/files/processed/公共预算支出增长统计_output_path.xlsx'
df = pd.read_excel(output_file, sheet_name=None)

# 查看所有sheet
for sheet_name, data in df.items():
    print(f"\n=== Sheet: {sheet_name} ===")
    print(f"行数: {len(data)}")
    print(f"列数: {len(data.columns)}")
    print(f"\n列名:\n{data.columns.tolist()}")
    print(f"\n前5行数据:\n{data.head()}")
```

## 🔍 调试技巧

### 1. 启用详细日志

在脚本开头添加：
```python
import logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('dismantle_excel.log'),
        logging.StreamHandler()
    ]
)
```

### 2. 检查LLM响应

在 `drop_and_merge_excel` 函数中，LLM返回的JSON格式应该是：
```json
[
  {
    "Sheet1": {
      "labels": [1, 2],
      "header": [3, 4]
    }
  }
]
```

### 3. 常见问题

**问题1：找不到OpenAI API Key**
```
ValueError: OPENAI_API_KEY not found in environment variables
```
解决方法：设置环境变量
```bash
export OPENAI_API_KEY="your-api-key-here"
```

**问题2：导入错误**
```
ImportError: No module named 'backend.pipeline.llm_client'
```
解决方法：确保从项目根目录运行，或检查 sys.path

**问题3：临时文件残留**
如果程序异常退出，可能会留下临时文件。清理方法：
```bash
rm -f unmerged_file_*.xlsx *_modified_*.xlsx
```

## 📊 性能优化

对于大量文件的批量处理：

```python
import glob
import os
from concurrent.futures import ThreadPoolExecutor
from backend.preprocess.dismantle_excel import main_unmerge_file

def process_file(input_file):
    file_name = os.path.basename(input_file)
    output_file = os.path.join(
        'backend/files/processed',
        file_name.replace('.xlsx', '_output.xlsx')
    )
    return main_unmerge_file(input_file, output_file)

# 并行处理（注意：LLM API有速率限制）
files = glob.glob('backend/files/original/*.xlsx')
with ThreadPoolExecutor(max_workers=2) as executor:
    results = list(executor.map(process_file, files))

print(f"成功处理: {sum(1 for r in results if r)} / {len(files)}")
```

## 📝 单元测试示例

创建 `test_dismantle_excel.py`：
```python
import unittest
import os
import tempfile
from backend.preprocess.dismantle_excel import (
    unmerge_and_fill_excel,
    get_excel_data,
    main_unmerge_file
)

class TestDismantleExcel(unittest.TestCase):
    
    def setUp(self):
        self.test_file = 'backend/files/original/公共预算支出增长统计.xlsx'
        self.temp_dir = tempfile.mkdtemp()
    
    def test_get_excel_data(self):
        """测试Excel数据读取"""
        data = get_excel_data(self.test_file, head=6)
        self.assertIsNotNone(data)
        self.assertTrue(len(data) > 0)
    
    def test_main_unmerge_file(self):
        """测试完整处理流程"""
        output_file = os.path.join(self.temp_dir, 'test_output.xlsx')
        result = main_unmerge_file(self.test_file, output_file)
        self.assertIsNotNone(result)
        self.assertTrue(os.path.exists(result))

if __name__ == '__main__':
    unittest.main()
```

运行测试：
```bash
python -m unittest test_dismantle_excel
```

## 🎯 预期输出

成功运行后，你应该看到：
```
Processing backend/files/original/公共预算支出增长统计.xlsx -> backend/files/processed/公共预算支出增长统计_output_path.xlsx
Successfully processed 公共预算支出增长统计.xlsx
Processing backend/files/original/学生开题答辩组修改意见汇总.xlsx -> backend/files/processed/学生开题答辩组修改意见汇总_output_path.xlsx
Successfully processed 学生开题答辩组修改意见汇总.xlsx
```

输出文件将保存在 `backend/files/processed/` 目录中。

