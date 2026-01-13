/**
 * 任务队列服务
 */
import { apiClient } from '../utils/axios';

const API_BASE = '/tasks'; // apiClient已经包含了/api/v1前缀

export interface TaskQueueItem {
  id: number;
  task_type: string;
  task_name: string;
  priority: string;
  status: string;
  required_cpu_cores: number;
  required_memory_gb: number;
  required_gpu_count: number;
  estimated_duration_minutes: number;
  assigned_node_id?: number;
  assigned_node_name?: string;
  assigned_at?: string;
  started_at?: string;
  completed_at?: string;
  error_message?: string;
  created_at: string;
  updated_at: string;
}

export interface QueueStatus {
  pending: number;
  scheduled: number;
  running: number;
  total_waiting: number;
}

export interface NodeWorkload {
  node_id: number;
  node_name: string;
  total_tasks: number;
  active_tasks: number;
  cpu_usage: number;
  memory_usage: number;
}

class TaskQueueService {
  /**
   * 提交任务到队列
   */
  async submitTask(data: {
    task_type: string;
    task_name: string;
    task_config: Record<string, any>;
    required_cpu_cores: number;
    required_memory_gb: number;
    required_gpu_count: number;
    estimated_duration_minutes: number;
    priority: string;
  }) {
    const response = await apiClient.post(`${API_BASE}/queue/submit`, data);
    return response.data;
  }

  /**
   * 获取我的任务队列
   */
  async getMyTasks(params?: { status?: string; limit?: number; offset?: number }): Promise<TaskQueueItem[]> {
    const response = await apiClient.get(`${API_BASE}/queue/my`, { params });
    return response.data;
  }

  /**
   * 获取所有任务(管理员)
   */
  async getAllTasks(params?: { status?: string; limit?: number; offset?: number }): Promise<TaskQueueItem[]> {
    const response = await apiClient.get(`${API_BASE}/queue/all`, { params });
    return response.data;
  }

  /**
   * 获取队列状态
   */
  async getQueueStatus(): Promise<QueueStatus> {
    const response = await apiClient.get(`${API_BASE}/queue/status`);
    return response.data;
  }

  /**
   * 取消任务
   */
  async cancelTask(taskId: number): Promise<void> {
    await apiClient.post(`${API_BASE}/queue/${taskId}/cancel`);
  }

  /**
   * 手动触发调度(管理员)
   */
  async triggerSchedule(): Promise<void> {
    await apiClient.post(`${API_BASE}/queue/schedule`);
  }

  /**
   * 获取节点工作负载
   */
  async getNodeWorkload(nodeId: number): Promise<NodeWorkload> {
    const response = await apiClient.get(`${API_BASE}/nodes/${nodeId}/workload`);
    return response.data;
  }
}

export default new TaskQueueService();
