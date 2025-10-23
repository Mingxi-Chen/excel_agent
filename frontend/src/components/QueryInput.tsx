import React, { useState } from 'react';
import { Send, Mic, Loader2 } from 'lucide-react';
import { motion } from 'framer-motion';
import VoiceInputModal from './VoiceInputModal';

interface QueryInputProps {
  onSubmit: (query: string) => void;
  isLoading: boolean;
  disabled?: boolean;
}

const QueryInput: React.FC<QueryInputProps> = ({ onSubmit, isLoading, disabled }) => {
  const [query, setQuery] = useState('');
  const [showVoiceModal, setShowVoiceModal] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim() && !isLoading) {
      onSubmit(query.trim());
    }
  };

  const handleVoiceTranscribed = (text: string) => {
    setQuery(text);
    setShowVoiceModal(false);
    // 自动提交
    if (text.trim()) {
      onSubmit(text.trim());
    }
  };

  const exampleQueries = [
    '宁夏回族自治区本级的预算支出是多少？',
    '银川市的预算支出总计是多少？',
    '各地区预算支出排名前5的是哪些？',
  ];

  return (
    <div className="w-full max-w-4xl mx-auto">
      <form onSubmit={handleSubmit} className="relative">
        <div className="relative flex items-center">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="请输入您的问题..."
            disabled={disabled || isLoading}
            className="w-full px-6 py-4 pr-32 text-lg border-2 border-gray-300 rounded-2xl 
                     focus:outline-none focus:border-primary-500 focus:ring-4 focus:ring-primary-100
                     disabled:bg-gray-100 disabled:cursor-not-allowed transition-all duration-200
                     shadow-sm hover:shadow-md"
          />
          
          <div className="absolute right-2 flex items-center space-x-2">
            <button
              type="button"
              onClick={() => setShowVoiceModal(true)}
              disabled={disabled || isLoading}
              className="p-3 text-gray-400 hover:text-primary-600 hover:bg-primary-50 
                       rounded-xl transition-all duration-200
                       disabled:opacity-50 disabled:cursor-not-allowed"
              title="语音输入"
            >
              <Mic className="w-5 h-5" />
            </button>
            
            <button
              type="submit"
              disabled={!query.trim() || isLoading || disabled}
              className="px-6 py-3 bg-gradient-to-r from-primary-500 to-primary-600 
                       text-white rounded-xl hover:from-primary-600 hover:to-primary-700
                       disabled:opacity-50 disabled:cursor-not-allowed
                       transition-all duration-200 shadow-md hover:shadow-lg
                       flex items-center space-x-2 font-medium"
            >
              {isLoading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  <span>处理中</span>
                </>
              ) : (
                <>
                  <Send className="w-5 h-5" />
                  <span>查询</span>
                </>
              )}
            </button>
          </div>
        </div>
      </form>

      {/* 示例问题 */}
      <div className="mt-4 flex flex-wrap gap-2">
        <span className="text-sm text-gray-500 mr-2">试试这些问题：</span>
        {exampleQueries.map((example, index) => (
          <motion.button
            key={index}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setQuery(example)}
            disabled={isLoading}
            className="text-sm px-3 py-1 bg-white border border-gray-300 rounded-lg
                     hover:border-primary-500 hover:text-primary-600 hover:bg-primary-50
                     transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {example}
          </motion.button>
        ))}
      </div>

      {/* 语音输入对话框 */}
      <VoiceInputModal
        isOpen={showVoiceModal}
        onClose={() => setShowVoiceModal(false)}
        onTranscribed={handleVoiceTranscribed}
      />
    </div>
  );
};

export default QueryInput;

