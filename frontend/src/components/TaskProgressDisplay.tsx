/**
 * 实时进度显示组件
 * 使用 Ant Design Progress 和 Steps 组件显示任务执行进度
 */
import React, { useEffect, useState } from 'react';
import { Card, Progress, Steps, Tag, Spin, Space, Descriptions } from 'antd';
import { CheckCircleOutlined, SyncOutlined, ClockCircleOutlined } from '@ant-design/icons';

const { Step } = Steps;

interface TaskProgress {
  current: number;
  total: number;
  status: 'pending' | 'active' | 'finished' | 'error';
  message?: string;
}

interface TaskStep {
  title: string;
  description?: string;
  status: 'wait' | 'process' | 'finish' | 'error';
  timestamp?: string;
}

interface TaskProgressDisplayProps {
  progress?: number; // 0-100
  status?: number; // 任务状态码
  statusText?: string; // 状态文本
  steps?: TaskStep[]; // 执行步骤
  currentStep?: number; // 当前步骤
  loading?: boolean;
  title?: string;
  showPercentage?: boolean;
  refreshInterval?: number; // 自动刷新间隔（毫秒）
  onRefresh?: () => void;
}

export const TaskProgressDisplay: React.FC<TaskProgressDisplayProps> = ({
  progress = 0,
  status = 1,
  statusText,
  steps = [],
  currentStep = 0,
  loading = false,
  title = '任务进度',
  showPercentage = true,
  refreshInterval,
  onRefresh
}) => {
  const [currentTime, setCurrentTime] = useState(new Date());

  useEffect(() => {
    // 设置定时刷新
    let interval: NodeJS.Timeout | undefined;
    if (refreshInterval && onRefresh) {
      interval = setInterval(() => {
        onRefresh();
        setCurrentTime(new Date());
      }, refreshInterval);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [refreshInterval, onRefresh]);

  // 计算进度条状态
  const getProgressStatus = (): 'success' | 'exception' | 'normal' | 'active' => {
    if (status === 3) return 'success'; // 已完成
    if (status === 4) return 'exception'; // 失败
    if (status === 2) return 'active'; // 进行中
    return 'normal'; // 待处理
  };

  // 计算整体状态标签
  const getStatusTag = () => {
    const statusMap: Record<number, { text: string; color: string }> = {
      1: { text: '待处理', color: 'default' },
      2: { text: '进行中', color: 'processing' },
      3: { text: '已完成', color: 'success' },
      4: { text: '失败', color: 'error' },
      5: { text: '已取消', color: 'warning' }
    };
    const info = statusMap[status] || { text: '未知', color: 'default' };
    return <Tag color={info.color}>{info.text}</Tag>;
  };

  if (loading) {
    return (
      <Card title={title}>
        <div style={{ textAlign: 'center', padding: '40px 0' }}>
          <Spin tip="加载中..." size="large" />
        </div>
      </Card>
    );
  }

  return (
    <Card title={title} extra={getStatusTag()}>
      <Space direction="vertical" style={{ width: '100%' }} size="large">
        {/* 进度条 */}
        {showPercentage && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
              <span>完成度</span>
              <span style={{ fontWeight: 'bold' }}>{progress.toFixed(1)}%</span>
            </div>
            <Progress
              percent={progress}
              status={getProgressStatus()}
              strokeColor={{
                '0%': '#108ee9',
                '100%': '#87d068',
              }}
            />
          </div>
        )}

        {/* 步骤显示 */}
        {steps && steps.length > 0 && (
          <div>
            <h4>执行步骤</h4>
            <Steps
              current={currentStep}
              direction="vertical"
              size="small"
            >
              {steps.map((step, index) => {
                let icon = undefined;
                if (step.status === 'finish') icon = <CheckCircleOutlined />;
                if (step.status === 'process') icon = <SyncOutlined spin />;
                if (step.status === 'wait') icon = <ClockCircleOutlined />;

                return (
                  <Step
                    key={index}
                    title={step.title}
                    description={step.description}
                    status={step.status}
                    icon={icon}
                  />
                );
              })}
            </Steps>
          </div>
        )}

        {/* 状态信息 */}
        {statusText && (
          <Descriptions size="small" column={1}>
            <Descriptions.Item label="当前状态">
              {statusText}
            </Descriptions.Item>
            {refreshInterval && (
              <Descriptions.Item label="上次更新">
                {currentTime.toLocaleTimeString()}
              </Descriptions.Item>
            )}
          </Descriptions>
        )}
      </Space>
    </Card>
  );
};

/**
 * 训练任务进度专用组件
 */
export const TrainingProgressDisplay: React.FC<{
  progress?: number;
  status?: number;
  currentEpoch?: number;
  totalEpochs?: number;
  lossCurve?: string;
}> = ({ progress = 0, status = 1, currentEpoch = 0, totalEpochs = 0, lossCurve }) => {
  const steps: TaskStep[] = [
    { title: '初始化环境', status: currentEpoch > 0 ? 'finish' : 'process' },
    { title: '加载数据集', status: currentEpoch > 0 ? 'finish' : 'wait' },
    { title: `训练模型 (${currentEpoch}/${totalEpochs})`, status: status === 2 ? 'process' : status === 3 ? 'finish' : 'wait' },
    { title: '保存模型', status: status === 3 ? 'finish' : 'wait' }
  ];

  return (
    <TaskProgressDisplay
      title="训练进度"
      progress={progress}
      status={status}
      currentStep={status === 3 ? 3 : status === 2 ? 2 : 0}
      steps={steps}
      showPercentage
    />
  );
};

/**
 * 评估任务进度专用组件
 */
export const EvaluationProgressDisplay: React.FC<{
  progress?: number;
  status?: number;
  currentStep?: number;
  totalSteps?: number;
}> = ({ progress = 0, status = 1, currentStep = 0, totalSteps = 0 }) => {
  const steps: TaskStep[] = [
    { title: '初始化', status: currentStep > 0 ? 'finish' : 'process' },
    { title: '加载模型', status: currentStep > 1 ? 'finish' : currentStep === 1 ? 'process' : 'wait' },
    { title: '运行评估', status: currentStep > 2 ? 'finish' : currentStep === 2 ? 'process' : 'wait' },
    { title: '生成报告', status: status === 3 ? 'finish' : 'wait' }
  ];

  return (
    <TaskProgressDisplay
      title="评估进度"
      progress={progress}
      status={status}
      currentStep={currentStep}
      steps={steps}
      showPercentage
    />
  );
};

/**
 * 部署任务进度专用组件
 */
export const DeploymentProgressDisplay: React.FC<{
  progress?: number;
  status?: number;
  deploymentLog?: string;
}> = ({ progress = 0, status = 1, deploymentLog }) => {
  // 解析部署日志，提取步骤信息
  const parseDeploymentSteps = (): TaskStep[] => {
    if (!deploymentLog) {
      return [
        { title: '准备环境', status: 'wait' },
        { title: '加载模型', status: 'wait' },
        { title: '初始化服务', status: 'wait' },
        { title: '启动服务', status: 'wait' },
        { title: '健康检查', status: 'wait' }
      ];
    }

    try {
      const log = JSON.parse(deploymentLog);
      return log.steps || [];
    } catch {
      return [
        { title: '准备环境', status: 'wait' },
        { title: '加载模型', status: 'wait' },
        { title: '初始化服务', status: 'wait' },
        { title: '启动服务', status: 'wait' },
        { title: '健康检查', status: 'wait' }
      ];
    }
  };

  const steps = parseDeploymentSteps();
  const currentStep = steps.findIndex(s => s.status === 'process');

  return (
    <TaskProgressDisplay
      title="部署进度"
      progress={progress}
      status={status}
      currentStep={currentStep >= 0 ? currentStep : (status === 3 ? 4 : 0)}
      steps={steps}
      showPercentage
    />
  );
};

export default TaskProgressDisplay;
