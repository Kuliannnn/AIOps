/**
 * 队列监控服务
 */
import { apiClient } from '../utils/axios';

export interface QueueTask {
  id: number;
  task_name: string;
  task_type: string;
  status: 'pending' | 'scheduled' | 'running' | 'completed' | 'failed';
  priority: 'low' | 'medium' | 'high' | 'urgent';
  assigned_node_name?: string;
  required_cpu_cores: number;
  required_memory_gb: number;
  required_gpu_count: number;
  estimated_duration_minutes: number;
  created_at: string;
  started_at?: string;
  completed_at?: string;
  error_message?: string;
}

export interface QueueStats {
  pending: number;
  scheduled: number;
  running: number;
  total_waiting: number;
}

export interface BatchEvaluationRequest {
  model_ids: number[];
  dataset_id: number;
  priority?: string;
  required_cpu_cores?: number;
  required_memory_gb?: number;
  required_gpu_count?: number;
  estimated_duration_minutes?: number;
  evaluation_mode?: number;
}

/**
 * 获取队列任务列表
 */
export const getQueueTasks = async () => {
  try {
    // 使用 /tasks/queue/my 获取当前用户的任务
    const response = await apiClient.get<QueueTask[]>('/tasks/queue/my');
    // 返回格式需要适配前端组件
    const items = response.data || [];
    return { items, total: items.length };
  } catch (error) {
    console.error('获取队列任务失败:', error);
    // 返回空数据避免崩溃
    return { items: [], total: 0 };
  }
};

/**
 * 获取队列统计信息
 */
export const getQueueStats = async () => {
  try {
    const response = await apiClient.get<QueueStats>('/tasks/queue/status');
    return response.data || { pending: 0, scheduled: 0, running: 0, total_waiting: 0 };
  } catch (error) {
    console.error('获取队列统计失败:', error);
    // 返回默认值
    return { pending: 0, scheduled: 0, running: 0, total_waiting: 0 };
  }
};

/**
 * 获取评估队列统计
 */
export const getEvaluationQueueStats = async () => {
  const response = await apiClient.get<QueueStats>('/batch-evaluation/queue/stats');
  return response.data;
};

/**
 * 提交批量评估任务
 */
export const submitBatchEvaluation = async (data: BatchEvaluationRequest) => {
  const response = await apiClient.post('/batch-evaluation/submit', data);
  return response.data;
};

/**
 * 获取批量评估任务状态
 */
export const getBatchEvaluationStatus = async (batchId: string) => {
  const response = await apiClient.get(`/batch-evaluation/status/${batchId}`);
  return response.data;
};

/**
 * 取消批量评估任务
 */
export const cancelBatchEvaluation = async (batchId: string) => {
  const response = await apiClient.post(`/batch-evaluation/cancel/${batchId}`);
  return response.data;
};

/**
 * 获取评估历史记录
 */
export const getEvaluationHistory = async (skip: number = 0, limit: number = 20) => {
  const response = await apiClient.get('/batch-evaluation/history', { params: { skip, limit } });
  return response.data;
};

/**
 * 取消队列任务
 */
export const cancelQueueTask = async (taskId: number) => {
  const response = await apiClient.post(`/tasks/queue/${taskId}/cancel`);
  return response.data;
};

export const queueService = {
  getQueueTasks,
  getQueueStats,
  submitBatchEvaluation,
  cancelQueueTask,
};
