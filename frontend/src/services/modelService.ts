/**
 * 模型管理 - API服务
 */
import { apiClient } from '../utils/axios';
import type {
  Model,
  ModelCreate,
  ModelUpdate,
  ModelQueryParams,
  ModelListResponse
} from '../types/model';

/**
 * 模型服务类
 */
export class ModelService {
  /**
   * 获取模型列表
   */
  static async getList(params: ModelQueryParams = {}): Promise<ModelListResponse> {
    const response = await apiClient.get<ModelListResponse>('/models', {
      params
    });
    return response.data;
  }

  /**
   * 获取模型详情
   */
  static async getById(id: number): Promise<Model> {
    const response = await apiClient.get<Model>(`/models/${id}`);
    return response.data;
  }

  /**
   * 创建模型
   */
  static async create(data: ModelCreate): Promise<Model> {
    const response = await apiClient.post<Model>('/models', data);
    return response.data;
  }

  /**
   * 更新模型
   */
  static async update(id: number, data: ModelUpdate): Promise<Model> {
    const response = await apiClient.put<Model>(`/models/${id}`, data);
    return response.data;
  }

  /**
   * 删除模型
   */
  static async delete(id: number): Promise<void> {
    await apiClient.delete(`/models/${id}`);
  }

  /**
   * 获取模型版本列表
   */
  static async getVersions(id: number): Promise<Model[]> {
    const response = await apiClient.get<Model[]>(`/models/${id}/versions`);
    return response.data;
  }

  /**
   * 上传模型文件
   */
  static async uploadFile(id: number, file: File): Promise<void> {
    const formData = new FormData();
    formData.append('file', file);

    await apiClient.post(`/models/${id}/upload`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
  }

  /**
   * 下载模型文件
   */
  static async downloadFile(id: number): Promise<Blob> {
    const response = await apiClient.get(`/models/${id}/download`, {
      responseType: 'blob'
    });
    return response.data;
  }
}

export default ModelService;
