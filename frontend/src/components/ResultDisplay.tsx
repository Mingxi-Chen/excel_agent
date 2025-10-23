import React from 'react';
import ReactMarkdown from 'react-markdown';
import { Lightbulb, TrendingUp } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface ResultDisplayProps {
  result: string;
  isStreaming: boolean;
}

const ResultDisplay: React.FC<ResultDisplayProps> = ({ result, isStreaming }) => {
  if (!result) return null;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -20 }}
        className="bg-gradient-to-br from-primary-50 to-white rounded-2xl shadow-lg 
                   border border-primary-200 overflow-hidden"
      >
        <div className="flex items-center justify-between px-6 py-4 bg-white border-b border-primary-200">
          <div className="flex items-center space-x-2">
            <Lightbulb className="w-5 h-5 text-primary-600" />
            <h3 className="text-lg font-semibold text-gray-900">分析结果</h3>
            {isStreaming && (
              <span className="flex items-center space-x-1 text-sm text-primary-600">
                <span className="animate-pulse">●</span>
                <span>分析中...</span>
              </span>
            )}
          </div>
          
          <TrendingUp className="w-5 h-5 text-primary-600" />
        </div>
        
        <div className="p-6">
          <div className="prose prose-primary max-w-none">
            <ReactMarkdown
              components={{
                p: ({ children }) => (
                  <p className="text-gray-700 leading-relaxed mb-4">{children}</p>
                ),
                h1: ({ children }) => (
                  <h1 className="text-2xl font-bold text-gray-900 mb-4">{children}</h1>
                ),
                h2: ({ children }) => (
                  <h2 className="text-xl font-semibold text-gray-800 mb-3">{children}</h2>
                ),
                ul: ({ children }) => (
                  <ul className="list-disc list-inside space-y-2 mb-4">{children}</ul>
                ),
                li: ({ children }) => (
                  <li className="text-gray-700">{children}</li>
                ),
                code: ({ children }) => (
                  <code className="px-2 py-1 bg-gray-100 text-primary-600 rounded font-mono text-sm">
                    {children}
                  </code>
                ),
              }}
            >
              {result}
            </ReactMarkdown>
          </div>
          
          {isStreaming && (
            <div className="mt-4 flex items-center space-x-2 text-sm text-primary-600">
              <div className="w-1.5 h-1.5 bg-primary-500 rounded-full animate-pulse" />
              <span>AI正在生成分析结论...</span>
            </div>
          )}
        </div>
      </motion.div>
    </AnimatePresence>
  );
};

export default ResultDisplay;

