import React, { useState } from 'react';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { Copy, Check, Code2 } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface CodeDisplayProps {
  code: string;
  isStreaming: boolean;
}

const CodeDisplay: React.FC<CodeDisplayProps> = ({ code, isStreaming }) => {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (!code) return null;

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
            <Code2 className="w-5 h-5 text-primary-600" />
            <h3 className="text-lg font-semibold text-gray-900">生成的代码</h3>
            {isStreaming && (
              <span className="flex items-center space-x-1 text-sm text-primary-600">
                <span className="animate-pulse">●</span>
                <span>生成中...</span>
              </span>
            )}
          </div>
          
          <button
            onClick={handleCopy}
            className="flex items-center space-x-2 px-3 py-2 text-sm font-medium
                     text-gray-700 bg-white border border-gray-300 rounded-lg
                     hover:bg-gray-50 hover:border-gray-400 transition-all duration-200"
          >
            {copied ? (
              <>
                <Check className="w-4 h-4 text-green-600" />
                <span className="text-green-600">已复制</span>
              </>
            ) : (
              <>
                <Copy className="w-4 h-4" />
                <span>复制代码</span>
              </>
            )}
          </button>
        </div>
        
        <div className="relative">
          <SyntaxHighlighter
            language="python"
            style={vscDarkPlus}
            customStyle={{
              margin: 0,
              borderRadius: 0,
              fontSize: '14px',
              lineHeight: '1.6',
            }}
            showLineNumbers
          >
            {code}
          </SyntaxHighlighter>
          
          {isStreaming && (
            <div className="absolute bottom-4 right-4">
              <div className="w-2 h-2 bg-primary-500 rounded-full animate-pulse" />
            </div>
          )}
        </div>
      </motion.div>
    </AnimatePresence>
  );
};

export default CodeDisplay;

