export interface SSEMessage {
  success: boolean;
  data: {
    answer: string;
    finished: number;
    content_type: 'code' | 'data' | 'result';
    content_status: 'start' | 'in_progress' | 'end';
    chat_id?: string;
    response_id?: string;
  };
  error?: string;
}

export interface QueryRequest {
  query: string;
  top_k?: number;
  generate_plan?: boolean;
  chat_id?: string;
  response_id?: string;
}

export interface FileInfo {
  file_name: string;
  file_path: string;
  summary: string;
  sheet_count: number;
}

export interface SearchResult {
  rank: number;
  similarity: number;
  distance: number;
  file_name: string;
  file_path: string;
  summary: string;
  sheet_count: number;
}

export interface QueryResult {
  code: string;
  data: string;
  result: string;
  isComplete: boolean;
  error?: string;
}

