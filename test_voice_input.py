#!/usr/bin/env python3
"""
测试语音输入功能
测试 WebSocket 语音识别端点
"""
import os
import sys
import json
import base64
import asyncio
import websockets
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 测试音频文件（如果存在）
TEST_AUDIO_PATH = project_root / "test_audio.webm"


async def test_voice_websocket():
    """测试语音 WebSocket 端点"""
    uri = "ws://localhost:8000/ws/voice"
    
    print("🔌 正在连接到 WebSocket...")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket 连接成功")
            
            # 测试场景1: 发送测试音频文件（如果存在）
            if TEST_AUDIO_PATH.exists():
                print(f"\n📤 发送测试音频文件: {TEST_AUDIO_PATH}")
                
                with open(TEST_AUDIO_PATH, 'rb') as f:
                    audio_data = f.read()
                    audio_base64 = base64.b64encode(audio_data).decode('utf-8')
                
                # 发送音频数据
                await websocket.send(json.dumps({
                    'type': 'audio',
                    'data': audio_base64
                }))
                print(f"✅ 音频数据已发送 ({len(audio_data)} bytes)")
                
                # 发送结束信号
                await websocket.send(json.dumps({
                    'type': 'end'
                }))
                print("✅ 结束信号已发送")
                
                # 接收转录结果
                print("\n⏳ 等待转录结果...")
                while True:
                    try:
                        response = await asyncio.wait_for(
                            websocket.recv(), 
                            timeout=30.0
                        )
                        message = json.loads(response)
                        
                        print(f"\n📨 收到消息: {message['type']}")
                        
                        if message['type'] == 'transcribing':
                            print("   状态: 正在转录...")
                        
                        elif message['type'] == 'transcription':
                            print(f"   ✅ 转录结果: {message['text']}")
                            break
                        
                        elif message['type'] == 'error':
                            print(f"   ❌ 错误: {message['message']}")
                            break
                            
                    except asyncio.TimeoutError:
                        print("❌ 等待超时")
                        break
            
            else:
                print(f"\n⚠️ 测试音频文件不存在: {TEST_AUDIO_PATH}")
                print("   跳过音频测试")
            
            # 测试场景2: 测试取消功能
            print("\n\n📤 测试取消功能...")
            
            # 发送一些虚拟音频数据
            dummy_audio = base64.b64encode(b"dummy audio data").decode('utf-8')
            await websocket.send(json.dumps({
                'type': 'audio',
                'data': dummy_audio
            }))
            
            # 立即取消
            await websocket.send(json.dumps({
                'type': 'cancel'
            }))
            print("✅ 取消信号已发送")
            
            # 接收响应
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                message = json.loads(response)
                print(f"📨 收到消息: {message['type']}")
                if message['type'] == 'cancelled':
                    print("   ✅ 取消成功")
            except asyncio.TimeoutError:
                print("   ⚠️ 未收到取消确认")
            
            print("\n✅ 所有测试完成")
            
    except websockets.exceptions.WebSocketException as e:
        print(f"❌ WebSocket 错误: {e}")
        return False
    
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


async def test_voice_api_availability():
    """测试语音 API 是否可用"""
    print("🔍 检查后端服务...")
    
    try:
        import httpx
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/health")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 后端服务运行中")
                print(f"   状态: {data.get('status')}")
                print(f"   组件: {data.get('components')}")
                return True
            else:
                print(f"❌ 后端服务响应异常: {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ 无法连接到后端服务: {e}")
        print("   请确保后端服务正在运行: python backend/app.py")
        return False


async def main():
    """主测试函数"""
    print("=" * 60)
    print("语音输入功能测试")
    print("=" * 60)
    print()
    
    # 检查环境变量
    if not os.getenv('OPENAI_API_KEY'):
        print("⚠️ 警告: OPENAI_API_KEY 环境变量未设置")
        print("   语音识别功能需要 OpenAI API 密钥")
        print()
    
    # 测试后端服务
    if not await test_voice_api_availability():
        print("\n❌ 后端服务不可用，测试终止")
        return
    
    print("\n" + "=" * 60)
    print("开始测试 WebSocket 语音端点")
    print("=" * 60)
    print()
    
    # 测试 WebSocket
    success = await test_voice_websocket()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ 测试通过")
    else:
        print("❌ 测试失败")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())

