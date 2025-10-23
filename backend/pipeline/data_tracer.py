"""
数据溯源分析器
分析执行的代码，识别使用了哪些数据列
"""
import os
import sys
import logging
import re
from typing import List, Dict, Any, Optional

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.pipeline.llm_client import LLMClient

logger = logging.getLogger(f'excel_agent.{__name__}')


class DataTracer:
    """数据溯源分析器"""
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        初始化数据溯源分析器
        
        Args:
            llm_client: LLM客户端实例
        """
        self.llm_client = llm_client or LLMClient()
    
    def trace_data_usage(
        self, 
        code: str, 
        file_schema: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        分析代码中使用的数据列
        
        Args:
            code: 执行的Python代码
            file_schema: 文件schema信息
            
        Returns:
            Dict: 数据使用情况
                - file_name: 文件名
                - sheets_used: 使用的sheet列表
                - columns_used: 使用的列列表
                - operations: 执行的操作列表
        """
        logger.info("Tracing data usage...")
        
        # 构建schema摘要
        schema_summary = self._build_schema_summary(file_schema)
        
        # 使用LLM分析
        system_prompt = """你是一个Python代码分析专家，负责分析数据分析代码中使用了哪些数据源和数据列。

请仔细分析提供的代码，识别：
1. 使用了哪些Excel sheet
2. 使用了哪些数据列
3. 对这些列执行了什么操作（筛选、聚合、计算等）

以JSON格式返回结果：
{
    "sheets_used": ["sheet1", "sheet2"],
    "columns_used": [
        {"column": "列名1", "operations": ["筛选", "求和"]},
        {"column": "列名2", "operations": ["排序"]}
    ],
    "summary": "简要说明数据使用情况"
}
"""
        
        prompt = f"""请分析以下Python代码中的数据使用情况：

代码:
```python
{code}
```

文件结构:
{schema_summary}

请返回JSON格式的分析结果。"""
        
        try:
            response = self.llm_client.chat(
                prompt,
                system=system_prompt,
                temperature=0.2
            )
            
            # 解析JSON
            import json
            response_cleaned = response.strip()
            if response_cleaned.startswith('```json'):
                response_cleaned = response_cleaned[7:]
            if response_cleaned.startswith('```'):
                response_cleaned = response_cleaned[3:]
            if response_cleaned.endswith('```'):
                response_cleaned = response_cleaned[:-3]
            response_cleaned = response_cleaned.strip()
            
            trace_result = json.loads(response_cleaned)
            trace_result['file_name'] = file_schema.get('file_name', '')
            
            logger.info(f"Traced {len(trace_result.get('columns_used', []))} columns")
            return trace_result
            
        except Exception as e:
            logger.error(f"Error tracing data: {e}", exc_info=True)
            return {
                'file_name': file_schema.get('file_name', ''),
                'sheets_used': [],
                'columns_used': [],
                'summary': '数据溯源分析失败'
            }
    
    def _build_schema_summary(self, file_schema: Dict[str, Any]) -> str:
        """构建简化的schema摘要"""
        lines = []
        lines.append(f"文件: {file_schema.get('file_name', 'Unknown')}")
        
        for sheet in file_schema.get('sheets', []):
            lines.append(f"\nSheet: {sheet['sheet_name']}")
            columns = [col['name'] for col in sheet.get('columns', [])]
            lines.append(f"列: {', '.join(columns[:20])}")  # 只列出前20列
        
        return '\n'.join(lines)
    
    def format_trace_result(self, trace_result: Dict[str, Any]) -> str:
        """
        格式化溯源结果为易读的文本
        
        Args:
            trace_result: 溯源结果
            
        Returns:
            str: 格式化的文本
        """
        lines = []
        lines.append("=" * 60)
        lines.append("数据溯源信息")
        lines.append("=" * 60)
        
        lines.append(f"\n文件: {trace_result.get('file_name', 'Unknown')}")
        
        sheets = trace_result.get('sheets_used', [])
        if sheets:
            lines.append(f"\n使用的工作表: {', '.join(sheets)}")
        
        columns = trace_result.get('columns_used', [])
        if columns:
            lines.append(f"\n使用的数据列 ({len(columns)}个):")
            for col_info in columns:
                col_name = col_info.get('column', 'Unknown')
                operations = col_info.get('operations', [])
                ops_str = ', '.join(operations) if operations else '读取'
                lines.append(f"  - {col_name}: {ops_str}")
        
        summary = trace_result.get('summary', '')
        if summary:
            lines.append(f"\n总结: {summary}")
        
        lines.append("=" * 60)
        
        return '\n'.join(lines)


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 测试
    tracer = DataTracer()
    
    # 模拟代码和schema
    test_code = """
import pandas as pd

df = pd.read_excel('test.xlsx', sheet_name='销售数据')

# 筛选北京地区
beijing_data = df[df['地区'] == '北京']

# 计算总销售额
total_sales = beijing_data['销售额'].sum()

print(f"北京地区总销售额: {total_sales}")
"""
    
    test_schema = {
        'file_name': 'test.xlsx',
        'sheets': [
            {
                'sheet_name': '销售数据',
                'columns': [
                    {'name': '地区'},
                    {'name': '销售额'},
                    {'name': '日期'}
                ]
            }
        ]
    }
    
    result = tracer.trace_data_usage(test_code, test_schema)
    print(tracer.format_trace_result(result))