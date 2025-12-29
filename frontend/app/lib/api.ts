// lib/api.ts
import axios from "axios";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export interface UploadResponse {
  message: string;
  filename: string;
  chunks_count: number;
  file_size: number;
}

export interface QueryRequest {
  query: string;
  top_k?: number;
}

export interface Source {
  filename: string;
  chunk_index: number;
  score: number;
}

export interface QueryResponse {
  answer: string;
  sources: Source[];
}

export const uploadDocument = async (file: File): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append("file", file);

  const response = await apiClient.post<UploadResponse>(
    "/api/upload",
    formData,
    {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    }
  );

  return response.data;
};

export const queryDocuments = async (
  request: QueryRequest
): Promise<QueryResponse> => {
  const response = await apiClient.post<QueryResponse>("/api/query", request);
  return response.data;
};

export default apiClient;
