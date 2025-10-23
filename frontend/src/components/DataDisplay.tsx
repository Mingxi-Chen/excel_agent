import React from 'react';
import { Database } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface DataDisplayProps {
  data: string;
  isStreaming: boolean;
}

const DataDisplay: React.FC<DataDisplayProps> = ({ data, isStreaming }) => {
  if (!data) return null;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -20 }}
        className="bg-white rounded-2xl shadow-lg border border-gray-200 overflow-hidden"
      >
        <div className="flex items-center justify-between px-6 py-4 bg-gray-50 border-b border-gray-200">
          <div className="flex items-center space-x-2">
            <Database className="w-5 h-5 text-primary-600" />
            <h3 className="text-lg font-semibold text-gray-900">执行结果</h3>
            {isStreaming && (
              <span className="flex items-center space-x-1 text-sm text-primary-600">
                <span className="animate-pulse">●</span>
                <span>执行中...</span>
              </span>
            )}
          </div>
        </div>
        
        <div className="p-6">
          <pre className="whitespace-pre-wrap font-mono text-sm text-gray-800 bg-gray-50 
                        p-4 rounded-lg border border-gray-200 overflow-x-auto">
            {data}
          </pre>
          
          {isStreaming && (
            <div className="mt-4 flex items-center justify-center">
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-primary-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                <div className="w-2 h-2 bg-primary-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                <div className="w-2 h-2 bg-primary-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
              </div>
            </div>
          )}
        </div>
      </motion.div>
    </AnimatePresence>
  );
};

export default DataDisplay;

