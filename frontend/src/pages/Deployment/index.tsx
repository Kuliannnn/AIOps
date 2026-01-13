/** 模型部署管理页面 */
import React, { useState, useEffect } from 'react';
import { Table, Button, Space, message, Card, Tag, Modal, Form, Input, Select, InputNumber } from 'antd';
import { PlusOutlined, ReloadOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { deploymentService } from '../../services/deploymentService';
import type { DeploymentTaskForm } from '../../types/deployment';

interface DeploymentTask {
  id: number;
  deployment_name: string;
  model_id: number;
  deployment_status: number;
  endpoint_url?: string;
  created_at: string;
}

const DeploymentPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [tasks, setTasks] = useState<DeploymentTask[]>([]);
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [form] = Form.useForm();

  const loadTasks = async () => {
    try {
      setLoading(true);
      const data = await deploymentService.list();
      setTasks(data.items || []);
    } catch {
      message.error('加载部署任务失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTasks();
  }, []);

  const handleCreateTask = async (values: DeploymentTaskForm) => {
    try {
      await deploymentService.create(values);
      message.success('部署任务创建成功');
      setIsModalVisible(false);
      form.resetFields();
      loadTasks();
    } catch {
      message.error('创建部署任务失败');
    }
  };

  const handleDeleteTask = async (id: number, deploymentName: string) => {
    Modal.confirm({
      title: '确认删除',
      content: `确定要删除部署任务"${deploymentName}"吗？`,
      okText: '确定',
      cancelText: '取消',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await deploymentService.delete(id);
          message.success('部署任务已删除');
          loadTasks();
        } catch {
          message.error('删除部署任务失败');
        }
      },
    });
  };

  const columns: ColumnsType<DeploymentTask> = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 80 },
    { title: '部署名称', dataIndex: 'deployment_name', key: 'deployment_name' },
    { title: '模型ID', dataIndex: 'model_id', key: 'model_id', width: 100 },
    {
      title: '状态',
      dataIndex: 'deployment_status',
      key: 'deployment_status',
      width: 120,
      render: (status: number) => {
        const statusMap = { 0: '待部署', 1: '部署中', 2: '运行中', 3: '已停止', 4: '失败' };
        const colorMap = { 0: 'default', 1: 'processing', 2: 'success', 3: 'warning', 4: 'error' };
        return <Tag color={colorMap[status as keyof typeof colorMap]}>{statusMap[status as keyof typeof statusMap]}</Tag>;
      },
    },
    {
      title: '端点',
      dataIndex: 'endpoint_url',
      key: 'endpoint_url',
      render: (url?: string) => url ? <a href={url} target="_blank">{url}</a> : '-',
    },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 180 },
    {
      title: '操作',
      key: 'action',
      width: 200,
      render: (_, record) => (
        <Space>
          <Button size="small">查看</Button>
          <Button size="small">停止</Button>
          <Button size="small" danger onClick={() => handleDeleteTask(record.id, record.deployment_name)}>删除</Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Card
        title="🚀 模型部署"
        extra={
          <Space>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => setIsModalVisible(true)}>
              新建部署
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
        title="新建部署"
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
        <Form form={form} layout="vertical" initialValues={{ replica_count: 1 }}>
          <Form.Item label="部署名称" name="deployment_name" rules={[{ required: true }]}>
            <Input placeholder="请输入部署名称" />
          </Form.Item>
          <Form.Item label="模型ID" name="model_id" rules={[{ required: true, message: '请输入模型ID' }]}>
            <InputNumber style={{ width: '100%' }} placeholder="请输入模型ID" />
          </Form.Item>
          <Form.Item label="副本数量" name="replica_count" rules={[{ required: true, message: '请输入副本数量' }]}>
            <InputNumber min={1} max={10} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item label="部署策略" name="deployment_strategy">
            <Select>
              <Select.Option value="rolling">滚动更新</Select.Option>
              <Select.Option value="blue-green">蓝绿部署</Select.Option>
              <Select.Option value="canary">金丝雀部署</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item label="备注" name="remark">
            <Input.TextArea rows={3} placeholder="请输入备注（可选）" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default DeploymentPage;
