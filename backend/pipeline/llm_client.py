"""
LLM客户端封装
支持OpenAI API调用，包括聊天和嵌入功能
"""
import os
import logging
from openai import OpenAI
from typing import Optional, List

logger = logging.getLogger(f'excel_agent.{__name__}')


class LLMClient:
    """OpenAI API客户端封装"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        初始化LLM客户端
        
        Args:
            api_key: OpenAI API密钥，如果不提供则从环境变量读取
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        self.client = OpenAI(api_key=self.api_key)
        self.chat_model = os.getenv('OPENAI_CHAT_MODEL', 'gpt-4o-mini')
        self.embedding_model = os.getenv('OPENAI_EMBEDDING_MODEL', 'text-embedding-3-small')
        
        logger.info(f"LLMClient initialized with chat_model={self.chat_model}, embedding_model={self.embedding_model}")
    
    def chat(
        self, 
        prompt: str, 
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ):
        """
        调用OpenAI聊天API
        
        Args:
            prompt: 用户提示
            system: 系统提示
            temperature: 温度参数（0-2）
            max_tokens: 最大token数
            stream: 是否流式返回
            
        Returns:
            str or generator: 如果stream=False返回完整响应，否则返回生成器
        """
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat.completions.create(
                model=self.chat_model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream
            )
            
            if stream:
                # 返回生成器
                def stream_generator():
                    for chunk in response:
                        if chunk.choices[0].delta.content:
                            yield chunk.choices[0].delta.content
                return stream_generator()
            else:
                # 返回完整内容
                return response.choices[0].message.content
                
        except Exception as e:
            logger.error(f"Chat API error: {e}", exc_info=True)
            raise
    
    def get_embedding(self, text: str) -> List[float]:
        """
        获取文本的嵌入向量
        
        Args:
            text: 输入文本
            
        Returns:
            List[float]: 嵌入向量
        """
        try:
            response = self.client.embeddings.create(
                model=self.embedding_model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Embedding API error: {e}", exc_info=True)
            raise
    
    def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        批量获取文本的嵌入向量
        
        Args:
            texts: 文本列表
            
        Returns:
            List[List[float]]: 嵌入向量列表
        """
        try:
            response = self.client.embeddings.create(
                model=self.embedding_model,
                input=texts
            )
            # 确保返回顺序与输入顺序一致
            embeddings = [None] * len(texts)
            for item in response.data:
                embeddings[item.index] = item.embedding
            return embeddings
        except Exception as e:
            logger.error(f"Batch embedding API error: {e}", exc_info=True)
            raise


if __name__ == '__main__':
    # 测试代码
    logging.basicConfig(level=logging.INFO)
    
    try:
        client = LLMClient()
        
        # 测试聊天
        print("Testing chat...")
        response = client.chat("Say hello in Chinese")
        print(f"Chat response: {response}\n")
        
        # 测试流式聊天
        print("Testing streaming chat...")
        stream = client.chat("Count from 1 to 5", stream=True)
        for chunk in stream:
            print(chunk, end='', flush=True)
        print("\n")
        
        # 测试嵌入
        print("Testing embedding...")
        embedding = client.get_embedding("Hello world")
        print(f"Embedding dimension: {len(embedding)}")
        print(f"First 5 values: {embedding[:5]}\n")
        
        # 测试批量嵌入
        print("Testing batch embeddings...")
        embeddings = client.get_embeddings_batch(["Hello", "World", "Test"])
        print(f"Got {len(embeddings)} embeddings")
        
    except Exception as e:
        print(f"Error: {e}")