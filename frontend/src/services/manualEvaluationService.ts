/**
 * 手动评估服务
 * 处理手动标注和审核相关的API调用
 */
import { apiClient } from '../utils/axios';

/**
 * 手动评估任务
 */
export interface ManualEvaluationTask {
  id: number;
  evaluation_task_id: number;
  status: number; // 0-pending, 1-in_progress, 2-completed, 3-cancelled
  sample_size: number;
  annotated_count: number;
  sampling_method: string;
  assignee_id?: number;
  due_date?: string;
  created_at: string;
  started_at?: string;
  completed_at?: string;
  notes?: string;
  progress?: {
    annotated: number;
    total: number;
    percentage: number;
  };
  metrics?: {
    total: number;
    annotated: number;
    accuracy: number;
    correct: number;
    incorrect: number;
    label_accuracy?: Record<string, number>;
  };
}

/**
 * 样本数据
 */
export interface AnnotationSample {
  id?: number;
  text: string;
  pred_label: string;
  confidence?: number;
  true_label?: string;
  is_correct?: number;
  confidence_score?: number;
  notes?: string;
}

/**
 * 标注记录
 */
export interface Annotation {
  id: number;
  task_id: number;
  text: string;
  pred_label: string;
  true_label: string;
  model_confidence?: number;
  is_correct?: number;
  confidence_score?: number;
  notes?: string;
  annotated_at: string;
}

/**
 * 标注指南
 */
export interface AnnotationGuideline {
  id: number;
  name: string;
  description: string;
  labels: Array<{ name: string; description: string }>;
  guidelines?: string;
  examples?: Array<{ text: string; label: string; reason: string }>;
  version: string;
  is_active: number;
  created_at: string;
}

/**
 * 创建手动评估任务请求
 */
export interface CreateManualTaskRequest {
  evaluation_task_id: number;
  sample_size?: number;
  sampling_method?: string;
  assignee_id?: number;
  due_date?: string;
  notes?: string;
}

/**
 * 提交标注请求
 */
export interface SubmitAnnotationRequest {
  task_id: number;
  text: string;
  pred_label: string;
  true_label: string;
  model_confidence?: number;
  is_correct?: number;
  confidence_score?: number;
  notes?: string;
}

/**
 * 手动评估服务类
 */
export class ManualEvaluationService {
  /**
   * 创建手动评估任务
   */
  static async createTask(data: CreateManualTaskRequest): Promise<ManualEvaluationTask> {
    const response = await apiClient.post<{ code: number; data: ManualEvaluationTask }>(
      '/manual-evaluation/tasks',
      data
    );
    return response.data.data;
  }

  /**
   * 获取手动评估任务详情
   */
  static async getTask(taskId: number): Promise<ManualEvaluationTask> {
    const response = await apiClient.get<{ code: number; data: ManualEvaluationTask }>(
      `/manual-evaluation/tasks/${taskId}`
    );
    return response.data.data;
  }

  /**
   * 查询手动评估任务列表
   */
  static async listTasks(params?: {
    status?: number;
    assignee_id?: number;
    evaluation_task_id?: number;
    skip?: number;
    limit?: number;
  }): Promise<{ items: ManualEvaluationTask[]; total: number }> {
    const response = await apiClient.get<{
      code: number;
      data: { items: ManualEvaluationTask[]; total: number; skip: number; limit: number };
    }>('/manual-evaluation/tasks', { params });

    return {
      items: response.data.data.items,
      total: response.data.data.total,
    };
  }

  /**
   * 更新任务状态
   */
  static async updateTaskStatus(taskId: number, status: number): Promise<ManualEvaluationTask> {
    const response = await apiClient.put<{ code: number; data: ManualEvaluationTask }>(
      `/manual-evaluation/tasks/${taskId}`,
      { status }
    );
    return response.data.data;
  }

  /**
   * 删除手动评估任务
   */
  static async deleteTask(taskId: number): Promise<void> {
    await apiClient.delete(`/manual-evaluation/tasks/${taskId}`);
  }

  /**
   * 获取待标注样本
   */
  static async getSamples(taskId: number, n: number = 20, method?: string): Promise<AnnotationSample[]> {
    const params: any = { n };
    if (method) params.method = method;

    const response = await apiClient.get<{
      code: number;
      data: { task_id: number; samples: AnnotationSample[]; count: number };
    }>(`/manual-evaluation/tasks/${taskId}/samples`, { params });

    return response.data.data.samples;
  }

  /**
   * 提交标注
   */
  static async submitAnnotation(data: SubmitAnnotationRequest): Promise<Annotation> {
    const response = await apiClient.post<{ code: number; data: Annotation }>(
      '/manual-evaluation/annotations',
      data
    );
    return response.data.data;
  }

  /**
   * 获取标注记录列表
   */
  static async getAnnotations(
    taskId: number,
    skip: number = 0,
    limit: number = 50
  ): Promise<{ items: Annotation[]; total: number }> {
    const response = await apiClient.get<{
      code: number;
      data: { items: Annotation[]; total: number; skip: number; limit: number };
    }>(`/manual-evaluation/tasks/${taskId}/annotations`, {
      params: { skip, limit },
    });

    return {
      items: response.data.data.items,
      total: response.data.data.total,
    };
  }

  /**
   * 获取手动评估指标
   */
  static async getMetrics(taskId: number): Promise<{
    total: number;
    annotated: number;
    accuracy: number;
    correct: number;
    incorrect: number;
    label_accuracy?: Record<string, number>;
  }> {
    const response = await apiClient.get<{
      code: number;
      data: { task_id: number; metrics: any; computed_at: string };
    }>(`/manual-evaluation/tasks/${taskId}/metrics`);

    return response.data.data.metrics;
  }

  /**
   * 获取当前激活的标注指南
   */
  static async getActiveGuideline(): Promise<AnnotationGuideline> {
    const response = await apiClient.get<{ code: number; data: AnnotationGuideline }>(
      '/manual-evaluation/guidelines/active'
    );
    return response.data.data;
  }

  /**
   * 查询标注指南列表
   */
  static async listGuidelines(skip: number = 0, limit: number = 20): Promise<{
    items: AnnotationGuideline[];
    total: number;
  }> {
    const response = await apiClient.get<{
      code: number;
      data: { items: AnnotationGuideline[]; total: number; skip: number; limit: number };
    }>('/manual-evaluation/guidelines', { params: { skip, limit } });

    return {
      items: response.data.data.items,
      total: response.data.data.total,
    };
  }

  /**
   * 创建标注指南
   */
  static async createGuideline(data: {
    name: string;
    description: string;
    labels: Array<{ name: string; description: string }>;
    guidelines?: string;
    examples?: Array<{ text: string; label: string; reason: string }>;
  }): Promise<AnnotationGuideline> {
    const response = await apiClient.post<{ code: number; data: AnnotationGuideline }>(
      '/manual-evaluation/guidelines',
      data
    );
    return response.data.data;
  }
}

export default ManualEvaluationService;
