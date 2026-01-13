/**
 * 模型管理 - 类型定义
 */

/**
 * 模型类型枚举
 */
export enum ModelTypeEnum {
  GPT = 1,
  BERT = 2,
  TRADITIONAL = 3
}

/**
 * 模型类型显示名称
 */
export const ModelTypeLabels: Record<ModelTypeEnum, string> = {
  [ModelTypeEnum.GPT]: 'GPT大模型',
  [ModelTypeEnum.BERT]: 'BERT模型',
  [ModelTypeEnum.TRADITIONAL]: '传统深度学习模型'
};

/**
 * 模型参数配置
 */
export interface ModelParameters {
  layers?: number;
  hidden_size?: number;
  attention_heads?: number;
  vocab_size?: number;
  max_position_embeddings?: number;
}

/**
 * 模型基础信息
 */
export interface ModelBase {
  model_name: string;
  model_type: ModelTypeEnum;
  model_version: string;
  base_model_id?: number;
  parameters?: ModelParameters;
  framework?: string;
  task_type?: string;
  description?: string;
  is_public: boolean;
  is_active: boolean;
  remark?: string;
}

/**
 * 模型创建参数
 */
export interface ModelCreate extends ModelBase {
  file_path?: string;
  file_hash?: string;
}

/**
 * 模型更新参数
 */
export interface ModelUpdate {
  model_name?: string;
  description?: string;
  is_public?: boolean;
  is_active?: boolean;
  remark?: string;
}

/**
 * 模型响应数据
 */
export interface Model extends ModelBase {
  id: number;
  model_size_mb?: number;
  parameter_count?: number;
  file_path?: string;
  file_hash?: string;
  created_at: string;
  created_by?: number;
  updated_at: string;
  updated_by?: number;
}

/**
 * 模型查询参数
 */
export interface ModelQueryParams {
  page?: number;
  page_size?: number;
  model_type?: ModelTypeEnum;
  is_public?: boolean;
  is_active?: boolean;
  keyword?: string;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
}

/**
 * 模型列表响应
 */
export interface ModelListResponse {
  items: Model[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

/**
 * API响应包装
 */
export interface ApiResponse<T> {
  code: number;
  message: string;
  data: T;
  meta?: {
    timestamp: string;
    request_id: string;
  };
}
