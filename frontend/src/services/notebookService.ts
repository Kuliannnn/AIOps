/** 训练脚本(Notebook)服务 */
import { apiClient } from '../utils/axios';

const API_BASE = '/notebooks';

export interface NotebookScript {
  filename: string;
  path: string;
  name: string;
  description: string;
  cells_count?: number;
  created_at?: number;
  size?: number;
}

export interface NotebookTemplate {
  filename: string;
  name: string;
  description: string;
  path: string;
}

export const notebookService = {
  // 上传训练脚本
  upload: async (file: File, name: string, description?: string) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('name', name);
    if (description) {
      formData.append('description', description);
    }

    const response = await apiClient.post(`${API_BASE}/upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  },

  // 获取脚本列表
  list: async (): Promise<{ items: NotebookScript[] }> => {
    const response = await apiClient.get(`${API_BASE}/list`);
    return response.data;
  },

  // 预览脚本
  preview: async (filename: string) => {
    const response = await apiClient.get(`${API_BASE}/preview/${filename}`);
    return response.data;
  },

  // 删除脚本
  delete: async (filename: string) => {
    const response = await apiClient.delete(`${API_BASE}/delete/${filename}`);
    return response.data;
  },

  // 获取模板列表
  listTemplates: async (): Promise<{ items: NotebookTemplate[] }> => {
    const response = await apiClient.get(`${API_BASE}/templates`);
    return response.data;
  }
};
