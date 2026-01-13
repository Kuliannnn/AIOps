/** 训练任务管理页面 */
import React, { useState, useEffect } from 'react';
import { Table, Button, Space, message, Card, Tag, Modal, Form, Input, Select, InputNumber, Drawer, Descriptions, Statistic, Progress, Row, Col, Spin } from 'antd';
import { PlusOutlined, ReloadOutlined, CloseOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { trainingService } from '../../services/trainingService';
import { datasetService } from '../../services/datasetService';
import { ModelService } from '../../services/modelService';
import type { TrainingTaskForm } from '../../types/training';

const { TextArea } = Input;

interface Dataset {
  id: number;
  dataset_name: string;
  dataset_type: number;
  file_path?: string;
  description?: string;
}

interface Model {
  id: number;
  model_name: string;
  model_type: number;
  model_version: string;
  description?: string;
}

interface TrainingTask {
  id: number;
  task_name: string;
  model_id: number;
  training_status: number;
  algorithm: string;
  training_progress?: number;
  created_at: string;
}

interface TrainingDetail extends TrainingTask {
  model_name?: string;
  dataset_name?: string;
  model_file_path?: string;
  dataset_file_path?: string;
  dataset_size?: number;
  framework?: string;
  device_type?: string;
  data_format?: string;
  epochs?: number;
  batch_size?: number;
  learning_rate?: number;
  hyperparameters?: any;
  start_time?: string;
  end_time?: string;
  final_loss?: number;
  accuracy?: number;
  loss_curve?: any;
  error_message?: string;
}

const TrainingPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [tasks, setTasks] = useState<TrainingTask[]>([]);
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [models, setModels] = useState<Model[]>([]);
  const [datasetsLoading, setDatasetsLoading] = useState(false);
  const [modelsLoading, setModelsLoading] = useState(false);
  const [detailDrawerVisible, setDetailDrawerVisible] = useState(false);
  const [selectedTask, setSelectedTask] = useState<TrainingDetail | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [form] = Form.useForm();

  const loadTasks = async () => {
    try {
      setLoading(true);
      const data = await trainingService.list();
      setTasks(data.items || []);
    } catch {
      message.error('加载训练任务失败');
    } finally {
      setLoading(false);
    }
  };

  // 自动刷新训练中的任务状态
  useEffect(() => {
    const interval = setInterval(() => {
      // 检查是否有训练中的任务
      const hasRunningTasks = tasks.some(task => task.training_status === 2);
      if (hasRunningTasks) {
        loadTasks();
      }
    }, 3000); // 每3秒刷新一次

    return () => clearInterval(interval);
  }, [tasks]);

  const loadDatasets = async () => {
    try {
      setDatasetsLoading(true);
      const data = await datasetService.list();
      setDatasets(data.items || []);
    } catch {
      message.error('加载数据集列表失败');
    } finally {
      setDatasetsLoading(false);
    }
  };

  const loadModels = async () => {
    try {
      setModelsLoading(true);
      const data = await ModelService.getList();
      setModels(data.items || []);
    } catch {
      message.error('加载模型列表失败');
    } finally {
      setModelsLoading(false);
    }
  };

  useEffect(() => {
    loadTasks();
  }, []);

  useEffect(() => {
    if (isModalVisible) {
      loadDatasets();
      loadModels();
    }
  }, [isModalVisible]);

  const handleCreateTask = async (values: any) => {
    try {
      // 转换表单数据为API格式
      const requestData = {
        task_name: values.task_name,
        model_id: values.model_id,
        dataset_id: values.dataset_id,
        algorithm: values.algorithm,
        hyperparameters: {
          epochs: values.epochs,
          batch_size: values.batch_size,
          learning_rate: values.learning_rate || 0.001
        },
        estimated_duration: 120,
        remark: values.remark
      };

      await trainingService.create(requestData);
      message.success('训练任务创建成功');
      setIsModalVisible(false);
      form.resetFields();
      loadTasks();
    } catch {
      message.error('创建训练任务失败');
    }
  };

  const handleStartTraining = async (taskId: number) => {
    try {
      await trainingService.start(taskId);
      message.success('训练任务已启动，状态将自动更新');
      // 立即刷新以显示新状态
      await loadTasks();
    } catch (error: any) {
      message.error(`启动训练失败: ${error.message || '未知错误'}`);
    }
  };

  const handleStopTraining = async (taskId: number) => {
    try {
      await trainingService.stop(taskId);
      message.success('训练任务已停止');
      loadTasks();
    } catch {
      message.error('停止训练失败');
    }
  };

  const handleViewDetails = async (taskId: number) => {
    try {
      setDetailLoading(true);
      setDetailDrawerVisible(true);
      const data = await trainingService.get(taskId);
      setSelectedTask(data);
    } catch (error) {
      message.error('加载任务详情失败');
      setDetailDrawerVisible(false);
    } finally {
      setDetailLoading(false);
    }
  };

  const handleCloseDrawer = () => {
    setDetailDrawerVisible(false);
    setSelectedTask(null);
  };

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
      'prompt': 'Prompt Tuning',
      'ia3': 'IA³',
      'boft': 'BOFT',
      'multi': '混合训练',
      'freeze': '冻结特征'
    };
    return map[algorithm] || algorithm;
  };

  const handleDeleteTask = async (taskId: number, taskName: string) => {
    Modal.confirm({
      title: '确认删除',
      content: `确定要删除训练任务"${taskName}"吗？`,
      okText: '确定',
      cancelText: '取消',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await trainingService.delete(taskId);
          message.success('训练任务已删除');
          loadTasks();
        } catch {
          message.error('删除任务失败');
        }
      },
    });
  };

  const columns: ColumnsType<TrainingTask> = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 80 },
    { title: '任务名称', dataIndex: 'task_name', key: 'task_name' },
    { title: '模型ID', dataIndex: 'model_id', key: 'model_id', width: 100 },
    {
      title: '算法',
      dataIndex: 'algorithm',
      key: 'algorithm',
      width: 100,
      render: (alg: string) => {
        const algMap: Record<string, string> = {
          full: '全量微调',
          lora: 'LoRA',
          qlora: 'QLoRA',
          adapter: 'Adapter',
          prefix: 'Prefix Tuning',
          prompt: 'Prompt Tuning',
          adalora: 'AdaLoRA',
          ia3: 'IA³',
          boft: 'BOFT',
          multi: '混合训练',
          freeze: '冻结特征'
        };
        return <Tag>{algMap[alg] || alg}</Tag>;
      },
    },
    {
      title: '状态',
      dataIndex: 'training_status',
      key: 'training_status',
      width: 100,
      render: (status: number) => {
        const statusMap = { 1: '待训练', 2: '训练中', 3: '已完成', 4: '失败', 5: '已取消' };
        const colorMap = { 1: 'default', 2: 'processing', 3: 'success', 4: 'error', 5: 'warning' };
        return <Tag color={colorMap[status as keyof typeof colorMap]}>{statusMap[status as keyof typeof statusMap]}</Tag>;
      },
    },
    {
      title: '进度',
      dataIndex: 'training_progress',
      key: 'training_progress',
      width: 100,
      render: (progress?: number) => progress !== undefined && progress !== null ? `${progress.toFixed(1)}%` : '-',
    },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 180 },
    {
      title: '操作',
      key: 'action',
      width: 200,
      render: (_, record) => (
        <Space>
          {record.training_status === 1 && (
            <Button size="small" type="primary" onClick={() => handleStartTraining(record.id)}>
              开始训练
            </Button>
          )}
          {record.training_status === 2 && (
            <Button size="small" danger onClick={() => handleStopTraining(record.id)}>
              停止训练
            </Button>
          )}
          <Button size="small" onClick={() => handleViewDetails(record.id)}>
            查看详情
          </Button>
          <Button size="small" danger onClick={() => handleDeleteTask(record.id, record.task_name)}>
            删除
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Card
        title="⚡ 训练任务管理"
        extra={
          <Space>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => setIsModalVisible(true)}>
              新建训练任务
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
          pagination={{ pageSize: 20, showSizeChanger: true, showTotal: (t) => `共 ${t} 条` }}
        />
      </Card>

      <Modal
        title="新建训练任务"
        open={isModalVisible}
        onCancel={() => { setIsModalVisible(false); form.resetFields(); }}
        onOk={() => { form.validateFields().then((values) => { handleCreateTask(values); }); }}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{ algorithm: 'lora', epochs: 3, batch_size: 8, learning_rate: 0.001 }}
        >
          <Form.Item label="任务名称" name="task_name" rules={[{ required: true, message: '请输入任务名称' }]}>
            <Input placeholder="请输入任务名称" />
          </Form.Item>

          <Form.Item label="选择基础模型" name="model_id" rules={[{ required: true, message: '请选择模型' }]}>
            <Select
              placeholder="请选择已注册的模型"
              loading={modelsLoading}
              showSearch
              optionFilterProp="children"
            >
              {models.map((model) => (
                <Select.Option key={model.id} value={model.id}>
                  {model.model_name} (v{model.model_version}) {model.description ? `- ${model.description}` : ''}
                </Select.Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item label="选择数据集" name="dataset_id" rules={[{ required: true, message: '请选择数据集' }]}>
            <Select
              placeholder="请选择已上传的数据集"
              loading={datasetsLoading}
              showSearch
              optionFilterProp="children"
            >
              {datasets.map((ds) => (
                <Select.Option key={ds.id} value={ds.id}>
                  {ds.dataset_name} {ds.file_path ? `(${ds.file_path})` : ''}
                </Select.Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item label="训练算法" name="algorithm" rules={[{ required: true }]}>
            <Select placeholder="请选择训练算法">
              <Select.OptGroup label="高效微调 (PEFT)">
                <Select.Option value="lora">LoRA (Low-Rank Adaptation)</Select.Option>
                <Select.Option value="qlora">QLoRA (Quantized LoRA)</Select.Option>
                <Select.Option value="adalora">AdaLoRA (Adaptive LoRA)</Select.Option>
                <Select.Option value="adapter">Adapter Layers</Select.Option>
                <Select.Option value="ia3">IA³ (Infused Adapter)</Select.Option>
                <Select.Option value="boft">BOFT (Block-diagonal Low-rank)</Select.Option>
              </Select.OptGroup>
              <Select.OptGroup label="提示学习">
                <Select.Option value="prefix">Prefix Tuning</Select.Option>
                <Select.Option value="prompt">Prompt Tuning</Select.Option>
              </Select.OptGroup>
              <Select.OptGroup label="全量训练">
                <Select.Option value="full">全量微调 (Full Fine-tuning)</Select.Option>
                <Select.Option value="freeze">冻结特征 (Feature Freezing)</Select.Option>
                <Select.Option value="multi">混合训练 (Hybrid)</Select.Option>
              </Select.OptGroup>
            </Select>
          </Form.Item>

          <Form.Item label="训练轮数 (Epochs)" name="epochs" rules={[{ required: true }]}>
            <InputNumber min={1} max={100} style={{ width: '100%' }} placeholder="建议: 3-10" />
          </Form.Item>

          <Form.Item label="批次大小 (Batch Size)" name="batch_size" rules={[{ required: true }]}>
            <InputNumber min={1} max={128} style={{ width: '100%' }} placeholder="建议: 4-16" />
          </Form.Item>

          <Form.Item label="学习率 (Learning Rate)" name="learning_rate" rules={[{ required: true }]}>
            <InputNumber min={0.0001} max={0.1} step={0.0001} style={{ width: '100%' }} placeholder="建议: 0.0001-0.001" />
          </Form.Item>

          <Form.Item label="备注" name="remark">
            <TextArea rows={3} placeholder="请输入备注信息（可选）" />
          </Form.Item>
        </Form>
      </Modal>

      {/* 详情抽屉 */}
      <Drawer
        title={
          <Space>
            <span>训练任务详情</span>
            {selectedTask && (
              <Tag color={getStatusMap(selectedTask.training_status).color}>
                {getStatusMap(selectedTask.training_status).text}
              </Tag>
            )}
          </Space>
        }
        placement="right"
        width={720}
        open={detailDrawerVisible}
        onClose={handleCloseDrawer}
        closeIcon={<CloseOutlined />}
      >
        {detailLoading ? (
          <div style={{ textAlign: 'center', padding: '50px' }}>
            <Spin size="large" tip="加载中..." />
          </div>
        ) : selectedTask ? (
          <div>
            {/* 任务基本信息 */}
            <Card title="任务信息" size="small" style={{ marginBottom: 16 }}>
              <Descriptions column={1} size="small">
                <Descriptions.Item label="任务名称">{selectedTask.task_name}</Descriptions.Item>
                <Descriptions.Item label="任务ID">{selectedTask.id}</Descriptions.Item>
                <Descriptions.Item label="创建时间">{selectedTask.created_at}</Descriptions.Item>
                <Descriptions.Item label="算法">
                  <Tag>{getAlgorithmName(selectedTask.algorithm || '')}</Tag>
                </Descriptions.Item>
                <Descriptions.Item label="框架">
                  <Tag>{selectedTask.framework || 'PyTorch'}</Tag>
                </Descriptions.Item>
                <Descriptions.Item label="设备类型">
                  <Tag>{selectedTask.device_type?.toUpperCase() || 'GPU'}</Tag>
                </Descriptions.Item>
              </Descriptions>
            </Card>

            {/* 模型信息 */}
            <Card title="模型信息" size="small" style={{ marginBottom: 16 }}>
              <Descriptions column={1} size="small">
                <Descriptions.Item label="模型ID">{selectedTask.model_id}</Descriptions.Item>
                <Descriptions.Item label="模型名称">{selectedTask.model_name || '-'}</Descriptions.Item>
                <Descriptions.Item label="模型路径">
                  {selectedTask.model_file_path ? (
                    <span style={{ fontSize: 12, fontFamily: 'monospace' }}>
                      {selectedTask.model_file_path.split('/').slice(-3).join('/')}
                    </span>
                  ) : '-'}
                </Descriptions.Item>
              </Descriptions>
            </Card>

            {/* 数据集信息 */}
            <Card title="数据集信息" size="small" style={{ marginBottom: 16 }}>
              <Descriptions column={1} size="small">
                <Descriptions.Item label="数据集ID">{selectedTask.dataset_id}</Descriptions.Item>
                <Descriptions.Item label="数据集名称">{selectedTask.dataset_name || '-'}</Descriptions.Item>
                <Descriptions.Item label="数据格式">
                  <Tag>{selectedTask.data_format || 'jsonl'}</Tag>
                </Descriptions.Item>
                <Descriptions.Item label="数据集路径">
                  {selectedTask.dataset_file_path ? (
                    <span style={{ fontSize: 12, fontFamily: 'monospace' }}>
                      {selectedTask.dataset_file_path.split('/').slice(-2).join('/')}
                    </span>
                  ) : '-'}
                </Descriptions.Item>
              </Descriptions>
            </Card>

            {/* 训练参数 */}
            <Card title="训练参数" size="small" style={{ marginBottom: 16 }}>
              <Row gutter={16}>
                <Col span={8}>
                  <Statistic
                    title="训练轮数"
                    value={selectedTask.epochs || (selectedTask.hyperparameters as any)?.epochs || 0}
                    suffix="epochs"
                  />
                </Col>
                <Col span={8}>
                  <Statistic
                    title="批次大小"
                    value={selectedTask.batch_size || (selectedTask.hyperparameters as any)?.batch_size || 0}
                  />
                </Col>
                <Col span={8}>
                  <Statistic
                    title="学习率"
                    value={selectedTask.learning_rate || (selectedTask.hyperparameters as any)?.learning_rate || 0}
                    precision={4}
                    prefix="lr="
                  />
                </Col>
              </Row>
            </Card>

            {/* 训练进度 */}
            <Card title="训练进度" size="small" style={{ marginBottom: 16 }}>
              <Space direction="vertical" style={{ width: '100%' }} size="middle">
                <div>
                  <div style={{ marginBottom: 8, display: 'flex', justifyContent: 'space-between' }}>
                    <span>总体进度</span>
                    <span>{selectedTask.training_progress?.toFixed(1) || 0}%</span>
                  </div>
                  <Progress
                    percent={selectedTask.training_progress || 0}
                    status={selectedTask.training_status === 4 ? 'exception' : selectedTask.training_status === 3 ? 'success' : 'active'}
                  />
                </div>
                {selectedTask.start_time && (
                  <div style={{ fontSize: 12, color: '#666' }}>
                    <div>开始时间: {selectedTask.start_time}</div>
                    {selectedTask.end_time && <div>结束时间: {selectedTask.end_time}</div>}
                    {selectedTask.start_time && selectedTask.end_time && (
                      <div>
                        耗时: {new Date(selectedTask.end_time).getTime() - new Date(selectedTask.start_time).getTime()}ms
                      </div>
                    )}
                  </div>
                )}
              </Space>
            </Card>

            {/* 最终指标 */}
            {selectedTask.final_loss && (
              <Card title="训练结果" size="small" style={{ marginBottom: 16 }}>
                <Row gutter={16}>
                  <Col span={12}>
                    <Statistic title="最终损失" value={selectedTask.final_loss} precision={4} />
                  </Col>
                  {selectedTask.accuracy && (
                    <Col span={12}>
                      <Statistic title="准确率" value={selectedTask.accuracy * 100} precision={2} suffix="%" />
                    </Col>
                  )}
                </Row>
              </Card>
            )}

            {/* 错误信息 */}
            {selectedTask.error_message && (
              <Card title="错误信息" size="small" style={{ borderColor: '#ff4d4f', marginBottom: 16 }}>
                <pre style={{ color: '#ff4d4f', whiteSpace: 'pre-wrap', wordBreak: 'break-word' }}>
                  {selectedTask.error_message}
                </pre>
              </Card>
            )}

            {/* 操作按钮 */}
            <Space>
              {selectedTask.training_status === 1 && (
                <Button type="primary" onClick={() => handleStartTraining(selectedTask.id)}>
                  开始训练
                </Button>
              )}
              {selectedTask.training_status === 2 && (
                <Button danger onClick={() => handleStopTraining(selectedTask.id)}>
                  停止训练
                </Button>
              )}
            </Space>
          </div>
        ) : null}
      </Drawer>
    </div>
  );
};

export default TrainingPage;
