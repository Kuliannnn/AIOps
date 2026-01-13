/**
 * 告警服务
 */
import { apiClient } from '../utils/axios';

/**
 * 告警规则
 */
export interface AlertRule {
  id: number;
  name: string;
  rule_type: string;
  metric_name: string;
  threshold_type: string;
  threshold_value: number;
  duration: number;
  severity: string;
  notification_enabled: boolean;
  notification_channels?: string;
  is_active: boolean;
  description?: string;
  created_at?: string;
  updated_at?: string;
}

/**
 * 告警历史
 */
export interface AlertHistory {
  id: number;
  rule_id: number;
  rule_name: string;
  alert_type: string;
  severity: string;
  metric_name: string;
  current_value?: number;
  threshold_value?: number;
  status: string;
  node_id?: number;
  node_name?: string;
  message?: string;
  fired_at: string;
  resolved_at?: string;
  duration_seconds?: number;
  notification_sent: boolean;
  notification_result?: string;
}

/**
 * 告警统计
 */
export interface AlertStatistics {
  total_alerts: number;
  firing_count: number;
  resolved_count: number;
  critical_count: number;
  warning_count: number;
  hours: number;
}

/**
 * 创建告警规则请求
 */
export interface CreateAlertRuleRequest {
  name: string;
  rule_type: string;
  metric_name: string;
  threshold_type: string;
  threshold_value: number;
  duration?: number;
  severity?: string;
  notification_enabled?: boolean;
  notification_channels?: string;
  description?: string;
}

/**
 * 更新告警规则请求
 */
export interface UpdateAlertRuleRequest {
  name?: string;
  threshold_type?: string;
  threshold_value?: number;
  duration?: number;
  severity?: string;
  notification_enabled?: boolean;
  notification_channels?: string;
  is_active?: boolean;
  description?: string;
}

/**
 * 告警服务类
 */
export class AlertService {
  /**
   * 获取告警规则列表
   */
  static async getAlertRules(ruleType?: string): Promise<AlertRule[]> {
    const params = ruleType ? { rule_type: ruleType } : {};
    const response = await apiClient.get<AlertRule[]>('/alerts/rules', { params });
    return response.data;
  }

  /**
   * 创建告警规则
   */
  static async createAlertRule(data: CreateAlertRuleRequest): Promise<AlertRule> {
    const response = await apiClient.post<AlertRule>('/alerts/rules', data);
    return response.data;
  }

  /**
   * 更新告警规则
   */
  static async updateAlertRule(ruleId: number, data: UpdateAlertRuleRequest): Promise<AlertRule> {
    const response = await apiClient.put<AlertRule>(`/alerts/rules/${ruleId}`, data);
    return response.data;
  }

  /**
   * 删除告警规则
   */
  static async deleteAlertRule(ruleId: number): Promise<{ message: string }> {
    const response = await apiClient.delete<{ message: string }>(`/alerts/rules/${ruleId}`);
    return response.data;
  }

  /**
   * 获取告警历史
   */
  static async getAlertHistory(params?: {
    skip?: number;
    limit?: number;
    status?: string;
    severity?: string;
    hours?: number;
  }): Promise<{
    total: number;
    alerts: AlertHistory[];
  }> {
    const response = await apiClient.get<{ total: number; alerts: AlertHistory[] }>('/alerts/history', {
      params
    });
    return response.data;
  }

  /**
   * 获取告警统计
   */
  static async getAlertStatistics(hours: number = 24): Promise<AlertStatistics> {
    const response = await apiClient.get<AlertStatistics>('/alerts/statistics', {
      params: { hours }
    });
    return response.data;
  }

  /**
   * 测试告警检测
   */
  static async testAlert(nodeId: number): Promise<{
    message: string;
    node_id: number;
    metrics_checked: string[];
  }> {
    const response = await apiClient.post<{
      message: string;
      node_id: number;
      metrics_checked: string[];
    }>(`/alerts/test?node_id=${nodeId}`);
    return response.data;
  }
}

export default AlertService;
