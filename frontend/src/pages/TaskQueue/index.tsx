/**
 * 任务队列管理页面
 */
import React, { useState, useEffect } from 'react';
import {
  Card,
  Row,
  Col,
  Statistic,
  Table,
  Tag,
  Button,
  message,
  Typography,
  Spin,
  Tabs,
  Space,
  Popconfirm,
  Select
} from 'antd';
import {
  ClockCircleOutlined,
  SyncOutlined,
  PlayCircleOutlined,
  CheckCircleOutlined,
  StopOutlined,
  DeleteOutlined,
  ThunderboltOutlined
} from '@ant-design/icons';
import TaskQueueService, { TaskQueueItem, QueueStatus } from '../../services/taskQueueService';

const { Title, Text } = Typography;
const { TabPane } = Tabs;

/**
 * 任务队列管理页面组件
 */
const TaskQueuePage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [tasks, setTasks] = useState<TaskQueueItem[]>([]);
  const [queueStatus, setQueueStatus] = useState<QueueStatus | null>(null);
  const [activeTab, setActiveTab] = useState('all');
  const [statusFilter, setStatusFilter] = useState<string | undefined>();

  // 加载数据
  const loadData = async () => {
    setLoading(true);
    try {
      // 加载队列状态
      const status = await TaskQueueService.getQueueStatus();
      setQueueStatus(status);

      // 加载我的任务
      const tasksData = await TaskQueueService.getMyTasks({
        status: statusFilter,
        limit: 100
      });
      setTasks(tasksData);
    } catch (error: unknown) {
      console.error('Error loading task queue data:', error);
      const err = error as { response?: { data?: { detail?: string } } };
      message.error(err.response?.data?.detail || '加载任务队列失败');
    } finally {
      setLoading(false);
    }
  };

  // 刷新数据
  const handleRefresh = () => {
    loadData();
  };

  // 取消任务
  const handleCancelTask = async (taskId: number) => {
    try {
      await TaskQueueService.cancelTask(taskId);
      message.success('任务已取消');
      await loadData();
    } catch (error: unknown) {
      const err = error as { response?: { data?: { detail?: string } } };
      message.error(err.response?.data?.detail || '取消任务失败');
    }
  };

  // 手动触发调度
  const handleSchedule = async () => {
    try {
      await TaskQueueService.triggerSchedule();
      message.success('调度已触发');
      await loadData();
    } catch (error: unknown) {
      const err = error as { response?: { data?: { detail?: string } } };
      message.error(err.response?.data?.detail || '触发调度失败');
    }
  };

  // 初始化加载数据
  useEffect(() => {
    loadData();

    // 每10秒自动刷新
    const interval = setInterval(() => {
      loadData();
    }, 10000);

    return () => clearInterval(interval);
  }, [statusFilter]);

  // 状态标签渲染
  const renderStatusTag = (status: string) => {
    const statusConfig: Record<string, { color: string; text: string; icon?: React.ReactNode }> = {
      pending: { color: 'default', text: '等待中', icon: <ClockCircleOutlined /> },
      scheduled: { color: 'blue', text: '已调度', icon: <SyncOutlined /> },
      running: { color: 'processing', text: '运行中', icon: <PlayCircleOutlined /> },
      completed: { color: 'success', text: '已完成', icon: <CheckCircleOutlined /> },
      failed: { color: 'error', text: '失败', icon: <StopOutlined /> },
      cancelled: { color: 'default', text: '已取消', icon: <StopOutlined /> }
    };

    const config = statusConfig[status] || { color: 'default', text: status };
    return (
      <Tag color={config.color} icon={config.icon}>
        {config.text}
      </Tag>
    );
  };

  // 优先级标签渲染
  const renderPriorityTag = (priority: string) => {
    const priorityConfig: Record<string, { color: string; text: string }> = {
      low: { color: 'default', text: '低' },
      medium: { color: 'blue', text: '中' },
      high: { color: 'orange', text: '高' },
      urgent: { color: 'red', text: '紧急' }
    };

    const config = priorityConfig[priority] || { color: 'default', text: priority };
    return <Tag color={config.color}>{config.text}</Tag>;
  };

  // 任务类型标签渲染
  const renderTaskTypeTag = (taskType: string) => {
    const typeConfig: Record<string, { color: string; text: string }> = {
      training: { color: 'blue', text: '训练' },
      evaluation: { color: 'green', text: '评估' },
      deployment: { color: 'orange', text: '部署' }
    };

    const config = typeConfig[taskType] || { color: 'default', text: taskType };
    return <Tag color={config.color}>{config.text}</Tag>;
  };

  // 表格列定义
  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 80
    },
    {
      title: '任务名称',
      dataIndex: 'task_name',
      key: 'task_name',
      width: 200,
      ellipsis: true
    },
    {
      title: '类型',
      dataIndex: 'task_type',
      key: 'task_type',
      width: 100,
      render: (taskType: string) => renderTaskTypeTag(taskType)
    },
    {
      title: '优先级',
      dataIndex: 'priority',
      key: 'priority',
      width: 100,
      render: (priority: string) => renderPriorityTag(priority)
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 120,
      render: (status: string) => renderStatusTag(status)
    },
    {
      title: '资源需求',
      key: 'resources',
      width: 200,
      render: (_: any, record: TaskQueueItem) => (
        <Space direction="vertical" size="small">
          <Text type="secondary">CPU: {record.required_cpu_cores}核</Text>
          <Text type="secondary">内存: {record.required_memory_gb}GB</Text>
          {record.required_gpu_count > 0 && <Text type="secondary">GPU: {record.required_gpu_count}个</Text>}
        </Space>
      )
    },
    {
      title: '分配节点',
      dataIndex: 'assigned_node_name',
      key: 'assigned_node_name',
      width: 120,
      render: (nodeName: string) => nodeName || <Text type="secondary">未分配</Text>
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 180,
      render: (time: string) => new Date(time).toLocaleString('zh-CN')
    },
    {
      title: '操作',
      key: 'action',
      width: 120,
      fixed: 'right' as const,
      render: (_: any, record: TaskQueueItem) => (
        <Space size="small">
          {['pending', 'scheduled'].includes(record.status) && (
            <Popconfirm
              title="确定要取消这个任务吗？"
              onConfirm={() => handleCancelTask(record.id)}
              okText="确定"
              cancelText="取消"
            >
              <Button type="link" size="small" danger icon={<StopOutlined />}>
                取消
              </Button>
            </Popconfirm>
          )}
          {record.status === 'running' && (
            <Popconfirm
              title="任务正在运行中，确定要取消吗？"
              onConfirm={() => handleCancelTask(record.id)}
              okText="确定"
              cancelText="取消"
            >
              <Button type="link" size="small" danger icon={<StopOutlined />}>
                停止
              </Button>
            </Popconfirm>
          )}
        </Space>
      )
    }
  ];

  // 过滤任务
  const getFilteredTasks = () => {
    if (activeTab === 'all') {
      return tasks;
    }
    return tasks.filter(task => task.status === activeTab);
  };

  return (
    <div>
      <div style={{ marginBottom: 24 }}>
        <Title level={2}>任务队列管理</Title>
        <Text type="secondary">查看和管理训练、评估、部署任务的队列状态</Text>
      </div>

      {/* 队列状态统计 */}
      {queueStatus && (
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={6}>
            <Card>
              <Statistic
                title="等待中"
                value={queueStatus.pending}
                prefix={<ClockCircleOutlined />}
                valueStyle={{ color: '#1890ff' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="已调度"
                value={queueStatus.scheduled}
                prefix={<SyncOutlined />}
                valueStyle={{ color: '#52c41a' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="运行中"
                value={queueStatus.running}
                prefix={<PlayCircleOutlined />}
                valueStyle={{ color: '#faad14' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="总等待数"
                value={queueStatus.total_waiting}
                prefix={<ThunderboltOutlined />}
                valueStyle={{ color: '#f5222d' }}
              />
            </Card>
          </Col>
        </Row>
      )}

      {/* 操作栏 */}
      <Card style={{ marginBottom: 16 }}>
        <Space>
          <Button
            type="primary"
            icon={<PlayCircleOutlined />}
            onClick={handleSchedule}
          >
            手动调度
          </Button>
          <Button
            icon={<SyncOutlined />}
            onClick={handleRefresh}
            loading={loading}
          >
            刷新
          </Button>
          <Select
            placeholder="状态过滤"
            allowClear
            style={{ width: 150 }}
            onChange={(value) => setStatusFilter(value)}
          >
            <Select.Option value="pending">等待中</Select.Option>
            <Select.Option value="scheduled">已调度</Select.Option>
            <Select.Option value="running">运行中</Select.Option>
            <Select.Option value="completed">已完成</Select.Option>
            <Select.Option value="failed">失败</Select.Option>
            <Select.Option value="cancelled">已取消</Select.Option>
          </Select>
        </Space>
      </Card>

      {/* 任务列表 */}
      <Card>
        <Tabs activeKey={activeTab} onChange={setActiveTab}>
          <TabPane tab="全部任务" key="all">
            <Table
              columns={columns}
              dataSource={getFilteredTasks()}
              rowKey="id"
              loading={loading}
              pagination={{ pageSize: 20 }}
              scroll={{ x: 1200 }}
            />
          </TabPane>
          <TabPane tab="等待中" key="pending">
            <Table
              columns={columns}
              dataSource={getFilteredTasks()}
              rowKey="id"
              loading={loading}
              pagination={{ pageSize: 20 }}
              scroll={{ x: 1200 }}
            />
          </TabPane>
          <TabPane tab="已调度" key="scheduled">
            <Table
              columns={columns}
              dataSource={getFilteredTasks()}
              rowKey="id"
              loading={loading}
              pagination={{ pageSize: 20 }}
              scroll={{ x: 1200 }}
            />
          </TabPane>
          <TabPane tab="运行中" key="running">
            <Table
              columns={columns}
              dataSource={getFilteredTasks()}
              rowKey="id"
              loading={loading}
              pagination={{ pageSize: 20 }}
              scroll={{ x: 1200 }}
            />
          </TabPane>
          <TabPane tab="已完成" key="completed">
            <Table
              columns={columns}
              dataSource={getFilteredTasks()}
              rowKey="id"
              loading={loading}
              pagination={{ pageSize: 20 }}
              scroll={{ x: 1200 }}
            />
          </TabPane>
          <TabPane tab="失败" key="failed">
            <Table
              columns={columns}
              dataSource={getFilteredTasks()}
              rowKey="id"
              loading={loading}
              pagination={{ pageSize: 20 }}
              scroll={{ x: 1200 }}
            />
          </TabPane>
        </Tabs>
      </Card>
    </div>
  );
};

export default TaskQueuePage;
