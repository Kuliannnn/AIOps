/** 评估任务API服务 */
import { apiClient } from '../utils/axios';
import type { EvaluationTask, EvaluationTaskForm } from '../types/evaluation';

export const evaluationService = {
  list: async (params: Record<string, unknown> = {}) => {
    const response = await apiClient.get('/evaluation', { params });
    // API返回格式: {items: [], total: 0, page: 1, page_size: 20}
    return response.data;
  },

  get: async (id: number) => {
    const response = await apiClient.get(`/evaluation/${id}`);
    return response.data;
  },

  create: async (data: EvaluationTaskForm) => {
    const response = await apiClient.post('/evaluation', data);
    return response.data;
  },

  update: async (id: number, data: Partial<EvaluationTask>) => {
    const response = await apiClient.put(`/evaluation/${id}`, data);
    return response.data;
  },

  delete: async (id: number) => {
    await apiClient.delete(`/evaluation/${id}`);
  },

  start: async (id: number) => {
    const response = await apiClient.post(`/evaluation/${id}/start`);
    return response.data;
  },

  stop: async (id: number) => {
    const response = await apiClient.post(`/evaluation/${id}/stop`);
    return response.data;
  }
};

export default evaluationService;
