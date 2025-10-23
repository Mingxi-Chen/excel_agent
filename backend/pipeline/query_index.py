"""
语义检索模块
使用FAISS向量索引快速找到与用户问题最相关的Excel文件
"""
import os
import sys
import logging
import numpy as np
from typing import List, Dict, Any, Optional

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.pipeline.llm_client import LLMClient
from backend.preprocess.build_vector_store import VectorStore

logger = logging.getLogger(f'excel_agent.{__name__}')


class QueryEngine:
    """查询引擎：负责语义检索和结果处理"""
    
    def __init__(
        self, 
        vector_store_path: str = './files/vector_store',
        llm_client: Optional[LLMClient] = None
    ):
        """
        初始化查询引擎
        
        Args:
            vector_store_path: 向量存储路径
            llm_client: LLM客户端实例
        """
        self.vector_store_path = vector_store_path
        self.llm_client = llm_client or LLMClient()
        
        # 加载向量索引
        index_file = os.path.join(vector_store_path, 'faiss_index.bin')
        metadata_file = os.path.join(vector_store_path, 'index_metadata.pkl')
        
        if not os.path.exists(index_file) or not os.path.exists(metadata_file):
            raise FileNotFoundError(
                f"向量索引文件不存在。请先运行预处理流程。\n"
                f"Expected: {index_file} and {metadata_file}"
            )
        
        self.vector_store = VectorStore.load(index_file, metadata_file)
        logger.info(f"Loaded vector store with {self.vector_store.index.ntotal} documents")
    
    def search(
        self, 
        query: str, 
        top_k: int = 3,
        return_full_metadata: bool = True
    ) -> List[Dict[str, Any]]:
        """
        执行语义搜索
        
        Args:
            query: 用户查询问题
            top_k: 返回前k个最相关的结果
            return_full_metadata: 是否返回完整的元数据
            
        Returns:
            List[Dict]: 搜索结果列表
        """
        logger.info(f"Searching for: {query}")
        
        # 获取查询的嵌入向量
        query_embedding = np.array(self.llm_client.get_embedding(query))
        
        # 执行检索
        results = self.vector_store.search(query_embedding, top_k=top_k)
        
        # 格式化结果
        formatted_results = []
        for result in results:
            metadata = result['metadata']
            formatted_result = {
                'rank': result['rank'],
                'similarity': result['similarity'],
                'distance': result['distance'],
                'file_name': metadata['file_name'],
                'file_path': metadata['file_path'],
                'summary': metadata['summary'],
                'sheet_count': metadata['sheet_count']
            }
            
            if return_full_metadata:
                formatted_result['sheets'] = metadata['sheets']
            else:
                # 只返回基本的sheet信息
                formatted_result['sheets_info'] = [
                    {
                        'sheet_name': sheet['sheet_name'],
                        'row_count': sheet['row_count'],
                        'column_count': sheet['column_count'],
                        'columns': [col['name'] for col in sheet['columns']]
                    }
                    for sheet in metadata['sheets']
                ]
            
            formatted_results.append(formatted_result)
            
            logger.info(
                f"[{result['rank']}] {metadata['file_name']} "
                f"(similarity: {result['similarity']:.3f})"
            )
        
        return formatted_results
    
    def get_file_schema(self, file_path: str) -> Dict[str, Any]:
        """
        获取指定文件的详细schema信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            Dict: 文件的schema信息
        """
        # 在vector_store的metadata_list中查找
        for metadata in self.vector_store.metadata_list:
            if metadata['file_path'] == file_path:
                return metadata
        
        logger.warning(f"File not found in index: {file_path}")
        return None
    
    def format_schema_for_llm(self, search_result: Dict[str, Any]) -> str:
        """
        将schema格式化为适合LLM理解的文本
        
        Args:
            search_result: 搜索结果
            
        Returns:
            str: 格式化的schema文本
        """
        lines = []
        lines.append(f"文件名: {search_result['file_name']}")
        lines.append(f"文件路径: {search_result['file_path']}")
        lines.append(f"内容摘要: {search_result['summary']}")
        lines.append(f"\n共有 {search_result['sheet_count']} 个工作表:\n")
        
        for sheet in search_result['sheets']:
            lines.append(f"## Sheet: {sheet['sheet_name']}")
            lines.append(f"- 行数: {sheet['row_count']}")
            lines.append(f"- 列数: {sheet['column_count']}")
            lines.append(f"\n列信息:")
            
            for i, col in enumerate(sheet['columns'], 1):
                lines.append(f"  {i}. 列名: '{col['name']}'")
                lines.append(f"     类型: {col['dtype']}")
                lines.append(f"     非空值: {col['non_null_count']}/{sheet['row_count']}")
                lines.append(f"     唯一值数量: {col['unique_count']}")
                if col['sample_values']:
                    sample_str = ', '.join([f"'{v}'" for v in col['sample_values'][:3]])
                    lines.append(f"     样本值: {sample_str}")
                lines.append("")
            
            # 添加前几行样本数据
            if sheet.get('head_sample'):
                lines.append(f"\n前3行数据样本:")
                for idx, row in enumerate(sheet['head_sample'][:3], 1):
                    lines.append(f"  行{idx}: {row}")
                lines.append("")
        
        return '\n'.join(lines)


def interactive_search():
    """交互式搜索测试"""
    print("\n" + "="*60)
    print("Excel智能体 - 语义搜索引擎")
    print("="*60)
    
    try:
        engine = QueryEngine()
        print(f"✅ 成功加载向量索引 ({engine.vector_store.index.ntotal} 个文档)")
        
        while True:
            print("\n" + "-"*60)
            query = input("请输入查询问题 (输入 'q' 退出): ").strip()
            
            if query.lower() == 'q':
                print("再见！")
                break
            
            if not query:
                continue
            
            print(f"\n🔍 搜索中...")
            results = engine.search(query, top_k=3, return_full_metadata=False)
            
            print(f"\n找到 {len(results)} 个相关文件:\n")
            
            for result in results:
                print(f"[{result['rank']}] {result['file_name']}")
                print(f"    相似度: {result['similarity']:.3f}")
                print(f"    摘要: {result['summary']}")
                print(f"    包含 {result['sheet_count']} 个工作表")
                
                for sheet_info in result['sheets_info']:
                    print(f"      - {sheet_info['sheet_name']}: "
                          f"{sheet_info['row_count']}行 × {sheet_info['column_count']}列")
                print()
    
    except FileNotFoundError as e:
        print(f"\n❌ 错误: {e}")
        print("请先运行预处理流程: python -m backend.preprocess.batch_preprocess")
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        print(f"\n❌ 发生错误: {e}")


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 交互式搜索
    interactive_search()