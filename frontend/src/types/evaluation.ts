/** 评估任务相关类型定义 */

export enum EvaluationStatusEnum {
  PENDING = 0,
  RUNNING = 1,
  COMPLETED = 2,
  FAILED = 3
}

export enum EvaluationModeEnum {
  AUTOMATED = 1, // 自动化评估
  MANUAL = 2 // 人工评估
}

export interface EvaluationTask {
  id: number;
  task_name: string;
  model_id: number;
  evaluation_mode: EvaluationModeEnum;
  eval_status: EvaluationStatusEnum;

  // 评估配置
  test_dataset_path?: string;
  test_cases?: Array<{
    question: string;
    expected_answer: string;
    category: string;
  }>;

  // 评估维度
  knowledge_accuracy_score?: number;
  business_capability_score?: number;
  general_capability_score?: number;
  safety_ethics_score?: number;
  overall_score?: number;

  // 详细结果
  evaluation_details?: Record<string, unknown>;
  total_test_cases?: number;
  passed_test_cases?: number;
  failed_test_cases?: number;

  // 时间信息
  evaluation_start_time?: string;
  evaluation_end_time?: string;
  evaluation_duration?: number;

  // 其他
  error_message?: string;
  remark?: string;
  created_at: string;
  updated_at: string;
  created_by?: number;
  updated_by?: number;
}

export interface EvaluationTaskForm {
  task_name: string;
  model_id: number;
  evaluation_mode: EvaluationModeEnum;
  test_dataset_path?: string;
  remark?: string;
}

export interface EvaluationTaskQuery {
  page?: number;
  page_size?: number;
  task_name?: string;
  model_id?: number;
  eval_status?: EvaluationStatusEnum;
}
