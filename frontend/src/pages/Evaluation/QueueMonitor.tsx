/**
 * 队列监控页面 - 渐进式版本
 */
import React, { useState, useEffect } from 'react';
import {
  Card,
  Button,
  Space,
  Statistic,
  Row,
  Col,
  message,
  Table,
  Tag,
} from 'antd';
import { ReloadOutlined, PlayCircleOutlined, ClockCircleOutlined, SyncOutlined, CheckCircleOutlined, CloseCircleOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { queueService } from '../../services/queueService';

interface QueueStats {
  pending: number;
  scheduled: number;
  running: number;
  total_waiting: number;
}

interface QueueTask {
  id: number;
  task_name: string;
  task_type: string;
  status: string;
  priority: string;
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

const QueueMonitor: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState<QueueStats>({
    pending: 0,
    scheduled: 0,
    running: 0,
    total_waiting: 0,
  });
  const [tasks, setTasks] = useState<QueueTask[]>([]);

  // 状态配置（带防御性检查）
  const statusConfig: Record<string, { icon: React.ReactNode; color: string; text: string }> = {
    pending: { icon: <ClockCircleOutlined />, color: 'default', text: '待处理' },
    scheduled: { icon: <ClockCircleOutlined />, color: 'processing', text: '已调度' },
    running: { icon: <SyncOutlined spin />, color: 'processing', text: '运行中' },
    completed: { icon: <CheckCircleOutlined />, color: 'success', text: '已完成' },
    failed: { icon: <CloseCircleOutlined />, color: 'error', text: '失败' },
    cancelled: { icon: <CloseCircleOutlined />, color: 'default', text: '已取消' },
  };

  // 优先级配置
  const priorityConfig: Record<string, { color: string; text: string }> = {
    urgent: { color: 'red', text: '紧急' },
    high: { color: 'orange', text: '高' },
    medium: { color: 'blue', text: '中' },
    low: { color: 'green', text: '低' },
  };

  // 加载数据
  const loadData = async () => {
    console.log('开始加载数据...');
    try {
      setLoading(true);
      const statsRes = await queueService.getQueueStats();
      console.log('统计数据:', statsRes);
      setStats(statsRes);

      // 加载任务列表
      const tasksRes = await queueService.getQueueTasks();
      console.log('任务列表:', tasksRes);
      setTasks(tasksRes.items || []);
    } catch (error) {
      console.error('加载失败:', error);
      message.error('加载失败');
    } finally {
      setLoading(false);
    }
  };

  // 初始加载和自动刷新
  useEffect(() => {
    console.log('组件挂载，开始加载数据');
    loadData();

    // 每5秒自动刷新
    const interval = setInterval(() => {
      console.log('自动刷新队列数据');
      loadData();
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  // 表格列定义
  const columns: ColumnsType<QueueTask> = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 80 },
    { title: '任务名称', dataIndex: 'task_name', key: 'task_name', width: 200 },
    { title: '任务类型', dataIndex: 'task_type', key: 'task_type', width: 120 },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 120,
      render: (status: string) => {
        // 防御性检查：如果status不在配置中，显示原始值
        const config = statusConfig[status];
        if (!config) {
          console.warn(`未知的状态值: "${status}"`, status);
          return <Tag>{status || '未知'}</Tag>;
        }
        return <Tag icon={config.icon} color={config.color}>{config.text}</Tag>;
      },
    },
    {
      title: '优先级',
      dataIndex: 'priority',
      key: 'priority',
      width: 100,
      render: (priority: string) => {
        // 防御性检查：如果priority不在配置中，显示原始值
        const config = priorityConfig[priority];
        if (!config) {
          console.warn(`未知的优先级值: "${priority}"`, priority);
          return <Tag>{priority || '未知'}</Tag>;
        }
        return <Tag color={config.color}>{config.text}</Tag>;
      },
    },
    { title: '分配节点', dataIndex: 'assigned_node_name', key: 'assigned_node_name', width: 150 },
    {
      title: '资源需求',
      key: 'resources',
      width: 150,
      render: (_, record) => (
        <span>
          CPU: {record.required_cpu_cores}核 / 内存: {record.required_memory_gb}GB
        </span>
      ),
    },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 180 },
  ];

  return (
    <div style={{ padding: '24px' }}>
      <h1>队列监控</h1>

      {/* 统计卡片 */}
      <Row gutter={16} style={{ marginBottom: '24px' }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="待处理"
              value={stats.pending}
              valueStyle={{ color: '#1890ff' }}
              prefix={<ClockCircleOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="已调度"
              value={stats.scheduled}
              valueStyle={{ color: '#52c41a' }}
              prefix={<ClockCircleOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="运行中"
              value={stats.running}
              valueStyle={{ color: '#faad14' }}
              prefix={<SyncOutlined spin={stats.running > 0} />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="总计"
              value={stats.pending + stats.scheduled + stats.running}
            />
          </Card>
        </Col>
      </Row>

      {/* 任务列表 */}
      <Card
        title="队列任务列表"
        extra={
          <Space>
            <Button
              type="primary"
              icon={<PlayCircleOutlined />}
              onClick={() => message.info('批量评估功能开发中')}
            >
              批量评估
            </Button>
            <Button icon={<ReloadOutlined />} onClick={loadData} loading={loading}>
              刷新
            </Button>
          </Space>
        }
      >
        <Table
          columns={columns}
          dataSource={tasks}
          rowKey="id"
          loading={loading}
          pagination={{ pageSize: 10 }}
          scroll={{ x: 1200 }}
        />
      </Card>
    </div>
  );
};

export default QueueMonitor;
