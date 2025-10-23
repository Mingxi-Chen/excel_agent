"""
Python代码生成器
根据用户问题和Excel文件schema，生成数据分析代码
"""
import os
import sys
import logging
import json
from typing import Dict, Any, Optional

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.pipeline.llm_client import LLMClient

logger = logging.getLogger(f'excel_agent.{__name__}')


class CodeGenerator:
    """Python代码生成器"""
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        初始化代码生成器
        
        Args:
            llm_client: LLM客户端实例
        """
        self.llm_client = llm_client or LLMClient()
        self.system_prompt = self._build_system_prompt()
    
    def _build_system_prompt(self) -> str:
        """构建系统提示"""
        return """你是一个Python数据分析代码生成专家。根据用户的问题和Excel文件的结构信息，生成可执行的Python分析代码。

## 代码规范：

### 1. 必须导入的库
```python
import pandas as pd
import warnings

# 配置pandas显示选项
pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)

# 忽略警告
warnings.simplefilter(action='ignore', category=Warning)
```

### 2. 编码规范
- **变量命名**: 使用英文，避免中文或特殊符号（如 #）
- **保持原始列名**: 在处理数据时，必须保持Excel中的原始列名不变（包括特殊字符、空格等）
- **输出要求**: 所有最终结果必须使用 `print()` 输出到控制台

### 3. 稳健性要求
- **异常处理**: 使用 try-except 捕获可能的错误
- **数值转换**: 使用 `pd.to_numeric(series, errors='coerce')` 转换数值类型
- **空值处理**: 适当处理 NaN 值，避免计算错误
- **文件读取**: 使用 `pd.read_excel()` 读取文件时，添加 `dtype=object` 参数

### 4. 多工作表处理
- 如果Excel包含多个sheet，需要遍历处理所有相关的sheet
- 使用 `pd.read_excel(file_path, sheet_name=None)` 读取所有sheets

### 5. 输出格式
- **禁止使用Markdown格式** (如 ```python)
- **直接输出纯Python代码**
- 代码要完整可执行
- 添加必要的注释说明逻辑

### 6. 代码模板示例
```python
import pandas as pd
import warnings

pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)
warnings.simplefilter(action='ignore', category=Warning)

try:
    # 读取Excel文件
    file_path = 'PLACEHOLDER_FILE_PATH'
    df = pd.read_excel(file_path, sheet_name='Sheet1', dtype=object)
    
    # 数据处理逻辑
    # ...
    
    # 输出结果
    print("分析结果:")
    print(result)
    
except Exception as e:
    print(f"错误: {e}")
```

### 7. 文件路径占位符
- 在代码中使用 `PLACEHOLDER_FILE_PATH` 作为文件路径占位符
- 系统会自动替换为实际文件路径

现在，请根据用户的问题和提供的文件schema，生成符合以上规范的Python代码。
"""
    
    def generate_analysis_plan(
        self, 
        user_query: str, 
        file_schema: str
    ) -> str:
        """
        生成分析计划（在生成代码前，先让用户确认分析思路）
        
        Args:
            user_query: 用户问题
            file_schema: 文件schema信息
            
        Returns:
            str: 分析计划
        """
        prompt = f"""用户问题: {user_query}

文件结构信息:
{file_schema}

请分析用户的问题，并生成一个清晰的分析计划。说明：
1. 需要从哪个sheet和哪些列获取数据
2. 需要执行什么样的数据处理（筛选、聚合、计算等）
3. 最终输出什么样的结果

请用中文，简洁清晰地描述分析步骤，不要生成代码。"""
        
        try:
            plan = self.llm_client.chat(
                prompt, 
                system="你是数据分析专家，负责理解用户需求并制定分析计划。",
                temperature=0.3
            )
            logger.info(f"Generated analysis plan")
            return plan.strip()
        except Exception as e:
            logger.error(f"Error generating analysis plan: {e}", exc_info=True)
            raise
    
    def generate_code(
        self, 
        user_query: str, 
        file_schema: str,
        analysis_plan: Optional[str] = None,
        stream: bool = False
    ):
        """
        生成Python分析代码
        
        Args:
            user_query: 用户问题
            file_schema: 文件schema信息
            analysis_plan: 分析计划（可选）
            stream: 是否流式返回
            
        Returns:
            str or generator: 生成的代码
        """
        plan_section = ""
        if analysis_plan:
            plan_section = f"\n分析计划:\n{analysis_plan}\n"
        
        prompt = f"""用户问题: {user_query}
{plan_section}
文件结构信息:
{file_schema}

请生成Python代码来回答用户的问题。要求：
1. 代码必须完整可执行
2. 使用 PLACEHOLDER_FILE_PATH 作为文件路径
3. 所有结果必须用 print() 输出
4. 包含完整的异常处理
5. 不要添加任何解释性文字，只返回纯Python代码
6. 不要使用markdown格式（如 ```python）

现在请生成代码："""
        
        try:
            code = self.llm_client.chat(
                prompt,
                system=self.system_prompt,
                temperature=0.2,
                stream=stream
            )
            
            if not stream:
                # 清理可能的markdown标记
                code_cleaned = self._clean_code(code)
                logger.info(f"Generated code ({len(code_cleaned)} chars)")
                return code_cleaned
            else:
                # 流式返回时，返回生成器
                return self._stream_and_clean_code(code)
                
        except Exception as e:
            logger.error(f"Error generating code: {e}", exc_info=True)
            raise
    
    def _clean_code(self, code: str) -> str:
        """清理生成的代码，移除markdown标记"""
        code = code.strip()
        
        # 移除markdown代码块标记
        if code.startswith('```python'):
            code = code[9:]
        elif code.startswith('```'):
            code = code[3:]
        
        if code.endswith('```'):
            code = code[:-3]
        
        return code.strip()
    
    def _stream_and_clean_code(self, code_stream):
        """流式处理并清理代码"""
        buffer = ""
        started = False
        
        for chunk in code_stream:
            buffer += chunk
            
            # 检测并跳过开头的markdown标记
            if not started:
                if buffer.startswith('```python'):
                    buffer = buffer[9:]
                    started = True
                elif buffer.startswith('```'):
                    buffer = buffer[3:]
                    started = True
                elif len(buffer) > 10:  # 如果累积了足够的字符但没有markdown标记
                    started = True
            
            if started:
                # 输出buffer中的内容
                yield buffer
                buffer = ""
        
        # 输出剩余内容（去除结尾的```）
        if buffer:
            buffer = buffer.rstrip('`').rstrip()
            if buffer:
                yield buffer
    
    def replace_file_path(self, code: str, actual_file_path: str) -> str:
        """
        替换代码中的文件路径占位符
        
        Args:
            code: 生成的代码
            actual_file_path: 实际文件路径
            
        Returns:
            str: 替换后的代码
        """
        return code.replace('PLACEHOLDER_FILE_PATH', actual_file_path)
    
    def generate_pseudocode(self, python_code: str) -> str:
        """
        根据Python代码生成伪代码（便于非技术用户理解）
        
        Args:
            python_code: Python代码
            
        Returns:
            str: 伪代码
        """
        prompt = f"""请将以下Python代码转换为易于理解的伪代码，用中文描述逻辑步骤。

Python代码:
```python
{python_code}
```

要求：
1. 用简单的中文描述每个步骤
2. 避免技术术语，使用通俗易懂的语言
3. 突出关键的数据处理逻辑
4. 格式清晰，使用编号列表

请生成伪代码："""
        
        try:
            pseudocode = self.llm_client.chat(
                prompt,
                system="你是一个善于将技术内容转换为通俗语言的专家。",
                temperature=0.3
            )
            logger.info("Generated pseudocode")
            return pseudocode.strip()
        except Exception as e:
            logger.error(f"Error generating pseudocode: {e}", exc_info=True)
            return "伪代码生成失败"


def test_code_generation():
    """测试代码生成功能"""
    print("\n" + "="*60)
    print("代码生成器测试")
    print("="*60)
    
    # 模拟file schema
    mock_schema = """
文件名: 销售数据.xlsx
包含1个工作表:

## Sheet: 销售明细
- 行数: 100
- 列数: 5

列信息:
  1. 列名: '地区'
     类型: object
     样本值: '北京', '上海', '广州'
  
  2. 列名: '产品'
     类型: object
     样本值: '可口可乐', '雪碧', '芬达'
  
  3. 列名: '销售额'
     类型: object
     样本值: '1000', '2000', '1500'
"""
    
    generator = CodeGenerator()
    
    # 测试1: 生成分析计划
    print("\n测试1: 生成分析计划")
    query = "北京地区的可口可乐销售额是多少？"
    print(f"问题: {query}")
    
    plan = generator.generate_analysis_plan(query, mock_schema)
    print(f"\n分析计划:\n{plan}\n")
    
    # 测试2: 生成代码
    print("\n测试2: 生成Python代码")
    code = generator.generate_code(query, mock_schema, plan)
    print(f"\n生成的代码:\n{'-'*60}\n{code}\n{'-'*60}\n")
    
    # 测试3: 替换文件路径
    print("\n测试3: 替换文件路径")
    actual_path = "/path/to/real/file.xlsx"
    code_with_path = generator.replace_file_path(code, actual_path)
    print(f"路径已替换: PLACEHOLDER_FILE_PATH -> {actual_path}\n")
    
    # 测试4: 生成伪代码
    print("\n测试4: 生成伪代码")
    pseudocode = generator.generate_pseudocode(code)
    print(f"\n伪代码:\n{pseudocode}\n")


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    test_code_generation()