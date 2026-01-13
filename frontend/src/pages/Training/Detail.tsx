/**
 * 训练任务详情页面
 * 显示完整的训练信息、模型、数据集和进度
 */
import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Row, Col, Button, Space, message, Spin, Tag, Descriptions, Progress, Statistic } from 'antd';
import { ArrowLeftOutlined, ReloadOutlined, PlayCircleOutlined, PauseCircleOutlined } from '@ant-design/icons';
import { trainingService } from '../../services/trainingService';
import { TrainingCurveChart } from '../../components/TrainingCurveChart';
import { TrainingProgressDisplay } from '../../components/TaskProgressDisplay';
import type { TrainingTask } from '../../types/training';

interface TrainingDetail extends TrainingTask {
  model_name?: string;
  dataset_name?: string;
  model_file_path?: string;
  dataset_file_path?: string;
  dataset_size?: number;
}

const TrainingDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [task, setTask] = useState<TrainingDetail | null>(null);

  const loadTaskDetail = async () => {
    if (!id) return;
    try {
      setLoading(true);
      const data = await trainingService.get(parseInt(id));
      setTask(data);
    } catch (error) {
      message.error('加载任务详情失败');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTaskDetail();
    // 如果任务正在训练中,每3秒自动刷新
    const interval = setInterval(() => {
      if (task?.training_status === 2) {
        loadTaskDetail();
      }
    }, 3000);
    return () => clearInterval(interval);
  }, [id, task?.training_status]);

  if (loading || !task) {
    return (
      <div style={{ padding: 24, textAlign: 'center' }}>
        <Spin size="large" tip="加载中..." />
      </div>
    );
  }

  // 状态映射
  const getStatusMap = (status: number) => {
    const map = {
      1: { text: '待训练', color: 'default' },
      2: { text: '训练中', color: 'processing' },
      3: { text: '已完成', color: 'success' },
      4: { text: '失败', color: 'error' },
      5: { text: '已取消', color: 'warning' }
    };
    return map[status as keyof typeof map] || { text: '未知', color: 'default' };
  };

  // 算法映射
  const getAlgorithmName = (algorithm: string) => {
    const map: Record<string, string> = {
      'lora': 'LoRA',
      'qlora': 'QLoRA',
      'full': '全量微调',
      'adalora': 'AdaLoRA',
      'adapter': 'Adapter',
      'prefix': 'Prefix Tuning',
      'prompt': 'Prompt Tuning'
    };
    return map[algorithm] || algorithm;
  };

  const handleStartTraining = async () => {
    if (!task) return;
    try {
      await trainingService.start(task.id);
      message.success('训练已启动');
      loadTaskDetail();
    } catch {
      message.error('启动失败');
    }
  };

  const handleStopTraining = async () => {
    if (!task) return;
    try {
      await trainingService.stop(task.id);
      message.success('训练已停止');
      loadTaskDetail();
    } catch {
      message.error('停止失败');
    }
  };

  return (
    <div style={{ padding: 24 }}>
      {/* 头部操作栏 */}
      <Card style={{ marginBottom: 16 }}>
        <Space style={{ width: '100%', justifyContent: 'space-between' }}>
          <Space>
            <Button icon={<ArrowLeftOutlined />} onClick={() => navigate(-1)}>
              返回列表
            </Button>
            <Button icon={<ReloadOutlined />} onClick={loadTaskDetail}>
              刷新
            </Button>
          </Space>
          <Space>
            {task.training_status === 1 && (
              <Button type="primary" icon={<PlayCircleOutlined />} onClick={handleStartTraining}>
                开始训练
              </Button>
            )}
            {task.training_status === 2 && (
              <Button danger icon={<PauseCircleOutlined />} onClick={handleStopTraining}>
                停止训练
              </Button>
            )}
          </Space>
        </Space>
      </Card>

      <Row gutter={[16, 16]}>
        {/* 任务基本信息 */}
        <Col span={24}>
          <Card title="任务信息" extra={<Tag color={getStatusMap(task.training_status).color}>{getStatusMap(task.training_status).text}</Tag>}>
            <Descriptions column={{ xs: 1, sm: 2, md: 3 }}>
              <Descriptions.Item label="任务名称">{task.task_name}</Descriptions.Item>
              <Descriptions.Item label="任务ID">{task.id}</Descriptions.Item>
              <Descriptions.Item label="创建时间">{task.created_at}</Descriptions.Item>
              <Descriptions.Item label="算法">
                <Tag>{getAlgorithmName(task.algorithm || '')}</Tag>
              </Descriptions.Item>
              <Descriptions.Item label="框架">
                <Tag>{task.framework || 'PyTorch'}</Tag>
              </Descriptions.Item>
              <Descriptions.Item label="设备类型">
                <Tag>{task.device_type?.toUpperCase() || 'GPU'}</Tag>
              </Descriptions.Item>
            </Descriptions>
          </Card>
        </Col>

        {/* 模型信息 */}
        <Col xs={24} md={12}>
          <Card title="模型信息" size="small">
            <Descriptions column={1} size="small">
              <Descriptions.Item label="模型ID">{task.model_id}</Descriptions.Item>
              <Descriptions.Item label="模型名称">{task.model_name || '-'}</Descriptions.Item>
              <Descriptions.Item label="模型路径">
                {task.model_file_path ? (
                  <span style={{ fontSize: 12, fontFamily: 'monospace' }}>
                    {task.model_file_path.split('/').slice(-3).join('/')}
                  </span>
                ) : '-'}
              </Descriptions.Item>
            </Descriptions>
          </Card>
        </Col>

        {/* 数据集信息 */}
        <Col xs={24} md={12}>
          <Card title="数据集信息" size="small">
            <Descriptions column={1} size="small">
              <Descriptions.Item label="数据集ID">{task.dataset_id}</Descriptions.Item>
              <Descriptions.Item label="数据集名称">{task.dataset_name || '-'}</Descriptions.Item>
              <Descriptions.Item label="数据格式">
                <Tag>{task.data_format || 'jsonl'}</Tag>
              </Descriptions.Item>
              <Descriptions.Item label="数据集路径">
                {task.dataset_file_path ? (
                  <span style={{ fontSize: 12, fontFamily: 'monospace' }}>
                    {task.dataset_file_path.split('/').slice(-2).join('/')}
                  </span>
                ) : '-'}
              </Descriptions.Item>
            </Descriptions>
          </Card>
        </Col>

        {/* 训练参数 */}
        <Col xs={24} md={12}>
          <Card title="训练参数" size="small">
            <Row gutter={16}>
              <Col span={8}>
                <Statistic
                  title="训练轮数"
                  value={task.epochs || (task.hyperparameters as any)?.epochs || 0}
                  suffix="epochs"
                />
              </Col>
              <Col span={8}>
                <Statistic
                  title="批次大小"
                  value={task.batch_size || (task.hyperparameters as any)?.batch_size || 0}
                />
              </Col>
              <Col span={8}>
                <Statistic
                  title="学习率"
                  value={task.learning_rate || (task.hyperparameters as any)?.learning_rate || 0}
                  precision={4}
                  prefix="lr="
                />
              </Col>
            </Row>
          </Card>
        </Col>

        {/* 训练进度 */}
        <Col xs={24} md={12}>
          <Card title="训练进度" size="small">
            <Space direction="vertical" style={{ width: '100%' }} size="16}>
              <div>
                <div style={{ marginBottom: 8, display: 'flex', justifyContent: 'space-between' }}>
                  <span>总体进度</span>
                  <span>{task.training_progress?.toFixed(1) || 0}%</span>
                </div>
                <Progress percent={task.training_progress || 0} status={task.training_status === 4 ? 'exception' : task.training_status === 3 ? 'success' : 'active'} />
              </div>
              {task.start_time && (
                <div style={{ fontSize: 12, color: '#666' }}>
                  <div>开始时间: {task.start_time}</div>
                  {task.end_time && <div>结束时间: {task.end_time}</div>}
                  {task.start_time && task.end_time && (
                    <div>
                      耗时: {new Date(task.end_time).getTime() - new Date(task.start_time).getTime()}ms
                    </div>
                  )}
                </div>
              )}
            </Space>
          </Card>
        </Col>

        {/* 训练曲线 */}
        {task.loss_curve && (
          <Col span={24}>
            <TrainingCurveChart
              lossCurve={task.loss_curve}
              title={`训练损失曲线 - ${task.task_name}`}
              height={300}
            />
          </Col>
        )}

        {/* 最终指标 */}
        {task.final_loss && (
          <Col span={24}>
            <Card title="训练结果" size="small">
              <Row gutter={16}>
                <Col xs={12} sm={6}>
                  <Statistic title="最终损失" value={task.final_loss} precision={4} />
                </Col>
                {task.accuracy && (
                  <Col xs={12} sm={6}>
                    <Statistic title="准确率" value={task.accuracy * 100} precision={2} suffix="%" />
                  </Col>
                )}
              </Row>
            </Card>
          </Col>
        )}

        {/* 错误信息 */}
        {task.error_message && (
          <Col span={24}>
            <Card title="错误信息" size="small" style={{ borderColor: '#ff4d4f' }}>
              <pre style={{ color: '#ff4d4f', whiteSpace: 'pre-wrap', wordBreak: 'break-word' }}>
                {task.error_message}
              </pre>
            </Card>
          </Col>
        )}
      </Row>
    </div>
  );
};

export default TrainingDetailPage;
