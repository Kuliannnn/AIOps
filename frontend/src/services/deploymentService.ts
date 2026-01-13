/** 模型部署API服务 */
import { apiClient } from '../utils/axios';
import type { DeploymentTask, DeploymentTaskForm } from '../types/deployment';

export const deploymentService = {
  list: async (params: Record<string, unknown> = {}) => {
    const response = await apiClient.get('/deployment', { params });
    // API返回格式: {items: [], total: 0, page: 1, page_size: 20}
    return response.data;
  },

  get: async (id: number) => {
    const response = await apiClient.get(`/deployment/${id}`);
    return response.data;
  },

  create: async (data: DeploymentTaskForm) => {
    const response = await apiClient.post('/deployment', data);
    return response.data;
  },

  update: async (id: number, data: Partial<DeploymentTask>) => {
    const response = await apiClient.put(`/deployment/${id}`, data);
    return response.data;
  },

  delete: async (id: number) => {
    await apiClient.delete(`/deployment/${id}`);
  },

  deploy: async (id: number) => {
    const response = await apiClient.post(`/deployment/${id}/deploy`);
    return response.data;
  },

  stop: async (id: number) => {
    const response = await apiClient.post(`/deployment/${id}/stop`);
    return response.data;
  }
};

export default deploymentService;
