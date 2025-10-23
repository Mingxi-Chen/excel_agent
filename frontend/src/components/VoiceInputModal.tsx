import React, { useEffect, useState } from 'react';
import { X, Mic, MicOff, CheckCircle, AlertCircle } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { useVoiceRecorder } from '../hooks/useVoiceRecorder';
import { useVoiceWebSocket } from '../hooks/useVoiceWebSocket';

interface VoiceInputModalProps {
  isOpen: boolean;
  onClose: () => void;
  onTranscribed: (text: string) => void;
}

const VoiceInputModal: React.FC<VoiceInputModalProps> = ({
  isOpen,
  onClose,
  onTranscribed,
}) => {
  const recorder = useVoiceRecorder();
  const websocket = useVoiceWebSocket();
  const [status, setStatus] = useState<'idle' | 'recording' | 'processing' | 'success' | 'error'>('idle');

  // 连接WebSocket
  useEffect(() => {
    if (isOpen && !websocket.isConnected) {
      websocket.connect();
    }
  }, [isOpen, websocket.isConnected, websocket.connect]);

  // 监听转录结果
  useEffect(() => {
    if (websocket.transcribedText) {
      setStatus('success');
      onTranscribed(websocket.transcribedText);
      
      // 2秒后自动关闭
      const timer = setTimeout(() => {
        if (recorder.isRecording) {
          recorder.cancelRecording();
        }
        setStatus('idle');
        onClose();
      }, 2000);
      
      return () => clearTimeout(timer);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [websocket.transcribedText]);

  // 监听错误
  useEffect(() => {
    if (recorder.error || websocket.error) {
      setStatus('error');
    }
  }, [recorder.error, websocket.error]);

  const handleStartRecording = async () => {
    try {
      setStatus('recording');
      await recorder.startRecording();
    } catch (err) {
      setStatus('error');
    }
  };

  const handleStopRecording = async () => {
    try {
      setStatus('processing');
      const audioBlob = await recorder.stopRecording();
      
      if (audioBlob && audioBlob.size > 0) {
        // 发送音频到服务器
        await websocket.sendAudioChunk(audioBlob);
        await websocket.endRecording();
      } else {
        setStatus('error');
        console.error('No audio data to send');
      }
    } catch (err) {
      setStatus('error');
      console.error('Failed to process recording:', err);
    }
  };

  const handleClose = () => {
    if (recorder.isRecording) {
      recorder.cancelRecording();
    }
    setStatus('idle');
    onClose();
  };

  const formatTime = (seconds: number): string => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const getStatusText = () => {
    switch (status) {
      case 'recording':
        return '正在录音...';
      case 'processing':
        return '正在识别...';
      case 'success':
        return '识别成功！';
      case 'error':
        return '发生错误';
      default:
        return '点击开始录音';
    }
  };

  const getStatusIcon = () => {
    switch (status) {
      case 'recording':
        return <Mic className="w-16 h-16 text-red-500 animate-pulse" />;
      case 'processing':
        return (
          <div className="relative">
            <Mic className="w-16 h-16 text-primary-500" />
            <div className="absolute inset-0 animate-spin">
              <div className="h-full w-full border-4 border-primary-200 border-t-primary-500 rounded-full" />
            </div>
          </div>
        );
      case 'success':
        return <CheckCircle className="w-16 h-16 text-green-500" />;
      case 'error':
        return <AlertCircle className="w-16 h-16 text-red-500" />;
      default:
        return <Mic className="w-16 h-16 text-gray-400" />;
    }
  };

  if (!isOpen) return null;

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50">
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.9 }}
          className="bg-white rounded-2xl shadow-2xl p-8 max-w-md w-full mx-4"
        >
          {/* 关闭按钮 */}
          <button
            onClick={handleClose}
            className="absolute top-4 right-4 text-gray-400 hover:text-gray-600"
          >
            <X className="w-6 h-6" />
          </button>

          {/* 标题 */}
          <h2 className="text-2xl font-bold text-gray-900 mb-6 text-center">
            语音输入
          </h2>

          {/* 录音状态显示 */}
          <div className="flex flex-col items-center mb-8">
            <div className="mb-4">{getStatusIcon()}</div>
            
            <p className="text-lg font-medium text-gray-900 mb-2">
              {getStatusText()}
            </p>

            {recorder.isRecording && (
              <div className="text-3xl font-mono text-primary-600">
                {formatTime(recorder.recordingTime)}
              </div>
            )}

            {status === 'success' && websocket.transcribedText && (
              <div className="mt-4 p-4 bg-green-50 rounded-lg border border-green-200 max-w-full">
                <p className="text-sm text-gray-600 mb-1">识别结果：</p>
                <p className="text-gray-900">{websocket.transcribedText}</p>
              </div>
            )}

            {status === 'error' && (
              <div className="mt-4 p-4 bg-red-50 rounded-lg border border-red-200 max-w-full">
                <p className="text-sm text-red-600">
                  {recorder.error || websocket.error || '未知错误'}
                </p>
              </div>
            )}

            {!websocket.isConnected && (
              <div className="mt-4 p-3 bg-yellow-50 rounded-lg border border-yellow-200">
                <p className="text-sm text-yellow-700">正在连接到服务器...</p>
              </div>
            )}
          </div>

          {/* 操作按钮 */}
          <div className="flex justify-center space-x-4">
            {status === 'idle' && (
              <button
                onClick={handleStartRecording}
                disabled={!websocket.isConnected}
                className="px-8 py-3 bg-gradient-to-r from-primary-500 to-primary-600 
                         text-white rounded-xl hover:from-primary-600 hover:to-primary-700
                         disabled:opacity-50 disabled:cursor-not-allowed
                         transition-all duration-200 shadow-md hover:shadow-lg
                         flex items-center space-x-2 font-medium"
              >
                <Mic className="w-5 h-5" />
                <span>开始录音</span>
              </button>
            )}

            {status === 'recording' && (
              <button
                onClick={handleStopRecording}
                className="px-8 py-3 bg-red-500 text-white rounded-xl hover:bg-red-600
                         transition-all duration-200 shadow-md hover:shadow-lg
                         flex items-center space-x-2 font-medium"
              >
                <MicOff className="w-5 h-5" />
                <span>停止录音</span>
              </button>
            )}

            {(status === 'error' || status === 'success') && (
              <button
                onClick={handleClose}
                className="px-8 py-3 bg-gray-200 text-gray-700 rounded-xl hover:bg-gray-300
                         transition-all duration-200 shadow-md hover:shadow-lg
                         font-medium"
              >
                关闭
              </button>
            )}
          </div>

          {/* 提示信息 */}
          {status === 'idle' && (
            <p className="text-sm text-gray-500 text-center mt-6">
              点击开始录音按钮，说出您的问题
            </p>
          )}
        </motion.div>
      </div>
    </AnimatePresence>
  );
};

export default VoiceInputModal;

