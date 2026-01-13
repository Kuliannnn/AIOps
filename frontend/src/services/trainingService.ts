/** 训练任务API服务 */
import { apiClient } from '../utils/axios';
import type { TrainingTask, TrainingTaskForm } from '../types/training';

export const trainingService = {
  /**
   * 获取训练任务列表
   */
  list: async (params: Record<string, unknown> = {}) => {
    const response = await apiClient.get('/training', { params });
    // API直接返回数组，需要包装成items格式
    return {
      items: response.data,
      total: response.data.length,
      page: 1,
      page_size: 20
    };
  },

  /**
   * 获取训练任务详情
   */
  get: async (id: number) => {
    const response = await apiClient.get(`/training/${id}`);
    return response.data;
  },

  /**
   * 创建训练任务
   */
  create: async (data: TrainingTaskForm) => {
    const response = await apiClient.post('/training', data);
    return response.data;
  },

  /**
   * 更新训练任务
   */
  update: async (id: number, data: Partial<TrainingTask>) => {
    const response = await apiClient.put(`/training/${id}`, data);
    return response.data;
  },

  /**
   * 删除训练任务
   */
  delete: async (id: number) => {
    await apiClient.delete(`/training/${id}`);
  },

  /**
   * 启动训练
   */
  start: async (id: number) => {
    const response = await apiClient.post(`/training/${id}/start`);
    return response.data;
  },

  /**
   * 停止训练
   */
  stop: async (id: number) => {
    const response = await apiClient.post(`/training/${id}/stop`);
    return response.data;
  }
};

export default trainingService;
