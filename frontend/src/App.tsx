import React, { useState, useEffect } from 'react';
import { AnimatePresence } from 'framer-motion';
import Header from './components/Header';
import QueryInput from './components/QueryInput';
import CodeDisplay from './components/CodeDisplay';
import DataDisplay from './components/DataDisplay';
import ResultDisplay from './components/ResultDisplay';
import LoadingSpinner from './components/LoadingSpinner';
import ErrorMessage from './components/ErrorMessage';
import { useSSE } from './hooks/useSSE';
import { api } from './api/client';
import { FileSpreadsheet } from 'lucide-react';
import './App.css';

function App() {
  const { result, isLoading, error, currentPhase, query, cancel } = useSSE();
  const [healthStatus, setHealthStatus] = useState<string>('checking');

  // 检查后端健康状态
  useEffect(() => {
    const checkHealth = async () => {
      try {
        const health = await api.healthCheck();
        setHealthStatus(health.status);
      } catch (err) {
        setHealthStatus('unhealthy');
        console.error('Health check failed:', err);
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 30000); // 每30秒检查一次
    return () => clearInterval(interval);
  }, []);

  const handleQuery = async (queryText: string) => {
    await query({
      query: queryText,
      top_k: 1,
      generate_plan: true,
    });
  };

  const isCodeStreaming = isLoading && currentPhase === '生成代码';
  const isDataStreaming = isLoading && currentPhase === '执行代码';
  const isResultStreaming = isLoading && currentPhase === '生成结论';

  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-br from-primary-50 via-white to-primary-50">
      <Header />

      <main className="flex-1 container mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* 健康状态指示器 */}
        {healthStatus === 'unhealthy' && (
          <div className="max-w-4xl mx-auto mb-6">
            <ErrorMessage 
              error="无法连接到后端服务器，请确保后端正在运行 (http://localhost:8000)"
            />
          </div>
        )}

        {/* 查询输入框 */}
        <div className="mb-8">
          <QueryInput
            onSubmit={handleQuery}
            isLoading={isLoading}
            disabled={healthStatus === 'unhealthy'}
          />
        </div>

        {/* 加载状态 */}
        {isLoading && currentPhase && (
          <div className="max-w-4xl mx-auto mb-6">
            <div className="bg-white rounded-2xl shadow-lg border border-primary-200 p-6">
              <LoadingSpinner
                phase={`正在${currentPhase}...`}
                message="请稍候，这可能需要几秒钟"
              />
              <div className="mt-4 text-center">
                <button
                  onClick={cancel}
                  className="text-sm text-red-600 hover:text-red-700 font-medium"
                >
                  取消
                </button>
              </div>
            </div>
          </div>
        )}

        {/* 错误信息 */}
        <AnimatePresence>
          {error && (
            <div className="max-w-4xl mx-auto mb-6">
              <ErrorMessage error={error} />
            </div>
          )}
        </AnimatePresence>

        {/* 结果展示区域 */}
        <div className="max-w-4xl mx-auto space-y-6">
          {/* 分析结果 */}
          {result.result && (
            <ResultDisplay
              result={result.result}
              isStreaming={isResultStreaming}
            />
          )}

          {/* 代码 */}
          {result.code && (
            <CodeDisplay
              code={result.code}
              isStreaming={isCodeStreaming}
            />
          )}

          {/* 数据 */}
          {result.data && (
            <DataDisplay
              data={result.data}
              isStreaming={isDataStreaming}
            />
          )}
        </div>

        {/* 空状态 */}
        {!isLoading && !result.code && !result.data && !result.result && !error && (
          <div className="max-w-2xl mx-auto mt-16 text-center">
            <div className="inline-flex items-center justify-center w-20 h-20 bg-primary-100 
                          rounded-full mb-6">
              <FileSpreadsheet className="w-10 h-10 text-primary-600" />
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-3">
              开始使用Excel智能体
            </h2>
            <p className="text-gray-600 mb-8">
              在上方输入框中输入您的问题，AI将自动分析相关的Excel文件并生成代码执行分析
            </p>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-left">
              <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-200">
                <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center mb-3">
                  <span className="text-primary-600 font-bold text-lg">1</span>
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">提出问题</h3>
                <p className="text-sm text-gray-600">
                  用自然语言描述你想分析的问题
                </p>
              </div>

              <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-200">
                <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center mb-3">
                  <span className="text-primary-600 font-bold text-lg">2</span>
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">AI分析</h3>
                <p className="text-sm text-gray-600">
                  自动检索文件、生成代码并执行
                </p>
              </div>

              <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-200">
                <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center mb-3">
                  <span className="text-primary-600 font-bold text-lg">3</span>
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">获取结果</h3>
                <p className="text-sm text-gray-600">
                  查看分析结果、代码和数据溯源
                </p>
              </div>
            </div>
          </div>
        )}
      </main>

      {/* 页脚 */}
      <footer className="bg-white border-t border-gray-200 py-6 mt-12">
        <div className="container mx-auto px-4 text-center text-sm text-gray-600">
          <p>Excel智能体 © 2024 - 基于 FastAPI + React + OpenAI</p>
        </div>
      </footer>
    </div>
  );
}

export default App;

