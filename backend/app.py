"""
Excel智能体后端API
基于FastAPI，使用SSE流式返回分析结果
"""
import os
import sys
import logging
import json
import asyncio
from typing import Optional, AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.pipeline.llm_client import LLMClient
from backend.pipeline.query_index import QueryEngine
from backend.pipeline.code_generator import CodeGenerator
from backend.pipeline.execute_python import CodeExecutor
from backend.pipeline.data_tracer import DataTracer

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('excel_agent.api')

# 全局变量：存储初始化的组件
query_engine = None
code_generator = None
data_tracer = None
llm_client = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    global query_engine, code_generator, data_tracer, llm_client
    
    # 启动时初始化
    logger.info("Initializing Excel Agent API...")
    try:
        llm_client = LLMClient()
        query_engine = QueryEngine(llm_client=llm_client)
        code_generator = CodeGenerator(llm_client=llm_client)
        data_tracer = DataTracer(llm_client=llm_client)
        logger.info("✅ All components initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize: {e}", exc_info=True)
        raise
    
    yield
    
    # 关闭时清理
    logger.info("Shutting down Excel Agent API...")


# 创建FastAPI应用
app = FastAPI(
    title="Excel智能体API",
    description="使用自然语言查询和分析Excel文件",
    version="1.0.0",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== 数据模型 ====================

class QueryRequest(BaseModel):
    """查询请求模型"""
    query: str = Field(..., description="用户的自然语言问题")
    top_k: int = Field(default=1, description="检索的文件数量", ge=1, le=5)
    generate_plan: bool = Field(default=True, description="是否生成分析计划")
    chat_id: Optional[str] = Field(default=None, description="会话ID")
    response_id: Optional[str] = Field(default=None, description="响应ID")


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    message: str
    components: dict


# ==================== SSE工具函数 ====================

def format_sse_message(
    answer: str,
    finished: int,
    content_type: str,
    content_status: str,
    chat_id: Optional[str] = None,
    response_id: Optional[str] = None,
    error: Optional[str] = None
) -> str:
    """
    格式化SSE消息
    
    Args:
        answer: 内容
        finished: 0=进行中, 1=结束
        content_type: 'code' | 'data' | 'result'
        content_status: 'start' | 'in_progress' | 'end'
        chat_id: 会话ID
        response_id: 响应ID
        error: 错误信息
        
    Returns:
        str: SSE格式的消息
    """
    payload = {
        'success': True if error is None else False,
        'data': {
            'answer': answer,
            'finished': finished,
            'content_type': content_type,
            'content_status': content_status,
            'chat_id': chat_id,
            'response_id': response_id,
        }
    }
    
    if error:
        payload['success'] = False
        payload['error'] = error
    
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


# ==================== API端点 ====================

@app.get("/", response_model=dict)
async def root():
    """根路径"""
    return {
        "message": "Excel智能体API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查"""
    components_status = {
        "llm_client": llm_client is not None,
        "query_engine": query_engine is not None,
        "code_generator": code_generator is not None,
        "data_tracer": data_tracer is not None,
    }
    
    all_healthy = all(components_status.values())
    
    return {
        "status": "healthy" if all_healthy else "unhealthy",
        "message": "All systems operational" if all_healthy else "Some components failed",
        "components": components_status
    }


@app.get("/api/files")
async def list_files():
    """列出所有可用的Excel文件"""
    try:
        files = []
        for metadata in query_engine.vector_store.metadata_list:
            files.append({
                "file_name": metadata['file_name'],
                "file_path": metadata['file_path'],
                "summary": metadata['summary'],
                "sheet_count": metadata['sheet_count']
            })
        
        return {
            "success": True,
            "count": len(files),
            "files": files
        }
    except Exception as e:
        logger.error(f"Error listing files: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/query")
async def query_streaming(request: QueryRequest):
    """
    查询接口（SSE流式返回）
    
    三阶段流式输出：
    1. code: 生成的Python代码
    2. data: 执行结果数据
    3. result: 最终结论和数据溯源
    """
    
    async def generate_stream() -> AsyncGenerator[str, None]:
        """生成SSE流"""
        try:
            user_query = request.query
            chat_id = request.chat_id
            response_id = request.response_id
            
            logger.info(f"Processing query: {user_query}")
            
            # ===== 阶段0: 检索相关文件 =====
            logger.info("Phase 0: Searching for relevant files")
            search_results = query_engine.search(user_query, top_k=request.top_k)
            
            if not search_results:
                yield format_sse_message(
                    answer="未找到相关的Excel文件",
                    finished=1,
                    content_type="result",
                    content_status="end",
                    chat_id=chat_id,
                    response_id=response_id,
                    error="No relevant files found"
                )
                return
            
            # 使用最相关的文件
            top_result = search_results[0]
            file_path = top_result['file_path']
            file_name = top_result['file_name']
            file_schema_text = query_engine.format_schema_for_llm(top_result)
            
            # 发送文件信息
            yield format_sse_message(
                answer=f"📁 找到相关文件: {file_name}\n相似度: {top_result['similarity']:.3f}\n\n",
                finished=0,
                content_type="result",
                content_status="start",
                chat_id=chat_id,
                response_id=response_id
            )
            
            # ===== 阶段1: 生成分析计划（可选）=====
            analysis_plan = None
            if request.generate_plan:
                logger.info("Phase 1: Generating analysis plan")
                yield format_sse_message(
                    answer="",
                    finished=0,
                    content_type="result",
                    content_status="in_progress",
                    chat_id=chat_id,
                    response_id=response_id
                )
                
                analysis_plan = code_generator.generate_analysis_plan(
                    user_query,
                    file_schema_text
                )
                
                yield format_sse_message(
                    answer=f"📋 分析计划:\n{analysis_plan}\n\n",
                    finished=0,
                    content_type="result",
                    content_status="in_progress",
                    chat_id=chat_id,
                    response_id=response_id
                )
            
            # ===== 阶段2: 生成代码 (content_type='code') =====
            logger.info("Phase 2: Generating code")
            
            # 开始生成代码
            yield format_sse_message(
                answer="",
                finished=0,
                content_type="code",
                content_status="start",
                chat_id=chat_id,
                response_id=response_id
            )
            
            # 流式生成代码
            code_chunks = []
            code_stream = code_generator.generate_code(
                user_query,
                file_schema_text,
                analysis_plan,
                stream=True
            )
            
            for chunk in code_stream:
                code_chunks.append(chunk)
                yield format_sse_message(
                    answer=chunk,
                    finished=0,
                    content_type="code",
                    content_status="in_progress",
                    chat_id=chat_id,
                    response_id=response_id
                )
                # 添加小延迟以实现打字机效果
                await asyncio.sleep(0.01)
            
            # 代码生成结束
            yield format_sse_message(
                answer="",
                finished=0,
                content_type="code",
                content_status="end",
                chat_id=chat_id,
                response_id=response_id
            )
            
            # 完整代码
            full_code = ''.join(code_chunks)
            full_code = code_generator._clean_code(full_code)
            full_code = code_generator.replace_file_path(full_code, file_path)
            
            # ===== 阶段3: 执行代码 (content_type='data') =====
            logger.info("Phase 3: Executing code")
            
            # 开始执行
            yield format_sse_message(
                answer="",
                finished=0,
                content_type="data",
                content_status="start",
                chat_id=chat_id,
                response_id=response_id
            )
            
            # 执行代码（流式输出）
            executor = CodeExecutor(timeout=60)
            execution_success = False
            execution_output = []
            
            try:
                for msg in executor.execute(full_code, stream_output=True):
                    if msg['type'] == 'output':
                        execution_output.append(msg['content'])
                        yield format_sse_message(
                            answer=msg['content'],
                            finished=0,
                            content_type="data",
                            content_status="in_progress",
                            chat_id=chat_id,
                            response_id=response_id
                        )
                    
                    elif msg['type'] == 'error':
                        execution_output.append(f"\n❌ 错误: {msg['content']}")
                        yield format_sse_message(
                            answer=f"\n❌ 错误: {msg['content']}",
                            finished=0,
                            content_type="data",
                            content_status="in_progress",
                            chat_id=chat_id,
                            response_id=response_id
                        )
                    
                    elif msg['type'] == 'complete':
                        execution_success = msg['success']
                        logger.info(f"Execution completed (success={execution_success})")
            
            finally:
                executor.shutdown()
            
            # 执行结束
            yield format_sse_message(
                answer="",
                finished=0,
                content_type="data",
                content_status="end",
                chat_id=chat_id,
                response_id=response_id
            )
            
            # ===== 阶段4: 生成结论和数据溯源 (content_type='result') =====
            logger.info("Phase 4: Generating conclusion and data trace")
            
            yield format_sse_message(
                answer="",
                finished=0,
                content_type="result",
                content_status="in_progress",
                chat_id=chat_id,
                response_id=response_id
            )
            
            # 数据溯源
            if execution_success:
                data_trace = data_tracer.trace_data_usage(full_code, top_result)
                trace_text = data_tracer.format_trace_result(data_trace)
                
                yield format_sse_message(
                    answer=f"\n{trace_text}\n",
                    finished=0,
                    content_type="result",
                    content_status="in_progress",
                    chat_id=chat_id,
                    response_id=response_id
                )
            
            # 生成最终结论（使用LLM总结）
            if execution_success and execution_output:
                output_text = ''.join(execution_output)
                conclusion_prompt = f"""用户问题: {user_query}

执行结果:
{output_text}

请用简洁的中文总结分析结果，不超过200字。"""
                
                conclusion_stream = llm_client.chat(
                    conclusion_prompt,
                    system="你是数据分析助手，负责总结分析结果。",
                    temperature=0.3,
                    stream=True
                )
                
                yield format_sse_message(
                    answer="\n💡 分析结论:\n",
                    finished=0,
                    content_type="result",
                    content_status="in_progress",
                    chat_id=chat_id,
                    response_id=response_id
                )
                
                for chunk in conclusion_stream:
                    yield format_sse_message(
                        answer=chunk,
                        finished=0,
                        content_type="result",
                        content_status="in_progress",
                        chat_id=chat_id,
                        response_id=response_id
                    )
                    await asyncio.sleep(0.02)
            
            # ===== 完成 =====
            yield format_sse_message(
                answer="",
                finished=1,
                content_type="result",
                content_status="end",
                chat_id=chat_id,
                response_id=response_id
            )
            
            logger.info("Query processing completed successfully")
            
        except Exception as e:
            logger.error(f"Error in stream generation: {e}", exc_info=True)
            yield format_sse_message(
                answer="",
                finished=1,
                content_type="result",
                content_status="end",
                chat_id=request.chat_id,
                response_id=request.response_id,
                error=str(e)
            )
    
    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # 禁用nginx缓冲
        }
    )


@app.post("/api/search")
async def search_files(
    query: str = Query(..., description="搜索问题"),
    top_k: int = Query(default=3, ge=1, le=10, description="返回结果数量")
):
    """
    搜索相关的Excel文件（不执行分析）
    """
    try:
        results = query_engine.search(query, top_k=top_k, return_full_metadata=False)
        
        return {
            "success": True,
            "query": query,
            "count": len(results),
            "results": results
        }
    except Exception as e:
        logger.error(f"Error in search: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ==================== WebSocket支持（语音输入）====================

from fastapi import WebSocket, WebSocketDisconnect
import base64
import tempfile
from openai import OpenAI

# 创建OpenAI客户端用于Whisper
openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))


async def transcribe_audio(audio_data: bytes) -> str:
    """
    使用OpenAI Whisper API转录音频
    
    Args:
        audio_data: 音频数据（WebM或其他支持的格式）
        
    Returns:
        转录的文本
    """
    try:
        # 将音频数据保存到临时文件
        with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as temp_audio:
            temp_audio.write(audio_data)
            temp_audio_path = temp_audio.name
        
        try:
            # 调用Whisper API
            with open(temp_audio_path, 'rb') as audio_file:
                transcript = openai_client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language="zh"  # 指定中文，也支持自动检测
                )
            
            return transcript.text
            
        finally:
            # 清理临时文件
            try:
                os.unlink(temp_audio_path)
            except:
                pass
                
    except Exception as e:
        logger.error(f"Whisper API error: {e}", exc_info=True)
        raise


@app.websocket("/ws/voice")
async def websocket_voice(websocket: WebSocket):
    """
    WebSocket端点，用于实时语音输入
    接收音频流，转录为文字，然后返回转录结果
    """
    await websocket.accept()
    logger.info("WebSocket connection established")
    
    try:
        audio_buffer = bytearray()
        
        while True:
            # 接收音频数据
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message['type'] == 'audio':
                # 接收音频chunk
                audio_chunk = base64.b64decode(message['data'])
                audio_buffer.extend(audio_chunk)
                logger.debug(f"Received audio chunk, buffer size: {len(audio_buffer)}")
                
            elif message['type'] == 'end':
                # 音频结束，开始转录
                logger.info(f"Received audio end signal, buffer size: {len(audio_buffer)} bytes")
                
                if len(audio_buffer) == 0:
                    await websocket.send_json({
                        "type": "error",
                        "message": "未接收到音频数据"
                    })
                    continue
                
                try:
                    # 发送转录开始信号
                    await websocket.send_json({
                        "type": "transcribing",
                        "message": "正在转录语音..."
                    })
                    
                    # 调用Whisper API进行语音识别
                    transcribed_text = await transcribe_audio(bytes(audio_buffer))
                    
                    logger.info(f"Transcription result: {transcribed_text}")
                    
                    await websocket.send_json({
                        "type": "transcription",
                        "text": transcribed_text
                    })
                    
                    # 清空buffer
                    audio_buffer.clear()
                    
                except Exception as e:
                    logger.error(f"Transcription error: {e}", exc_info=True)
                    await websocket.send_json({
                        "type": "error",
                        "message": f"语音识别失败: {str(e)}"
                    })
                    audio_buffer.clear()
            
            elif message['type'] == 'cancel':
                # 取消录音
                logger.info("Audio recording cancelled")
                audio_buffer.clear()
                await websocket.send_json({
                    "type": "cancelled",
                    "message": "已取消录音"
                })
    
    except WebSocketDisconnect:
        logger.info("WebSocket connection closed")
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        try:
            await websocket.send_json({
                "type": "error",
                "message": f"连接错误: {str(e)}"
            })
        except:
            pass


if __name__ == "__main__":
    import uvicorn
    
    # 运行服务器
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # 开发模式，生产环境应设为False
        log_level="info"
    )