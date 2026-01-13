/**
 * 模型表单组件
 */
import React from 'react';
import { Form, Input, Select, Switch, InputNumber } from 'antd';
import { ModelTypeEnum, ModelTypeLabels, type Model } from '@/types/model';

const { TextArea } = Input;
const { Option } = Select;

interface ModelFormProps {
  mode: 'create' | 'edit';
  initialValues?: Model;
  onSubmit: (values: Partial<Model>) => Promise<void>;
  onCancel: () => void;
}

const ModelForm: React.FC<ModelFormProps> = ({ mode, initialValues, onSubmit, onCancel }) => {
  const [form] = Form.useForm();

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields();
      await onSubmit(values);
    } catch (error) {
      console.error('表单验证失败:', error);
    }
  };

  return (
    <Form
      form={form}
      layout="vertical"
      initialValues={
        mode === 'edit' && initialValues
          ? {
              ...initialValues,
              is_public: initialValues.is_public,
              is_active: initialValues.is_active
            }
          : {
              model_type: ModelTypeEnum.BERT,
              is_public: false,
              is_active: true
            }
      }
    >
      <Form.Item
        label="模型名称"
        name="model_name"
        rules={[
          { required: true, message: '请输入模型名称' },
          { max: 64, message: '模型名称最多64个字符' }
        ]}
      >
        <Input placeholder="请输入模型名称" />
      </Form.Item>

      <Form.Item
        label="模型类型"
        name="model_type"
        rules={[{ required: true, message: '请选择模型类型' }]}
      >
        <Select placeholder="请选择模型类型">
          {Object.entries(ModelTypeLabels).map(([value, label]) => (
            <Option key={value} value={parseInt(value)}>
              {label}
            </Option>
          ))}
        </Select>
      </Form.Item>

      <Form.Item
        label="模型版本"
        name="model_version"
        rules={[
          { required: true, message: '请输入模型版本' },
          { pattern: /^\d+\.\d+(\.\d+)?$/, message: '版本号格式应为 x.y.z' }
        ]}
      >
        <Input placeholder="例如：1.0.0" />
      </Form.Item>

      <Form.Item label="训练框架" name="framework">
        <Select placeholder="请选择训练框架" allowClear>
          <Option value="pytorch">PyTorch</Option>
          <Option value="tensorflow">TensorFlow</Option>
          <Option value="paddle">PaddlePaddle</Option>
          <Option value="keras">Keras</Option>
        </Select>
      </Form.Item>

      <Form.Item label="任务类型" name="task_type">
        <Input placeholder="例如：text_classification, ner, qa" />
      </Form.Item>

      <Form.Item label="模型描述" name="description">
        <TextArea rows={4} placeholder="请输入模型描述" maxLength={500} showCount />
      </Form.Item>

      <Form.Item label="备注" name="remark">
        <TextArea rows={2} placeholder="请输入备注" maxLength={500} showCount />
      </Form.Item>

      <Form.Item
        label="基础模型ID"
        name="base_model_id"
        tooltip="如果是微调模型，请填写基础模型的ID"
      >
        <InputNumber placeholder="请输入基础模型ID" style={{ width: '100%' }} />
      </Form.Item>

      <Form.Item label="参数量（百万）" name="parameter_count">
        <InputNumber
          placeholder="例如：110（表示110M）"
          style={{ width: '100%' }}
          min={0}
        />
      </Form.Item>

      <Form.Item label="是否公开" name="is_public" valuePropName="checked">
        <Switch checkedChildren="公开" unCheckedChildren="私有" />
      </Form.Item>

      <Form.Item label="是否激活" name="is_active" valuePropName="checked">
        <Switch checkedChildren="激活" unCheckedChildren="未激活" />
      </Form.Item>

      <div className="form-actions" style={{ textAlign: 'right', marginTop: 24 }}>
        <button
          type="button"
          onClick={onCancel}
          style={{ marginRight: 8 }}
          className="ant-btn"
        >
          取消
        </button>
        <button type="button" onClick={handleSubmit} className="ant-btn ant-btn-primary">
          {mode === 'create' ? '创建' : '保存'}
        </button>
      </div>
    </Form>
  );
};

export default ModelForm;
