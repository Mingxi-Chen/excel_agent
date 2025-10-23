"""
完整的查询流水线
整合检索、代码生成、执行、溯源等所有步骤
"""
import os
import sys
import logging
from typing import Dict, Any, Optional

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.pipeline.llm_client import LLMClient
from backend.pipeline.query_index import QueryEngine
from backend.pipeline.code_generator import CodeGenerator
from backend.pipeline.execute_python import CodeExecutor
from backend.pipeline.data_tracer import DataTracer

logger = logging.getLogger(f'excel_agent.{__name__}')


class QueryPipeline:
    """完整的查询流水线"""
    
    def __init__(
        self,
        vector_store_path: str = './backend/files/vector_store',
        llm_client: Optional[LLMClient] = None
    ):
        """
        初始化查询流水线
        
        Args:
            vector_store_path: 向量存储路径
            llm_client: LLM客户端实例
        """
        self.llm_client = llm_client or LLMClient()
        self.query_engine = QueryEngine(vector_store_path, self.llm_client)
        self.code_generator = CodeGenerator(self.llm_client)
        self.data_tracer = DataTracer(self.llm_client)
        
        logger.info("Query pipeline initialized")
    
    def process_query(
        self, 
        user_query: str,
        top_k: int = 1,
        generate_plan: bool = True
    ) -> Dict[str, Any]:
        """
        处理用户查询的完整流程
        
        Args:
            user_query: 用户问题
            top_k: 检索文件数量
            generate_plan: 是否生成分析计划
            
        Returns:
            Dict: 完整的处理结果
        """
        logger.info(f"Processing query: {user_query}")
        
        result = {
            'query': user_query,
            'search_results': [],
            'analysis_plan': '',
            'code': '',
            'execution_result': {},
            'data_trace': {},
            'success': False
        }
        
        try:
            # 步骤1: 语义检索
            logger.info("Step 1: Semantic search")
            search_results = self.query_engine.search(user_query, top_k=top_k)
            result['search_results'] = search_results
            
            if not search_results:
                result['error'] = '未找到相关的Excel文件'
                return result
            
            # 使用最相关的文件
            top_result = search_results[0]
            file_path = top_result['file_path']
            file_schema_text = self.query_engine.format_schema_for_llm(top_result)
            
            # 步骤2: 生成分析计划
            if generate_plan:
                logger.info("Step 2: Generate analysis plan")
                analysis_plan = self.code_generator.generate_analysis_plan(
                    user_query,
                    file_schema_text
                )
                result['analysis_plan'] = analysis_plan
            else:
                analysis_plan = None
            
            # 步骤3: 生成代码
            logger.info("Step 3: Generate code")
            code = self.code_generator.generate_code(
                user_query,
                file_schema_text,
                analysis_plan
            )
            
            # 替换文件路径
            code = self.code_generator.replace_file_path(code, file_path)
            result['code'] = code
            
            # 步骤4: 执行代码
            logger.info("Step 4: Execute code")
            with CodeExecutor(timeout=60) as executor:
                execution_result = executor.execute(code)
                result['execution_result'] = execution_result
            
            # 步骤5: 数据溯源
            if execution_result['success']:
                logger.info("Step 5: Trace data usage")
                data_trace = self.data_tracer.trace_data_usage(code, top_result)
                result['data_trace'] = data_trace
            
            result['success'] = execution_result['success']
            logger.info(f"Query processing complete (success={result['success']})")
            
        except Exception as e:
            logger.error(f"Error processing query: {e}", exc_info=True)
            result['error'] = str(e)
        
        return result
    
    def print_result(self, result: Dict[str, Any]):
        """打印结果（格式化输出）"""
        print("\n" + "="*80)
        print(f"查询: {result['query']}")
        print("="*80)
        
        # 检索结果
        if result['search_results']:
            print("\n📁 相关文件:")
            for sr in result['search_results']:
                print(f"  - {sr['file_name']} (相似度: {sr['similarity']:.3f})")
                print(f"    {sr['summary']}")
        
        # 分析计划
        if result.get('analysis_plan'):
            print("\n📋 分析计划:")
            print(result['analysis_plan'])
        
        # 生成的代码
        if result.get('code'):
            print("\n💻 生成的代码:")
            print("-" * 80)
            print(result['code'])
            print("-" * 80)
        
        # 执行结果
        if result.get('execution_result'):
            exec_result = result['execution_result']
            print(f"\n⚡ 执行结果 (耗时: {exec_result.get('execution_time', 0):.2f}秒):")
            
            if exec_result.get('success'):
                print("✅ 执行成功")
                if exec_result.get('output'):
                    print("\n输出:")
                    print(exec_result['output'])
            else:
                print("❌ 执行失败")
                if exec_result.get('error'):
                    print(f"\n错误: {exec_result['error']}")
        
        # 数据溯源
        if result.get('data_trace'):
            trace = result['data_trace']
            print("\n🔍 数据溯源:")
            print(self.data_tracer.format_trace_result(trace))
        
        print("="*80 + "\n")


def interactive_query():
    """交互式查询测试"""
    print("\n" + "="*80)
    print("Excel智能体 - 交互式查询")
    print("="*80)
    
    try:
        pipeline = QueryPipeline()
        print("✅ 流水线初始化成功\n")
        
        while True:
            print("-" * 80)
            query = input("请输入您的问题 (输入 'q' 退出): ").strip()
            
            if query.lower() == 'q':
                print("再见！")
                break
            
            if not query:
                continue
            
            print("\n🚀 处理中...\n")
            result = pipeline.process_query(query)
            pipeline.print_result(result)
    
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        print(f"\n❌ 错误: {e}")


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    interactive_query()