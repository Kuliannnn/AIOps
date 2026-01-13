/** 部署表单组件 */
import React, { useEffect } from 'react';
import { Form, Input, InputNumber, Select, Button, Space, Row, Col, message } from 'antd';
import type { DeploymentTask, DeploymentTaskForm } from '@/types/deployment';
import { deploymentService } from '@/services/deploymentService';

const { Option } = Select;

interface DeploymentFormProps {
  record?: DeploymentTask | null;
  onSubmit: () => void;
  onCancel: () => void;
}

const DeploymentForm: React.FC<DeploymentFormProps> = ({ record, onSubmit, onCancel }) => {
  const [form] = Form.useForm();
  const [loading, setLoading] = React.useState(false);

  useEffect(() => {
    if (record) {
      form.setFieldsValue({
        deployment_name: record.deployment_name,
        model_id: record.model_id,
        replica_count: record.replica_count,
        gpu_config: record.gpu_config,
        cpu_limit: record.cpu_limit,
        memory_limit: record.memory_limit,
        deployment_strategy: record.deployment_strategy,
      });
    }
  }, [record, form]);

  const handleSubmit = async (values: DeploymentTaskForm) => {
    setLoading(true);
    try {
      if (record) {
        await deploymentService.update(record.id, values);
        message.success('更新成功');
      } else {
        await deploymentService.create(values);
        message.success('创建成功');
      }
      onSubmit();
    } catch {
      message.error(record ? '更新失败' : '创建失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Form
      form={form}
      layout="vertical"
      onFinish={handleSubmit}
      initialValues={{
        replica_count: 1,
        deployment_strategy: 'rolling',
      }}
    >
      <Row gutter={16}>
        <Col span={12}>
          <Form.Item
            label="部署名称"
            name="deployment_name"
            rules={[{ required: true, message: '请输入部署名称' }]}
          >
            <Input placeholder="请输入部署名称" />
          </Form.Item>
        </Col>
        <Col span={12}>
          <Form.Item
            label="模型ID"
            name="model_id"
            rules={[{ required: true, message: '请输入模型ID' }]}
          >
            <InputNumber style={{ width: '100%' }} placeholder="请输入模型ID" />
          </Form.Item>
        </Col>
      </Row>

      <Row gutter={16}>
        <Col span={8}>
          <Form.Item
            label="副本数"
            name="replica_count"
            rules={[{ required: true, message: '请输入副本数' }]}
          >
            <InputNumber min={1} max={10} style={{ width: '100%' }} />
          </Form.Item>
        </Col>
        <Col span={8}>
          <Form.Item
            label="CPU限制"
            name="cpu_limit"
          >
            <Input placeholder="例如: 2000m" />
          </Form.Item>
        </Col>
        <Col span={8}>
          <Form.Item
            label="内存限制"
            name="memory_limit"
          >
            <Input placeholder="例如: 4Gi" />
          </Form.Item>
        </Col>
      </Row>

      <Row gutter={16}>
        <Col span={12}>
          <Form.Item
            label="部署策略"
            name="deployment_strategy"
          >
            <Select placeholder="请选择部署策略">
              <Option value="rolling">滚动更新</Option>
              <Option value="blue-green">蓝绿部署</Option>
              <Option value="canary">金丝雀发布</Option>
            </Select>
          </Form.Item>
        </Col>
        <Col span={12}>
          <Form.Item
            label="GPU配置"
            name="gpu_config"
          >
            <Input placeholder='例如: {"gpu_type": "T4", "gpu_count": 1}' />
          </Form.Item>
        </Col>
      </Row>

      <Form.Item
        label="备注"
        name="remark"
      >
        <Input.TextArea rows={3} placeholder="请输入备注信息" />
      </Form.Item>

      <Form.Item>
        <Space>
          <Button type="primary" htmlType="submit" loading={loading}>
            {record ? '更新' : '创建'}
          </Button>
          <Button onClick={onCancel}>
            取消
          </Button>
        </Space>
      </Form.Item>
    </Form>
  );
};

export default DeploymentForm;
