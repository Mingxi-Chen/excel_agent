import { useState, useCallback, useRef } from 'react';
import { QueryRequest, QueryResult, SSEMessage } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const useSSE = () => {
  const [result, setResult] = useState<QueryResult>({
    code: '',
    data: '',
    result: '',
    isComplete: false,
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [currentPhase, setCurrentPhase] = useState<string>('');

  const abortControllerRef = useRef<AbortController | null>(null);

  const query = useCallback(async (request: QueryRequest) => {
    // 重置状态
    setResult({
      code: '',
      data: '',
      result: '',
      isComplete: false,
    });
    setError(null);
    setIsLoading(true);
    setCurrentPhase('准备中...');

    // 取消之前的请求
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }

    const abortController = new AbortController();
    abortControllerRef.current = abortController;

    try {
      const response = await fetch(`${API_BASE_URL}/api/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request),
        signal: abortController.signal,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) {
        throw new Error('Response body is null');
      }

      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        
        if (done) {
          break;
        }

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.slice(6);
            
            try {
              const message: SSEMessage = JSON.parse(dataStr);
              
              if (!message.success) {
                setError(message.error || '处理失败');
                setIsLoading(false);
                return;
              }

              const { content_type, content_status, answer, finished } = message.data;

              // 更新当前阶段
              if (content_status === 'start') {
                const phaseNames = {
                  code: '生成代码',
                  data: '执行代码',
                  result: '生成结论',
                };
                setCurrentPhase(phaseNames[content_type] || content_type);
              }

              // 累积内容
              setResult((prev) => {
                const updated = { ...prev };
                
                if (content_type === 'code' && answer) {
                  updated.code += answer;
                } else if (content_type === 'data' && answer) {
                  updated.data += answer;
                } else if (content_type === 'result' && answer) {
                  updated.result += answer;
                }

                if (finished === 1) {
                  updated.isComplete = true;
                }

                return updated;
              });

              // 检查是否完成
              if (finished === 1) {
                setIsLoading(false);
                setCurrentPhase('完成');
              }
            } catch (e) {
              console.error('Failed to parse SSE message:', e);
            }
          }
        }
      }
    } catch (err: any) {
      if (err.name === 'AbortError') {
        console.log('Request aborted');
      } else {
        setError(err.message || '请求失败');
        console.error('Query error:', err);
      }
      setIsLoading(false);
    }
  }, []);

  const cancel = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      setIsLoading(false);
      setCurrentPhase('已取消');
    }
  }, []);

  return {
    result,
    isLoading,
    error,
    currentPhase,
    query,
    cancel,
  };
};

