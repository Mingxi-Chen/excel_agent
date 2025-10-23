"""
Python代码执行器
在隔离的Jupyter内核中安全执行生成的代码
"""
import os
import sys
import logging
import queue
import time
from typing import Dict, Any, Optional, Generator
from jupyter_client import KernelManager

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

logger = logging.getLogger(f'excel_agent.{__name__}')


class CodeExecutor:
    """Python代码执行器（基于Jupyter内核）"""
    
    def __init__(self, timeout: int = 60):
        """
        初始化代码执行器
        
        Args:
            timeout: 代码执行超时时间（秒）
        """
        self.timeout = timeout
        self.km = None
        self.kc = None
        self._start_kernel()
    
    def _start_kernel(self):
        """启动Jupyter内核"""
        try:
            logger.info("Starting Jupyter kernel...")
            self.km = KernelManager()
            self.km.start_kernel()
            self.kc = self.km.client()
            self.kc.start_channels()
            
            # 等待内核就绪
            self.kc.wait_for_ready(timeout=30)
            logger.info("Jupyter kernel started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start kernel: {e}", exc_info=True)
            raise
    
    def execute(
        self, 
        code: str, 
        stream_output: bool = False
    ) -> Dict[str, Any]:
        """
        执行Python代码
        
        Args:
            code: Python代码
            stream_output: 是否流式返回输出
            
        Returns:
            Dict: 执行结果
                - success: bool, 是否成功
                - output: str, 标准输出
                - error: str, 错误信息
                - execution_time: float, 执行时间（秒）
        """
        if stream_output:
            return self._execute_stream(code)
        else:
            return self._execute_sync(code)
    
    def _execute_sync(self, code: str) -> Dict[str, Any]:
        """同步执行（等待完成后返回所有输出）"""
        logger.info(f"Executing code ({len(code)} chars)...")
        start_time = time.time()
        
        result = {
            'success': False,
            'output': '',
            'error': '',
            'execution_time': 0.0
        }
        
        try:
            # 执行代码
            msg_id = self.kc.execute(code, store_history=False)
            
            # 收集输出
            outputs = []
            errors = []
            
            while True:
                try:
                    msg = self.kc.get_iopub_msg(timeout=self.timeout)
                    msg_type = msg['header']['msg_type']
                    content = msg['content']
                    
                    # 处理不同类型的消息
                    if msg_type == 'stream':
                        # 标准输出/错误输出
                        outputs.append(content['text'])
                    
                    elif msg_type == 'execute_result':
                        # 表达式结果
                        if 'data' in content and 'text/plain' in content['data']:
                            outputs.append(content['data']['text/plain'])
                    
                    elif msg_type == 'display_data':
                        # 显示数据（如图表）
                        if 'data' in content and 'text/plain' in content['data']:
                            outputs.append(content['data']['text/plain'])
                    
                    elif msg_type == 'error':
                        # 错误信息
                        error_msg = '\n'.join(content['traceback'])
                        errors.append(error_msg)
                    
                    elif msg_type == 'status':
                        # 执行状态
                        if content['execution_state'] == 'idle':
                            # 执行完成
                            break
                
                except queue.Empty:
                    logger.warning("Timeout waiting for kernel response")
                    errors.append("执行超时")
                    break
            
            # 整理结果
            result['output'] = ''.join(outputs)
            result['error'] = '\n'.join(errors) if errors else ''
            result['success'] = len(errors) == 0
            result['execution_time'] = time.time() - start_time
            
            if result['success']:
                logger.info(f"Code executed successfully in {result['execution_time']:.2f}s")
            else:
                logger.error(f"Code execution failed: {result['error']}")
            
        except Exception as e:
            result['error'] = str(e)
            result['execution_time'] = time.time() - start_time
            logger.error(f"Execution error: {e}", exc_info=True)
        
        return result
    
    def _execute_stream(self, code: str) -> Generator[Dict[str, Any], None, None]:
        """流式执行（实时返回输出）"""
        logger.info(f"Executing code in streaming mode ({len(code)} chars)...")
        start_time = time.time()
        
        try:
            # 执行代码
            msg_id = self.kc.execute(code, store_history=False)
            
            # 实时yield输出
            while True:
                try:
                    msg = self.kc.get_iopub_msg(timeout=self.timeout)
                    msg_type = msg['header']['msg_type']
                    content = msg['content']
                    
                    if msg_type == 'stream':
                        yield {
                            'type': 'output',
                            'content': content['text'],
                            'success': True
                        }
                    
                    elif msg_type == 'execute_result':
                        if 'data' in content and 'text/plain' in content['data']:
                            yield {
                                'type': 'result',
                                'content': content['data']['text/plain'],
                                'success': True
                            }
                    
                    elif msg_type == 'display_data':
                        if 'data' in content:
                            yield {
                                'type': 'display',
                                'content': content['data'],
                                'success': True
                            }
                    
                    elif msg_type == 'error':
                        error_msg = '\n'.join(content['traceback'])
                        yield {
                            'type': 'error',
                            'content': error_msg,
                            'success': False
                        }
                    
                    elif msg_type == 'status':
                        if content['execution_state'] == 'idle':
                            # 执行完成
                            yield {
                                'type': 'complete',
                                'content': '',
                                'success': True,
                                'execution_time': time.time() - start_time
                            }
                            break
                
                except queue.Empty:
                    yield {
                        'type': 'error',
                        'content': '执行超时',
                        'success': False
                    }
                    break
        
        except Exception as e:
            logger.error(f"Stream execution error: {e}", exc_info=True)
            yield {
                'type': 'error',
                'content': str(e),
                'success': False
            }
    
    def restart_kernel(self):
        """重启内核"""
        logger.info("Restarting kernel...")
        try:
            if self.km:
                self.km.restart_kernel()
                self.kc.wait_for_ready(timeout=30)
                logger.info("Kernel restarted successfully")
        except Exception as e:
            logger.error(f"Failed to restart kernel: {e}", exc_info=True)
            # 如果重启失败，尝试创建新内核
            self.shutdown()
            self._start_kernel()
    
    def shutdown(self):
        """关闭内核"""
        logger.info("Shutting down kernel...")
        try:
            if self.kc:
                self.kc.stop_channels()
            if self.km:
                self.km.shutdown_kernel()
            logger.info("Kernel shut down successfully")
        except Exception as e:
            logger.error(f"Error during shutdown: {e}", exc_info=True)
    
    def __del__(self):
        """析构函数：确保内核被正确关闭"""
        self.shutdown()
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.shutdown()


def test_executor():
    """测试代码执行器"""
    print("\n" + "="*60)
    print("代码执行器测试")
    print("="*60)
    
    # 测试1: 简单代码执行
    print("\n测试1: 简单Python代码")
    with CodeExecutor() as executor:
        code = """
import pandas as pd

print("Hello from Jupyter kernel!")
print("Computing 2 + 2 =", 2 + 2)

# 创建一个简单的DataFrame
df = pd.DataFrame({
    'A': [1, 2, 3],
    'B': [4, 5, 6]
})

print("\\nDataFrame:")
print(df)
"""
        result = executor.execute(code)
        
        print(f"\n执行结果:")
        print(f"  成功: {result['success']}")
        print(f"  执行时间: {result['execution_time']:.2f}秒")
        print(f"\n输出:\n{result['output']}")
        
        if result['error']:
            print(f"\n错误:\n{result['error']}")
    
    # 测试2: 错误处理
    print("\n" + "="*60)
    print("测试2: 错误代码")
    with CodeExecutor() as executor:
        code = """
print("Before error")
x = 1 / 0  # 这会产生错误
print("After error")  # 这不会执行
"""
        result = executor.execute(code)
        
        print(f"\n执行结果:")
        print(f"  成功: {result['success']}")
        print(f"  输出: {result['output']}")
        print(f"  错误: {result['error'][:200]}...")  # 只显示前200个字符
    
    # 测试3: 流式执行
    print("\n" + "="*60)
    print("测试3: 流式执行")
    with CodeExecutor() as executor:
        code = """
import time

for i in range(5):
    print(f"Step {i+1}/5")
    time.sleep(0.5)

print("\\nDone!")
"""
        print("\n流式输出:")
        for msg in executor.execute(code, stream_output=True):
            if msg['type'] == 'output':
                print(f"  [OUTPUT] {msg['content'].strip()}")
            elif msg['type'] == 'error':
                print(f"  [ERROR] {msg['content']}")
            elif msg['type'] == 'complete':
                print(f"  [COMPLETE] 执行时间: {msg['execution_time']:.2f}秒")


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    test_executor()