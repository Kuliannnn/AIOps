/** 训练任务表单组件 */
import React, { useEffect, useState } from 'react';
import { Form, Input, Select, InputNumber, Button, Space, Row, Col, message, Radio, Switch } from 'antd';
import type { TrainingTask } from '../../types/training';
import { trainingService } from '../../services/trainingService';
import { notebookService, NotebookScript } from '../../services/notebookService';

const { Option } = Select;

interface TrainingFormProps {
  record?: TrainingTask | null;
  onSubmit: () => void;
  onCancel: () => void;
}

const TrainingForm: React.FC<TrainingFormProps> = ({ record, onSubmit, onCancel }) => {
  const [form] = Form.useForm();
  const [loading, setLoading] = React.useState(false);
  const [notebooks, setNotebooks] = useState<NotebookScript[]>([]);
  const [useCustomScript, setUseCustomScript] = useState(false);
  const [loadingNotebooks, setLoadingNotebooks] = useState(false);

  // 加载Notebook脚本列表
  const loadNotebooks = async () => {
    try {
      setLoadingNotebooks(true);
      const data = await notebookService.list();
      setNotebooks(data.items || []);
    } catch (error) {
      console.error('加载脚本列表失败:', error);
    } finally {
      setLoadingNotebooks(false);
    }
  };

  useEffect(() => {
    loadNotebooks();
  }, []);

  useEffect(() => {
    if (record) {
      form.setFieldsValue({
        task_name: record.task_name,
        model_id: record.model_id,
        dataset_id: record.dataset_id,
        model_type: record.model_type,
        framework: record.framework,
        data_format: record.data_format,
        device_type: record.device_type || 'gpu',
        algorithm: record.algorithm,
        epochs: record.epochs,
        batch_size: record.batch_size,
        learning_rate: record.learning_rate,
        use_custom_script: !!record.checkpoint_path,
        custom_script: record.checkpoint_path,
        remark: record.remark,
      });
      setUseCustomScript(!!record.checkpoint_path);
    }
  }, [record, form]);

  const handleSubmit = async (values: any) => {
    setLoading(true);
    try {
      const requestData = {
        ...values,
        hyperparameters: {
          epochs: values.epochs,
          batch_size: values.batch_size,
          learning_rate: values.learning_rate,
        },
        // 如果选择了自定义脚本,将脚本路径保存到checkpoint_path
        checkpoint_path: values.custom_script || undefined
      };

      if (record) {
        await trainingService.update(record.id, requestData);
        message.success('更新成功');
      } else {
        await trainingService.create(requestData);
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
        model_type: 'text_generation',
        framework: 'pytorch',
        data_format: 'jsonl',
        device_type: 'gpu',
        algorithm: 'lora',
        epochs: 3,
        batch_size: 8,
        learning_rate: 0.0001,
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
            label="选择基础模型"
            name="model_id"
            rules={[{ required: true, message: '请选择模型' }]}
          >
            <Select placeholder="请选择已注册的模型">
              <Option value={1}>GPT-2</Option>
              <Option value={2}>BERT</Option>
              <Option value={3}>LLaMA</Option>
            </Select>
          </Form.Item>
        </Col>
      </Row>

      <Row gutter={16}>
        <Col span={12}>
          <Form.Item
            label="选择数据集"
            name="dataset_id"
            rules={[{ required: true, message: '请选择数据集' }]}
          >
            <Select placeholder="请选择已上传的数据集">
              <Option value={1}>医保文本训练集</Option>
              <Option value={2}>医疗问答验证集</Option>
              <Option value={3}>医保政策测试集</Option>
            </Select>
          </Form.Item>
        </Col>
        <Col span={12}>
          <Form.Item
            label="训练算法"
            name="algorithm"
            rules={[{ required: true, message: '请选择训练算法' }]}
          >
            <Select placeholder="请选择训练算法">
              <Option value="full">全量训练 (Full Fine-tuning)</Option>
              <Option value="lora">LoRA (高效微调)</Option>
              <Option value="qlora">QLoRA (量化LoRA)</Option>
            </Select>
          </Form.Item>
        </Col>
      </Row>

      <Row gutter={16}>
        <Col span={8}>
          <Form.Item
            label="模型类型"
            name="model_type"
            rules={[{ required: true, message: '请选择模型类型' }]}
          >
            <Select placeholder="请选择模型类型">
              <Option value="text_generation">文本生成</Option>
              <Option value="text_classification">文本分类</Option>
              <Option value="question_answering">问答系统</Option>
              <Option value="summarization">文本摘要</Option>
              <Option value="translation">机器翻译</Option>
            </Select>
          </Form.Item>
        </Col>
        <Col span={8}>
          <Form.Item
            label="训练框架"
            name="framework"
            rules={[{ required: true, message: '请选择训练框架' }]}
          >
            <Select placeholder="请选择训练框架">
              <Option value="pytorch">PyTorch</Option>
              <Option value="tensorflow">TensorFlow</Option>
              <Option value="keras">Keras</Option>
              <Option value="transformers">Transformers</Option>
            </Select>
          </Form.Item>
        </Col>
        <Col span={8}>
          <Form.Item
            label="数据格式"
            name="data_format"
            rules={[{ required: true, message: '请选择数据格式' }]}
          >
            <Select placeholder="请选择数据格式">
              <Option value="jsonl">JSONL</Option>
              <Option value="json">JSON</Option>
              <Option value="csv">CSV</Option>
              <Option value="txt">TXT</Option>
              <Option value="parquet">Parquet</Option>
            </Select>
          </Form.Item>
        </Col>
      </Row>

      <Row gutter={16}>
        <Col span={24}>
          <Form.Item
            label="训练设备"
            name="device_type"
            rules={[{ required: true, message: '请选择训练设备' }]}
          >
            <Radio.Group>
              <Radio value="gpu">GPU (推荐)</Radio>
              <Radio value="cpu">CPU (较慢)</Radio>
              <Radio value="mps">MPS (Apple Silicon)</Radio>
            </Radio.Group>
          </Form.Item>
        </Col>
      </Row>

      <Row gutter={16}>
        <Col span={24}>
          <Form.Item
            label="使用自定义训练脚本"
            name="use_custom_script"
            valuePropName="checked"
          >
            <Switch
              onChange={(checked) => {
                setUseCustomScript(checked);
                if (!checked) {
                  form.setFieldValue('custom_script', undefined);
                }
              }}
            />
          </Form.Item>
        </Col>
      </Row>

      {useCustomScript && (
        <Row gutter={16}>
          <Col span={24}>
            <Form.Item
              label="选择训练脚本"
              name="custom_script"
              rules={[{ required: true, message: '请选择训练脚本' }]}
            >
              <Select
                placeholder="请选择已上传的Jupyter Notebook训练脚本"
                loading={loadingNotebooks}
                showSearch
                optionFilterProp="children"
              >
                {notebooks.map((nb) => (
                  <Option key={nb.filename} value={nb.path}>
                    <Space>
                      <span>{nb.name}</span>
                      <span style={{ color: '#999' }}>({nb.filename})</span>
                    </Space>
                  </Option>
                ))}
              </Select>
            </Form.Item>
          </Col>
        </Row>
      )}

      <Row gutter={16}>
        <Col span={8}>
          <Form.Item
            label="训练轮数 (Epochs)"
            name="epochs"
            rules={[{ required: true, message: '请输入训练轮数' }]}
          >
            <InputNumber min={1} max={100} style={{ width: '100%' }} />
          </Form.Item>
        </Col>
        <Col span={8}>
          <Form.Item
            label="批次大小 (Batch Size)"
            name="batch_size"
            rules={[{ required: true, message: '请输入批次大小' }]}
          >
            <InputNumber min={1} max={128} style={{ width: '100%' }} />
          </Form.Item>
        </Col>
        <Col span={8}>
          <Form.Item
            label="学习率 (Learning Rate)"
            name="learning_rate"
            rules={[{ required: true, message: '请输入学习率' }]}
          >
            <InputNumber
              min={0.00001}
              max={0.1}
              step={0.00001}
              style={{ width: '100%' }}
            />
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
            {record ? '更新' : '创建训练任务'}
          </Button>
          <Button onClick={onCancel}>
            取消
          </Button>
        </Space>
      </Form.Item>
    </Form>
  );
};

export default TrainingForm;
