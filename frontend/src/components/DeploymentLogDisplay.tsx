/**
 * 部署日志展示组件
 * 使用 Timeline 组件展示部署步骤日志
 */
import React, { useEffect, useState } from 'react';
import { Card, Timeline, Tag, Empty, Spin, Button, Space } from 'antd';
import {
  CheckCircleOutlined,
  SyncOutlined,
  CloseCircleOutlined,
  ClockCircleOutlined,
  LoadingOutlined,
  FileTextOutlined,
} from '@ant-design/icons';

interface DeploymentStep {
  step: number;
  name: string;
  status: 'pending' | 'running' | 'success' | 'failed';
  message?: string;
  timestamp?: string;
  duration?: number; // 毫秒
}

interface DeploymentLogDisplayProps {
  deploymentLog?: string; // JSON string
  loading?: boolean;
  title?: string;
  refreshable?: boolean;
  onRefresh?: () => void;
  autoRefresh?: boolean;
  refreshInterval?: number;
}

export const DeploymentLogDisplay: React.FC<DeploymentLogDisplayProps> = ({
  deploymentLog,
  loading = false,
  title = '部署日志',
  refreshable = false,
  onRefresh,
  autoRefresh = false,
  refreshInterval = 3000
}) => {
  const [steps, setSteps] = useState<DeploymentStep[]>([]);
  const [currentTime, setCurrentTime] = useState(new Date());

  useEffect(() => {
    if (deploymentLog) {
      try {
        const log = JSON.parse(deploymentLog);
        if (log.steps && Array.isArray(log.steps)) {
          setSteps(log.steps);
        }
      } catch (error) {
        console.error('解析部署日志失败:', error);
        setSteps([]);
      }
    } else {
      setSteps([]);
    }
  }, [deploymentLog]);

  // 自动刷新
  useEffect(() => {
    if (autoRefresh && onRefresh) {
      const interval = setInterval(() => {
        onRefresh();
        setCurrentTime(new Date());
      }, refreshInterval);
      return () => clearInterval(interval);
    }
  }, [autoRefresh, onRefresh, refreshInterval]);

  // 渲染步骤状态标签
  const getStatusTag = (status: string) => {
    const statusMap: Record<string, { text: string; color: string; icon?: React.ReactNode }> = {
      pending: { text: '待执行', color: 'default', icon: <ClockCircleOutlined /> },
      running: { text: '执行中', color: 'processing', icon: <SyncOutlined spin /> },
      success: { text: '成功', color: 'success', icon: <CheckCircleOutlined /> },
      failed: { text: '失败', color: 'error', icon: <CloseCircleOutlined /> }
    };
    const info = statusMap[status] || statusMap.pending;
    return (
      <Tag color={info.color} icon={info.icon}>
        {info.text}
      </Tag>
    );
  };

  // 渲染时间线颜色
  const getTimelineColor = (status: string): string => {
    const colorMap: Record<string, string> = {
      pending: 'gray',
      running: 'blue',
      success: 'green',
      failed: 'red'
    };
    return colorMap[status] || 'gray';
  };

  // 渲染时间线图标
  const getTimelineIcon = (status: string) => {
    const iconMap: Record<string, React.ReactNode> = {
      pending: <ClockCircleOutlined style={{ fontSize: '16px' }} />,
      running: <LoadingOutlined style={{ fontSize: '16px' }} />,
      success: <CheckCircleOutlined style={{ fontSize: '16px' }} />,
      failed: <CloseCircleOutlined style={{ fontSize: '16px' }} />
    };
    return iconMap[status] || iconMap.pending;
  };

  // 格式化持续时间
  const formatDuration = (ms?: number): string => {
    if (!ms) return '-';
    if (ms < 1000) return `${ms}ms`;
    if (ms < 60000) return `${(ms / 1000).toFixed(1)}s`;
    return `${(ms / 60000).toFixed(1)}m`;
  };

  if (loading) {
    return (
      <Card title={title} extra={refreshable && onRefresh && <Button onClick={onRefresh}>刷新</Button>}>
        <div style={{ textAlign: 'center', padding: '40px 0' }}>
          <Spin tip="加载中..." size="large" />
        </div>
      </Card>
    );
  }

  if (!steps || steps.length === 0) {
    return (
      <Card title={title} extra={refreshable && onRefresh && <Button onClick={onRefresh}>刷新</Button>}>
        <Empty description="暂无部署日志" />
      </Card>
    );
  }

  return (
    <Card
      title={title}
      extra={
        <Space>
          {autoRefresh && (
            <Tag color="blue" icon={<SyncOutlined spin />}>
              自动刷新: {refreshInterval / 1000}s
            </Tag>
          )}
          {refreshable && onRefresh && <Button onClick={onRefresh}>刷新</Button>}
        </Space>
      }
    >
      <Timeline mode="left">
        {steps.map((step, index) => (
          <Timeline.Item
            key={index}
            color={getTimelineColor(step.status)}
            dot={getTimelineIcon(step.status)}
            label={
              <div style={{ fontSize: 12, color: '#999' }}>
                {step.timestamp && new Date(step.timestamp).toLocaleTimeString()}
                {step.duration && (
                  <div style={{ marginTop: 4 }}>
                    {formatDuration(step.duration)}
                  </div>
                )}
              </div>
            }
          >
            <div style={{ paddingBottom: index < steps.length - 1 ? 16 : 0 }}>
              <Space direction="vertical" size="small" style={{ width: '100%' }}>
                <Space>
                  <span style={{ fontWeight: 'bold' }}>步骤 {step.step}: {step.name}</span>
                  {getStatusTag(step.status)}
                </Space>

                {step.message && (
                  <div style={{
                    padding: '8px 12px',
                    background: step.status === 'failed' ? '#fff2f0' : '#f5f5f5',
                    borderRadius: 4,
                    fontSize: 12,
                    color: step.status === 'failed' ? '#cf1322' : '#666'
                  }}>
                    {step.message}
                  </div>
                )}
              </Space>
            </div>
          </Timeline.Item>
        ))}
      </Timeline>

      {/* 总结信息 */}
      {steps.length > 0 && (
        <div style={{ marginTop: 24, paddingTop: 16, borderTop: '1px solid #f0f0f0' }}>
          <Space size="large">
            <div>
              <span style={{ color: '#999' }}>总步骤: </span>
              <span style={{ fontWeight: 'bold' }}>{steps.length}</span>
            </div>
            <div>
              <span style={{ color: '#999' }}>成功: </span>
              <span style={{ fontWeight: 'bold', color: '#52c41a' }}>
                {steps.filter(s => s.status === 'success').length}
              </span>
            </div>
            <div>
              <span style={{ color: '#999' }}>失败: </span>
              <span style={{ fontWeight: 'bold', color: '#ff4d4f' }}>
                {steps.filter(s => s.status === 'failed').length}
              </span>
            </div>
            <div>
              <span style={{ color: '#999' }}>进行中: </span>
              <span style={{ fontWeight: 'bold', color: '#1890ff' }}>
                {steps.filter(s => s.status === 'running').length}
              </span>
            </div>
            {steps.every(s => s.status === 'success') && (
              <Tag color="success" icon={<CheckCircleOutlined />}>
                部署成功
              </Tag>
            )}
            {steps.some(s => s.status === 'failed') && (
              <Tag color="error" icon={<CloseCircleOutlined />}>
                部署失败
              </Tag>
            )}
          </Space>
        </div>
      )}
    </Card>
  );
};

/**
 * 完整的部署详情面板
 * 包含进度显示和时间线日志
 */
export const DeploymentDetailPanel: React.FC<{
  deployment: any;
  onRefresh?: () => void;
}> = ({ deployment, onRefresh }) => {
  return (
    <Space direction="vertical" style={{ width: '100%' }} size="large">
      {/* 基本信息 */}
      <Card title="部署信息" size="small">
        <Space direction="vertical" style={{ width: '100%' }} size="small">
          <div>
            <span style={{ color: '#999' }}>部署名称: </span>
            <span style={{ fontWeight: 'bold' }}>{deployment.deployment_name}</span>
          </div>
          <div>
            <span style={{ color: '#999' }}>模型ID: </span>
            <span>{deployment.model_id}</span>
          </div>
          <div>
            <span style={{ color: '#999' }}>副本数: </span>
            <span>{deployment.replica_count}</span>
          </div>
          {deployment.endpoint_url && (
            <div>
              <span style={{ color: '#999' }}>服务地址: </span>
              <a href={deployment.endpoint_url} target="_blank" rel="noopener noreferrer">
                {deployment.endpoint_url}
              </a>
            </div>
          )}
        </Space>
      </Card>

      {/* 部署日志 */}
      <DeploymentLogDisplay
        deploymentLog={deployment.deployment_log}
        title="部署步骤"
        refreshable
        onRefresh={onRefresh}
        autoRefresh={deployment.deploy_status === 2}
      />
    </Space>
  );
};

export default DeploymentLogDisplay;
