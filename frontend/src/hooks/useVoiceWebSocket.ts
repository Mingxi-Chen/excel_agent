import { useState, useCallback, useRef, useEffect } from 'react';

export interface VoiceWebSocketState {
  isConnected: boolean;
  isRecording: boolean;
  isTranscribing: boolean;
  transcribedText: string;
  error: string | null;
}

export interface VoiceWebSocketActions {
  connect: () => void;
  disconnect: () => void;
  sendAudioChunk: (audioData: Blob) => Promise<void>;
  endRecording: () => Promise<void>;
  cancelRecording: () => Promise<void>;
}

const WS_URL = 'ws://localhost:8000/ws/voice';

export function useVoiceWebSocket(): VoiceWebSocketState & VoiceWebSocketActions {
  const [isConnected, setIsConnected] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [transcribedText, setTranscribedText] = useState('');
  const [error, setError] = useState<string | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<number | null>(null);

  // 连接WebSocket
  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    try {
      const ws = new WebSocket(WS_URL);

      ws.onopen = () => {
        console.log('WebSocket connected');
        setIsConnected(true);
        setError(null);
      };

      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          console.log('Received message:', message);

          switch (message.type) {
            case 'transcribing':
              setIsTranscribing(true);
              setError(null);
              break;

            case 'transcription':
              setIsTranscribing(false);
              setTranscribedText(message.text);
              setError(null);
              break;

            case 'error':
              setIsTranscribing(false);
              setError(message.message);
              break;

            case 'cancelled':
              setIsTranscribing(false);
              setError(null);
              break;

            default:
              console.warn('Unknown message type:', message.type);
          }
        } catch (err) {
          console.error('Failed to parse WebSocket message:', err);
          setError('解析服务器响应失败');
        }
      };

      ws.onerror = (event) => {
        console.error('WebSocket error:', event);
        setError('WebSocket连接错误');
      };

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setIsConnected(false);
        setIsRecording(false);
        setIsTranscribing(false);

        // 尝试重连（如果不是主动断开）
        reconnectTimeoutRef.current = setTimeout(() => {
          if (wsRef.current?.readyState !== WebSocket.OPEN) {
            console.log('Attempting to reconnect...');
            connect();
          }
        }, 3000);
      };

      wsRef.current = ws;
    } catch (err) {
      console.error('Failed to connect WebSocket:', err);
      setError('无法连接到语音服务');
    }
  }, []);

  // 断开连接
  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    setIsConnected(false);
    setIsRecording(false);
    setIsTranscribing(false);
  }, []);

  // 发送音频数据块
  const sendAudioChunk = useCallback(async (audioBlob: Blob) => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      throw new Error('WebSocket未连接');
    }

    try {
      // 将Blob转换为Base64
      const arrayBuffer = await audioBlob.arrayBuffer();
      const base64 = btoa(
        new Uint8Array(arrayBuffer).reduce(
          (data, byte) => data + String.fromCharCode(byte),
          ''
        )
      );

      wsRef.current.send(
        JSON.stringify({
          type: 'audio',
          data: base64,
        })
      );
    } catch (err) {
      console.error('Failed to send audio chunk:', err);
      throw new Error('发送音频数据失败');
    }
  }, []);

  // 结束录音
  const endRecording = useCallback(async () => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      throw new Error('WebSocket未连接');
    }

    try {
      wsRef.current.send(
        JSON.stringify({
          type: 'end',
        })
      );
      setIsRecording(false);
    } catch (err) {
      console.error('Failed to end recording:', err);
      throw new Error('结束录音失败');
    }
  }, []);

  // 取消录音
  const cancelRecording = useCallback(async () => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      return;
    }

    try {
      wsRef.current.send(
        JSON.stringify({
          type: 'cancel',
        })
      );
      setIsRecording(false);
      setTranscribedText('');
    } catch (err) {
      console.error('Failed to cancel recording:', err);
    }
  }, []);

  // 清理
  useEffect(() => {
    return () => {
      disconnect();
    };
  }, [disconnect]);

  return {
    // State
    isConnected,
    isRecording,
    isTranscribing,
    transcribedText,
    error,

    // Actions
    connect,
    disconnect,
    sendAudioChunk,
    endRecording,
    cancelRecording,
  };
}

