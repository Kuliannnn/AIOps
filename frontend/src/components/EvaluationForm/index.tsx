/** 评估任务表单组件 */
import React, { useEffect } from 'react';
import { Form, Input, Select, Button, Space, Row, Col, message } from 'antd';
import type { EvaluationTask, EvaluationTaskForm } from '@/types/evaluation';
import { evaluationService } from '@/services/evaluationService';

const { Option } = Select;

interface EvaluationFormProps {
  record?: EvaluationTask | null;
  onSubmit: () => void;
  onCancel: () => void;
}

const EvaluationForm: React.FC<EvaluationFormProps> = ({ record, onSubmit, onCancel }) => {
  const [form] = Form.useForm();
  const [loading, setLoading] = React.useState(false);

  useEffect(() => {
    if (record) {
      form.setFieldsValue({
        task_name: record.task_name,
        model_id: record.model_id,
        evaluation_mode: record.evaluation_mode,
        test_dataset_path: record.test_dataset_path,
        remark: record.remark,
      });
    }
  }, [record, form]);

  const handleSubmit = async (values: EvaluationTaskForm) => {
    setLoading(true);
    try {
      if (record) {
        await evaluationService.update(record.id, values);
        message.success('更新成功');
      } else {
        await evaluationService.create(values);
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
        evaluation_mode: 1, // 默认自动化评估
      }}
    >
      <Row gutter={16}>
        <Col span={12}>
          <Form.Item
            label="任务名称"
            name="task_name"
            rules={[{ required: true, message: '请输入任务名称' }]}
          >
            <Input placeholder="请输入任务名称" />
          </Form.Item>
        </Col>
        <Col span={12}>
          <Form.Item
            label="模型ID"
            name="model_id"
            rules={[{ required: true, message: '请输入模型ID' }]}
          >
            <Input placeholder="请输入模型ID" type="number" />
          </Form.Item>
        </Col>
      </Row>

      <Row gutter={16}>
        <Col span={12}>
          <Form.Item
            label="评估模式"
            name="evaluation_mode"
            rules={[{ required: true, message: '请选择评估模式' }]}
          >
            <Select placeholder="请选择评估模式">
              <Option value={1}>自动化评估</Option>
              <Option value={2}>人工评估</Option>
            </Select>
          </Form.Item>
        </Col>
        <Col span={12}>
          <Form.Item
            label="测试数据集路径"
            name="test_dataset_path"
          >
            <Input placeholder="/data/evaluation/test.json" />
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

export default EvaluationForm;
