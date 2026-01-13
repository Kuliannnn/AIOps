/** 训练任务相关类型定义 */

export enum TrainingStatusEnum {
  PENDING = 0,
  RUNNING = 1,
  COMPLETED = 2,
  FAILED = 3,
  CANCELLED = 4
}

export enum TrainingAlgorithmEnum {
  FULL = 1, // 全量训练
  LORA = 2, // LoRA
  QLORA = 3 // QLoRA
}

export interface TrainingTask {
  id: number;
  task_name: string;
  model_id: number;
  dataset_id?: number;
  base_model_id?: number;
  training_algorithm?: TrainingAlgorithmEnum;
  algorithm?: string; // 训练算法: full, lora, qlora
  training_status: TrainingStatusEnum;

  // 新增字段
  model_type?: string; // 模型类型: text_generation, text_classification等
  framework?: string; // 框架: pytorch, tensorflow, keras等
  data_format?: string; // 数据格式: jsonl, json, csv等
  device_type?: string; // 设备类型: gpu, cpu, mps

  // 训练配置
  dataset_path?: string;
  output_path?: string;
  epochs?: number;
  batch_size?: number;
  learning_rate?: number;
  gpu_config?: Record<string, unknown>;
  hyperparameters?: Record<string, unknown>;

  // 进度信息
  progress_percentage?: number;
  current_epoch?: number;
  total_epochs?: number;
  loss_values?: number[];
  training_progress?: number;

  // 结果信息
  training_start_time?: string;
  training_end_time?: string;
  start_time?: string;
  end_time?: string;
  training_duration?: number;
  final_loss?: number;
  model_checkpoint_path?: string;
  evaluation_metrics?: Record<string, unknown>;
  accuracy?: number;
  loss_curve?: string;

  // 其他
  error_message?: string;
  remark?: string;
  created_at: string;
  updated_at: string;
  created_by?: number;
  updated_by?: number;
}

export interface TrainingTaskForm {
  task_name: string;
  model_id: number;
  base_model_id?: number;
  training_algorithm: TrainingAlgorithmEnum;
  dataset_path: string;
  output_path: string;
  epochs: number;
  batch_size: number;
  learning_rate: number;
  gpu_config?: Record<string, unknown>;
  remark?: string;
}

export interface TrainingTaskQuery {
  page?: number;
  page_size?: number;
  task_name?: string;
  model_id?: number;
  training_status?: TrainingStatusEnum;
}
