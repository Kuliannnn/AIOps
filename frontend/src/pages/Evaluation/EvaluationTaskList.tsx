/** 评估任务列表组件 */
import React, { useState, useEffect, useRef } from 'react';
import { Table, Button, Space, message, Card, Tag, Modal, Form, Input, Select } from 'antd';
import { PlusOutlined, ReloadOutlined, PlayCircleOutlined, StopOutlined, EyeOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { evaluationService } from '../../services/evaluationService';
import type { EvaluationTaskForm } from '../../types/evaluation';

const { TextArea } = Input;

interface EvaluationTask {
  id: number;
  task_name: string;
  model_id: number;
  evaluation_mode: number;
  eval_status: number;
  overall_score?: number;
  created_at: string;
}

const EvaluationTaskList: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [tasks, setTasks] = useState<EvaluationTask[]>([]);
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [form] = Form.useForm();
  const intervalRef = useRef<NodeJS.Timeout | null>(null);

  const loadTasks = async () => {
    try {
      setLoading(true);
      const data = await evaluationService.list();
      const newTasks = data.items || [];
      setTasks(newTasks);

      // 检查是否有正在运行的任务
      const hasRunningTasks = newTasks.some(task => task.eval_status === 1);

      if (hasRunningTasks && !intervalRef.current) {
        // 有运行中的任务且没有定时器，启动定时器
        intervalRef.current = setInterval(() => {
          loadTasks();
        }, 3000);
      } else if (!hasRunningTasks && intervalRef.current) {
        // 没有运行中的任务但有定时器，清除定时器
        clearInterval(intervalRef.current);
        intervalRef.current = null;
      }
    } catch {
      message.error('加载评估任务失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTasks();

    // 组件卸载时清除定时器
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, []);

  const handleCreateTask = async (values: EvaluationTaskForm) => {
    try {
      await evaluationService.create(values);
      message.success('评估任务创建成功');
      setIsModalVisible(false);
      form.resetFields();
      loadTasks();
    } catch {
      message.error('创建评估任务失败');
    }
  };

  const handleDeleteTask = async (id: number, taskName: string) => {
    Modal.confirm({
      title: '确认删除',
      content: `确定要删除评估任务"${taskName}"吗？`,
      okText: '确定',
      cancelText: '取消',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await evaluationService.delete(id);
          message.success('删除成功');
          loadTasks();
        } catch {
          message.error('删除失败');
        }
      },
    });
  };

  const handleStartTask = async (id: number, taskName: string) => {
    try {
      await evaluationService.start(id);
      message.success('评估任务已启动');
      loadTasks();
    } catch (err) {
      message.error('启动评估任务失败');
      console.error(err);
    }
  };

  const handleStopTask = async (id: number, taskName: string) => {
    try {
      await evaluationService.stop(id);
      message.success('评估任务已停止');
      loadTasks();
    } catch (err) {
      message.error('停止评估任务失败');
      console.error(err);
    }
  };

  const columns: ColumnsType<EvaluationTask> = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 80 },
    { title: '任务名称', dataIndex: 'task_name', key: 'task_name' },
    { title: '模型ID', dataIndex: 'model_id', key: 'model_id', width: 100 },
    {
      title: '评估模式',
      dataIndex: 'evaluation_mode',
      key: 'evaluation_mode',
      width: 120,
      render: (mode: number) => {
        const modeMap = { 1: '自动', 2: '手动', 3: 'A/B测试' };
        return <Tag>{modeMap[mode as keyof typeof modeMap] || '未知'}</Tag>;
      },
    },
    {
      title: '状态',
      dataIndex: 'eval_status',
      key: 'eval_status',
      width: 100,
      render: (status: number) => {
        const statusMap = { 0: '待开始', 1: '评估中', 2: '已完成', 3: '失败', 4: '已取消' };
        const colorMap = { 0: 'default', 1: 'processing', 2: 'success', 3: 'error', 4: 'default' };
        return <Tag color={colorMap[status as keyof typeof colorMap]}>{statusMap[status as keyof typeof statusMap]}</Tag>;
      },
    },
    {
      title: '总分',
      dataIndex: 'overall_score',
      key: 'overall_score',
      width: 100,
      render: (score?: number) => score ? score.toFixed(2) : '-',
    },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 180 },
    {
      title: '操作',
      key: 'action',
      width: 250,
      fixed: 'right' as const,
      render: (_, record) => (
        <Space size="small">
          <Button size="small" icon={<EyeOutlined />}>查看</Button>
          {record.eval_status === 0 && (
            <Button
              size="small"
              type="primary"
              icon={<PlayCircleOutlined />}
              onClick={() => handleStartTask(record.id, record.task_name)}
            >
              开始评估
            </Button>
          )}
          {record.eval_status === 1 && (
            <Button
              size="small"
              danger
              icon={<StopOutlined />}
              onClick={() => handleStopTask(record.id, record.task_name)}
            >
              停止评估
            </Button>
          )}
          <Button
            size="small"
            danger
            onClick={() => handleDeleteTask(record.id, record.task_name)}
          >
            删除
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Card
        title="📊 评估任务"
        extra={
          <Space>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => setIsModalVisible(true)}>
              新建评估
            </Button>
            <Button icon={<ReloadOutlined />} onClick={loadTasks}>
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
          pagination={{ pageSize: 20 }}
        />
      </Card>

      <Modal
        title="新建评估任务"
        open={isModalVisible}
        onCancel={() => {
          setIsModalVisible(false);
          form.resetFields();
        }}
        onOk={() => {
          form.validateFields().then((values) => {
            handleCreateTask(values);
          });
        }}
        width={600}
      >
        <Form form={form} layout="vertical" initialValues={{ evaluation_mode: 1 }}>
          <Form.Item label="任务名称" name="task_name" rules={[{ required: true, message: '请输入任务名称' }]}>
            <Input placeholder="请输入评估任务名称" />
          </Form.Item>
          <Form.Item label="模型ID" name="model_id" rules={[{ required: true, message: '请输入模型ID' }]}>
            <Input type="number" placeholder="请输入模型ID（例如：5）" />
          </Form.Item>
          <Form.Item label="评估模式" name="evaluation_mode" rules={[{ required: true, message: '请选择评估模式' }]}>
            <Select>
              <Select.Option value={1}>自动评估</Select.Option>
              <Select.Option value={2}>手动评估</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item label="测试数据集路径" name="test_dataset_path">
            <Input placeholder="/data/test.jsonl（可选）" />
          </Form.Item>
          <Form.Item label="备注" name="remark">
            <TextArea rows={3} placeholder="请输入备注信息（可选）" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default EvaluationTaskList;
