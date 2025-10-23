import React from 'react';
import { Loader2 } from 'lucide-react';

interface LoadingSpinnerProps {
  message?: string;
  phase?: string;
}

const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({ message, phase }) => {
  return (
    <div className="flex flex-col items-center justify-center p-8 space-y-4">
      <div className="relative">
        <Loader2 className="w-12 h-12 text-primary-600 animate-spin" />
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="w-6 h-6 bg-primary-100 rounded-full animate-pulse" />
        </div>
      </div>
      
      {phase && (
        <div className="text-center">
          <p className="text-lg font-semibold text-gray-900">{phase}</p>
          {message && <p className="text-sm text-gray-600 mt-1">{message}</p>}
        </div>
      )}
      
      <div className="flex space-x-1">
        <div className="w-2 h-2 bg-primary-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
        <div className="w-2 h-2 bg-primary-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
        <div className="w-2 h-2 bg-primary-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
      </div>
    </div>
  );
};

export default LoadingSpinner;

