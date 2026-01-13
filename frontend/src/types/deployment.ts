/** 模型部署相关类型定义 */

export enum DeploymentStatusEnum {
  OFFLINE = 0, // 未上线
  ONLINE = 1, // 已上线
  STOPPED = 2, // 已下线
  DEPLOYING = 3, // 部署中
  ERROR = 4 // 部署错误
}

export interface DeploymentTask {
  id: number;
  deployment_name: string;
  model_id: number;
  deploy_status: DeploymentStatusEnum;

  // 部署配置
  replica_count: number;
  gpu_config?: Record<string, unknown>;
  cpu_limit?: string;
  memory_limit?: string;
  deployment_strategy?: string; // rolling, blue-green, canary

  // 端点信息
  endpoint_url?: string;

  // 监控指标
  total_requests: number;
  success_requests: number;
  failed_requests: number;
  avg_response_time?: number;
  uptime_percentage: number;

  // 时间信息
  deployed_at?: string;
  last_heartbeat?: string;
  created_at: string;
  created_by?: number;
}

export interface DeploymentTaskForm {
  deployment_name: string;
  model_id: number;
  replica_count: number;
  gpu_config?: Record<string, unknown>;
  cpu_limit?: string;
  memory_limit?: string;
  deployment_strategy?: string;
  remark?: string;
}

export interface DeploymentTaskQuery {
  page?: number;
  page_size?: number;
  deployment_name?: string;
  model_id?: number;
  deploy_status?: DeploymentStatusEnum;
}
