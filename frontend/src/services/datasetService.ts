/**
 * 数据集API服务
 */
import { apiClient } from '../utils/axios';

export const datasetService = {
  /**
   * 获取数据集列表
   */
  list: async (params: Record<string, unknown> = {}) => {
    const response = await apiClient.get('/datasets', { params });
    // API返回格式: {items: [], total: 0, page: 1, page_size: 20}
    return response.data;
  },

  /**
   * 获取数据集详情
   */
  get: async (id: number) => {
    const response = await apiClient.get(`/datasets/${id}`);
    return response.data;
  },

  /**
   * 创建数据集
   */
  create: async (data: Record<string, unknown>) => {
    const response = await apiClient.post('/datasets', data);
    return response.data;
  },

  /**
   * 更新数据集
   */
  update: async (id: number, data: Record<string, unknown>) => {
    const response = await apiClient.put(`/datasets/${id}`, data);
    return response.data;
  },

  /**
   * 删除数据集
   */
  delete: async (id: number) => {
    await apiClient.delete(`/datasets/${id}`);
  },

  /**
   * 上传数据集文件
   */
  uploadFile: async (id: number, file: File) => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await apiClient.post(`/datasets/${id}/upload`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
    return response.data;
  },

  /**
   * 下载数据集文件
   * @param id 数据集ID
   * @param version 可选，指定版本号
   */
  downloadFile: async (id: number, version?: number): Promise<Blob> => {
    const params = version ? { version } : {};
    const response = await apiClient.get(`/datasets/${id}/download`, {
      params,
      responseType: 'blob'
    });
    return response.data;
  },

  /**
   * 预览数据集文件内容
   * @param id 数据集ID
   * @param rows 预览行数，默认100行
   */
  previewFile: async (id: number, rows: number = 100) => {
    const response = await apiClient.get(`/datasets/${id}/preview`, {
      params: { rows }
    });
    return response.data;
  },

  /**
   * 获取数据集的所有版本
   */
  getVersions: async (id: number) => {
    const response = await apiClient.get(`/datasets/${id}/versions`);
    return response.data;
  }
};

export default datasetService;
