import axios from 'axios';
import { FileInfo, SearchResult } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const api = {
  // 健康检查
  healthCheck: async () => {
    const response = await apiClient.get('/health');
    return response.data;
  },

  // 获取文件列表
  getFiles: async (): Promise<FileInfo[]> => {
    const response = await apiClient.get('/api/files');
    return response.data.files;
  },

  // 搜索文件
  searchFiles: async (query: string, topK: number = 3): Promise<SearchResult[]> => {
    const response = await apiClient.post('/api/search', null, {
      params: { query, top_k: topK }
    });
    return response.data.results;
  },
};

export { API_BASE_URL };
export default apiClient;

