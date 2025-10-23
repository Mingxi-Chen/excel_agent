"""
构建FAISS向量索引
用于快速语义检索Excel文件
"""
import os
import sys
import json
import logging
import pickle
import numpy as np
from pathlib import Path
from typing import List, Dict, Any
import faiss

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.pipeline.llm_client import LLMClient

logger = logging.getLogger(f'excel_agent_preprocessing.{__name__}')


class VectorStore:
    """FAISS向量存储"""
    
    def __init__(self, dimension: int = 1536):
        """
        初始化向量存储
        
        Args:
            dimension: 向量维度（text-embedding-3-small是1536维）
        """
        self.dimension = dimension
        # 使用L2距离的索引
        self.index = faiss.IndexFlatL2(dimension)
        self.metadata_list = []  # 存储与向量对应的元数据
        
    def add_documents(
        self, 
        embeddings: np.ndarray, 
        metadata_list: List[Dict[str, Any]]
    ):
        """
        添加文档到索引
        
        Args:
            embeddings: 嵌入向量数组 shape=(n, dimension)
            metadata_list: 元数据列表
        """
        if len(embeddings) != len(metadata_list):
            raise ValueError("embeddings和metadata_list长度不匹配")
        
        # 确保是float32类型
        embeddings = embeddings.astype('float32')
        
        # 添加到索引
        self.index.add(embeddings)
        self.metadata_list.extend(metadata_list)
        
        logger.info(f"Added {len(embeddings)} documents to index")
    
    def search(
        self, 
        query_embedding: np.ndarray, 
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        搜索最相似的文档
        
        Args:
            query_embedding: 查询向量
            top_k: 返回前k个结果
            
        Returns:
            List[Dict]: 包含distance和metadata的结果列表
        """
        # 确保是正确的shape和类型
        if len(query_embedding.shape) == 1:
            query_embedding = query_embedding.reshape(1, -1)
        query_embedding = query_embedding.astype('float32')
        
        # 搜索
        distances, indices = self.index.search(query_embedding, top_k)
        
        # 构建结果
        results = []
        for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < len(self.metadata_list):  # 确保索引有效
                results.append({
                    'rank': i + 1,
                    'distance': float(dist),
                    'similarity': 1 / (1 + float(dist)),  # 转换为相似度分数
                    'metadata': self.metadata_list[idx]
                })
        
        return results
    
    def save(self, index_path: str, metadata_path: str):
        """
        保存索引和元数据
        
        Args:
            index_path: 索引文件路径
            metadata_path: 元数据文件路径
        """
        os.makedirs(os.path.dirname(index_path), exist_ok=True)
        
        # 保存FAISS索引
        faiss.write_index(self.index, index_path)
        
        # 保存元数据
        with open(metadata_path, 'wb') as f:
            pickle.dump(self.metadata_list, f)
        
        logger.info(f"Index saved to {index_path}")
        logger.info(f"Metadata saved to {metadata_path}")
    
    @classmethod
    def load(cls, index_path: str, metadata_path: str) -> 'VectorStore':
        """
        加载索引和元数据
        
        Args:
            index_path: 索引文件路径
            metadata_path: 元数据文件路径
            
        Returns:
            VectorStore实例
        """
        # 加载FAISS索引
        index = faiss.read_index(index_path)
        
        # 加载元数据
        with open(metadata_path, 'rb') as f:
            metadata_list = pickle.load(f)
        
        # 创建VectorStore实例
        vector_store = cls(dimension=index.d)
        vector_store.index = index
        vector_store.metadata_list = metadata_list
        
        logger.info(f"Loaded index with {index.ntotal} vectors")
        return vector_store


def build_vector_store(
    metadata_folder: str,
    output_folder: str,
    llm_client: LLMClient = None
) -> VectorStore:
    """
    从元数据构建向量存储
    
    Args:
        metadata_folder: 元数据文件夹
        output_folder: 输出文件夹
        llm_client: LLM客户端
        
    Returns:
        VectorStore实例
    """
    if llm_client is None:
        llm_client = LLMClient()
    
    # 读取所有元数据文件
    metadata_files = list(Path(metadata_folder).glob('*_metadata.json'))
    if not metadata_files:
        logger.warning(f"No metadata files found in {metadata_folder}")
        return None
    
    logger.info(f"Found {len(metadata_files)} metadata files")
    
    # 收集所有需要嵌入的文本和对应的元数据
    texts_to_embed = []
    document_metadata = []
    
    for metadata_file in metadata_files:
        try:
            with open(metadata_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            # 使用summary作为嵌入文本
            summary = metadata.get('summary', '')
            if not summary:
                logger.warning(f"No summary found in {metadata_file}")
                continue
            
            texts_to_embed.append(summary)
            document_metadata.append({
                'file_name': metadata['file_name'],
                'file_path': metadata['file_path'],
                'summary': summary,
                'sheet_count': metadata['sheet_count'],
                'sheets': metadata['sheets']
            })
            
        except Exception as e:
            logger.error(f"Error reading {metadata_file}: {e}")
            continue
    
    if not texts_to_embed:
        logger.error("No valid documents to embed")
        return None
    
    logger.info(f"Embedding {len(texts_to_embed)} documents...")
    
    # 批量获取嵌入
    embeddings = llm_client.get_embeddings_batch(texts_to_embed)
    embeddings_array = np.array(embeddings, dtype='float32')
    
    # 创建向量存储
    vector_store = VectorStore(dimension=embeddings_array.shape[1])
    vector_store.add_documents(embeddings_array, document_metadata)
    
    # 保存
    index_path = os.path.join(output_folder, 'faiss_index.bin')
    metadata_path = os.path.join(output_folder, 'index_metadata.pkl')
    vector_store.save(index_path, metadata_path)
    
    return vector_store


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 配置路径
    metadata_folder = './backend/files/processed'
    vector_store_folder = './backend/files/vector_store'
    
    # 构建向量存储
    vector_store = build_vector_store(metadata_folder, vector_store_folder)
    
    if vector_store:
        print(f"\n✅ 向量索引构建完成！")
        print(f"   索引文档数: {vector_store.index.ntotal}")
        
        # 测试搜索
        print("\n🔍 测试搜索功能...")
        llm_client = LLMClient()
        test_query = "销售数据"
        query_embedding = np.array(llm_client.get_embedding(test_query))
        results = vector_store.search(query_embedding, top_k=3)
        
        print(f"查询: '{test_query}'")
        for result in results:
            print(f"  [{result['rank']}] {result['metadata']['file_name']} (相似度: {result['similarity']:.3f})")
            print(f"      {result['metadata']['summary'][:100]}...")