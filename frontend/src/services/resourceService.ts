/**
 * 资源服务
 */
import { apiClient } from '../utils/axios';

/**
 * 系统信息
 */
export interface SystemInfo {
  hostname: string;
  platform: string;
  cpu_count: number;
  cpu_percent: number;
  memory_total: number;
  memory_used: number;
  memory_percent: number;
  disk_total: number;
  disk_used: number;
  disk_percent: number;
  load_average_1min: number;
  load_average_5min: number;
  load_average_15min: number;
  boot_time: string;
  timestamp: string;
}

/**
 * 资源节点
 */
export interface ResourceNode {
  id: number;
  name: string;
  node_type: string;
  hostname?: string;
  ip_address?: string;
  cpu_total: number;
  cpu_used: number;
  memory_total: number;
  memory_used: number;
  disk_total: number;
  disk_used: number;
  gpu_count: number;
  gpu_used: number;
  status: string;
  load_average?: number;
  cpu_usage_percent?: number;
  memory_usage_percent?: number;
  disk_usage_percent?: number;
  description?: string;
  last_heartbeat_at?: string;
  created_at?: string;
  updated_at?: string;
}

/**
 * 资源配额
 */
export interface ResourceQuota {
  id: number;
  user_id: number;
  project_id?: number;
  max_cpu_hours: number;
  used_cpu_hours: number;
  cpu_usage_percent: number;
  max_memory_gb: number;
  used_memory_gb: number;
  memory_usage_percent: number;
  max_gpu_hours: number;
  used_gpu_hours: number;
  gpu_usage_percent: number;
  max_concurrent_tasks: number;
  running_tasks_count: number;
  max_storage_gb: number;
  used_storage_gb: number;
  storage_usage_percent: number;
  is_active: number;
  quota_exceeded: number;
  created_at?: string;
  updated_at?: string;
}

/**
 * 配额检查结果
 */
export interface QuotaCheck {
  exceeded: boolean;
  warnings: string[];
  quota?: ResourceQuota;
}

/**
 * 资源服务类
 */
export class ResourceService {
  /**
   * 获取系统信息
   */
  static async getSystemInfo(): Promise<SystemInfo> {
    const response = await apiClient.get<SystemInfo>('/resources/system');
    return response.data;
  }

  /**
   * 获取节点列表
   */
  static async getNodes(): Promise<ResourceNode[]> {
    const response = await apiClient.get<ResourceNode[]>('/resources/nodes');
    return response.data;
  }

  /**
   * 获取节点详情
   */
  static async getNode(nodeId: number): Promise<ResourceNode> {
    const response = await apiClient.get<ResourceNode>(`/resources/nodes/${nodeId}`);
    return response.data;
  }

  /**
   * 刷新节点状态
   */
  static async refreshNode(nodeId: number): Promise<{ message: string; node_id: number }> {
    const response = await apiClient.post<{ message: string; node_id: number }>(`/resources/nodes/${nodeId}/refresh`);
    return response.data;
  }

  /**
   * 获取节点摘要
   */
  static async getNodeSummary(nodeId: number): Promise<{
    node: ResourceNode;
    statistics: {
      avg_cpu_usage_24h: number;
      avg_memory_usage_24h: number;
      avg_load_average_24h: number;
      history_points: number;
    };
  }> {
    const response = await apiClient.get(`/resources/nodes/${nodeId}/summary`);
    return response.data;
  }

  /**
   * 获取节点历史数据
   */
  static async getNodeHistory(nodeId: number, hours: number = 24): Promise<{
    node_id: number;
    hours: number;
    data_points: number;
    history: Array<{
      id: number;
      node_id: number;
      cpu_usage_percent?: number;
      memory_usage_percent?: number;
      disk_usage_percent?: number;
      load_average?: number;
      running_tasks: number;
      pending_tasks: number;
      completed_tasks: number;
      recorded_at: string;
    }>;
  }> {
    const response = await apiClient.get(`/resources/nodes/${nodeId}/history`, {
      params: { hours }
    });
    return response.data;
  }

  /**
   * 获取我的配额
   */
  static async getMyQuota(): Promise<ResourceQuota> {
    const response = await apiClient.get<ResourceQuota>('/resources/quota');
    return response.data;
  }

  /**
   * 检查配额
   */
  static async checkQuota(): Promise<QuotaCheck> {
    const response = await apiClient.get<QuotaCheck>('/resources/quota/check');
    return response.data;
  }

  /**
   * 节点心跳
   */
  static async heartbeat(nodeId: number): Promise<{
    message: string;
    node_id: number;
    timestamp: string;
  }> {
    const response = await apiClient.post(`/resources/heartbeat/${nodeId}`);
    return response.data;
  }
}

export default ResourceService;
