"""
构建Excel文件的元数据
提取列名、数据类型、样本数据和内容摘要
"""
import os
import sys
import json
import logging
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.pipeline.llm_client import LLMClient

logger = logging.getLogger(f'excel_agent_preprocessing.{__name__}')


def extract_sheet_metadata(df: pd.DataFrame, sheet_name: str) -> Dict[str, Any]:
    """
    提取单个sheet的元数据
    
    Args:
        df: pandas DataFrame
        sheet_name: sheet名称
        
    Returns:
        Dict包含列信息和样本数据
    """
    metadata = {
        "sheet_name": sheet_name,
        "row_count": len(df),
        "column_count": len(df.columns),
        "columns": []
    }
    
    # 提取每列的信息
    for col in df.columns:
        col_info = {
            "name": str(col),
            "dtype": str(df[col].dtype),
            "non_null_count": int(df[col].count()),
            "null_count": int(df[col].isna().sum()),
            "unique_count": int(df[col].nunique())
        }
        
        # 获取样本值（非空值）
        non_null_values = df[col].dropna()
        if len(non_null_values) > 0:
            sample_size = min(5, len(non_null_values))
            col_info["sample_values"] = [str(v) for v in non_null_values.head(sample_size).tolist()]
        else:
            col_info["sample_values"] = []
        
        metadata["columns"].append(col_info)
    
    # 获取前5行和后5行作为样本
    head_sample = df.head(5).to_dict(orient='records')
    tail_sample = df.tail(5).to_dict(orient='records')
    
    # 转换为字符串以避免JSON序列化问题
    metadata["head_sample"] = [
        {str(k): str(v) for k, v in row.items()} 
        for row in head_sample
    ]
    metadata["tail_sample"] = [
        {str(k): str(v) for k, v in row.items()} 
        for row in tail_sample
    ]
    
    return metadata


def generate_content_summary(metadata: Dict[str, Any], llm_client: LLMClient) -> str:
    """
    使用LLM生成文件内容摘要
    
    Args:
        metadata: 文件元数据
        llm_client: LLM客户端
        
    Returns:
        str: 内容摘要
    """
    system_prompt = """你是一个Excel数据分析专家。请根据提供的Excel文件元数据，生成一个简洁的内容摘要。

摘要应包括：
1. 这个Excel文件的主要内容和用途
2. 包含哪些关键数据字段
3. 数据的大致规模

要求：
- 摘要应该简洁明了，不超过200字
- 使用中文
- 只返回摘要内容，不要额外的解释"""

    # 构建prompt
    sheets_info = []
    for sheet in metadata['sheets']:
        columns_str = ', '.join([col['name'] for col in sheet['columns'][:10]])  # 只列出前10列
        if len(sheet['columns']) > 10:
            columns_str += f' (共{sheet["column_count"]}列)'
        
        sheet_info = f"""
Sheet名称: {sheet['sheet_name']}
行数: {sheet['row_count']}
列名: {columns_str}
前5行样本数据: {json.dumps(sheet['head_sample'][:2], ensure_ascii=False)}
"""
        sheets_info.append(sheet_info)
    
    prompt = f"""请为以下Excel文件生成内容摘要：

文件名: {metadata['file_name']}
Sheet数量: {len(metadata['sheets'])}

{''.join(sheets_info)}

请生成摘要："""
    
    try:
        summary = llm_client.chat(prompt, system=system_prompt, temperature=0.3)
        return summary.strip()
    except Exception as e:
        logger.error(f"生成摘要失败: {e}", exc_info=True)
        # 返回一个基础摘要
        return f"包含{len(metadata['sheets'])}个工作表的Excel文件，共{sum(s['row_count'] for s in metadata['sheets'])}行数据"


def build_metadata_for_file(
    file_path: str, 
    output_path: str,
    llm_client: LLMClient
) -> Dict[str, Any]:
    """
    为单个Excel文件构建元数据
    
    Args:
        file_path: Excel文件路径
        output_path: 元数据输出路径
        llm_client: LLM客户端
        
    Returns:
        Dict: 元数据字典
    """
    logger.info(f"Processing {file_path}...")
    
    try:
        # 读取所有sheets
        all_sheets = pd.read_excel(file_path, sheet_name=None, dtype=object)
        
        metadata = {
            "file_name": os.path.basename(file_path),
            "file_path": os.path.abspath(file_path),
            "sheet_count": len(all_sheets),
            "sheets": []
        }
        
        # 处理每个sheet
        for sheet_name, df in all_sheets.items():
            sheet_metadata = extract_sheet_metadata(df, sheet_name)
            metadata["sheets"].append(sheet_metadata)
        
        # 生成内容摘要
        logger.info("Generating content summary...")
        metadata["summary"] = generate_content_summary(metadata, llm_client)
        
        # 保存元数据
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Metadata saved to {output_path}")
        logger.info(f"Summary: {metadata['summary']}")
        
        return metadata
        
    except Exception as e:
        logger.error(f"Error processing {file_path}: {e}", exc_info=True)
        return None


def batch_build_metadata(
    processed_folder: str,
    metadata_output_folder: str
) -> List[Dict[str, Any]]:
    """
    批量构建元数据
    
    Args:
        processed_folder: 处理后的Excel文件夹
        metadata_output_folder: 元数据输出文件夹
        
    Returns:
        List[Dict]: 所有元数据列表
    """
    logger.info(f"Building metadata for files in {processed_folder}...")
    
    # 初始化LLM客户端
    llm_client = LLMClient()
    
    # 获取所有Excel文件
    excel_files = list(Path(processed_folder).glob('*.xlsx'))
    if not excel_files:
        logger.warning(f"No Excel files found in {processed_folder}")
        return []
    
    logger.info(f"Found {len(excel_files)} Excel files")
    
    all_metadata = []
    for excel_file in excel_files:
        file_name = excel_file.stem
        metadata_path = os.path.join(
            metadata_output_folder, 
            f"{file_name}_metadata.json"
        )
        
        metadata = build_metadata_for_file(
            str(excel_file),
            metadata_path,
            llm_client
        )
        
        if metadata:
            all_metadata.append(metadata)
    
    logger.info(f"Successfully processed {len(all_metadata)} files")
    return all_metadata


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 配置路径
    processed_folder = './backend/files/processed'
    metadata_folder = './backend/files/processed'
    
    # 批量构建元数据
    metadata_list = batch_build_metadata(processed_folder, metadata_folder)
    
    print(f"\n✅ Metadata建完成！共处理 {len(metadata_list)} 个文件")