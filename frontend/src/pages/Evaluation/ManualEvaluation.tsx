/**
 * 手动评估页面
 * 支持手动标注和审核模型预测结果
 */
import React, { useState, useEffect } from 'react';
import {
  Card,
  Table,
  Button,
  Modal,
  Form,
  Input,
  Select,
  Tag,
  Space,
  message,
  Statistic,
  Row,
  Col,
  Progress,
  Tabs,
  Descriptions
} from 'antd';
import {
  PlusOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  SyncOutlined,
  EyeOutlined
} from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { ManualEvaluationService } from '../../services/manualEvaluationService';

interface ManualEvaluationTask {
  id: number;
  evaluation_task_id: number;
  status: number;
  sample_size: number;
  annotated_count: number;
  sampling_method: string;
  assignee_id?: number;
  due_date?: string;
  created_at: string;
  started_at?: string;
  completed_at?: string;
  notes?: string;
  progress?: {
    annotated: number;
    total: number;
    percentage: number;
  };
  metrics?: {
    total: number;
    annotated: number;
    accuracy: number;
    correct: number;
    incorrect: number;
  };
}

interface AnnotationSample {
  id?: number;
  text: string;
  pred_label: string;
  confidence?: number;
  true_label?: string;
  is_correct?: number;
  confidence_score?: number;
  notes?: string;
}

interface AnnotationGuideline {
  id: number;
  name: string;
  description: string;
  labels: Array<{ name: string; description: string }>;
  guidelines?: string;
  examples?: Array<{ text: string; label: string; reason: string }>;
  version: string;
  is_active: number;
  created_at: string;
}

const { TextArea } = Input;
const { Option } = Select;

const ManualEvaluation: React.FC = () => {
  // 状态管理
  const [loading, setLoading] = useState(false);
  const [tasks, setTasks] = useState<ManualEvaluationTask[]>([]);
  const [totalTasks, setTotalTasks] = useState(0);
  const [currentTask, setCurrentTask] = useState<ManualEvaluationTask | null>(null);
  const [samples, setSamples] = useState<AnnotationSample[]>([]);
  const [currentSample, setCurrentSample] = useState<AnnotationSample | null>(null);
  const [guideline, setGuideline] = useState<AnnotationGuideline | null>(null);

  // Modal状态
  const [createModalVisible, setCreateModalVisible] = useState(false);
  const [annotateModalVisible, setAnnotateModalVisible] = useState(false);
  const [guidelineModalVisible, setGuidelineModalVisible] = useState(false);

  // Form实例
  const [createForm] = Form.useForm();
  const [annotateForm] = Form.useForm();

  // 加载任务列表
  const loadTasks = async () => {
    setLoading(true);
    try {
      const result = await ManualEvaluationService.listTasks({
        skip: 0,
        limit: 50
      });
      setTasks(result.items);
      setTotalTasks(result.total);
    } catch (error) {
      message.error('加载任务列表失败');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  // 加载标注指南
  const loadGuideline = async () => {
    try {
      const data = await ManualEvaluationService.getActiveGuideline();
      setGuideline(data);
    } catch (error) {
      console.error('加载标注指南失败:', error);
    }
  };

  // 初始加载
  useEffect(() => {
    loadTasks();
    loadGuideline();
  }, []);

  // 创建手动评估任务
  const handleCreateTask = async (values: any) => {
    try {
      await ManualEvaluationService.createTask({
        evaluation_task_id: values.evaluation_task_id,
        sample_size: values.sample_size || 100,
        sampling_method: values.sampling_method || 'random',
        assignee_id: values.assignee_id,
        due_date: values.due_date,
        notes: values.notes
      });
      message.success('任务创建成功');
      setCreateModalVisible(false);
      createForm.resetFields();
      loadTasks();
    } catch (error: any) {
      message.error(`任务创建失败: ${error.response?.data?.detail || error.message}`);
    }
  };

  // 开始标注任务
  const handleStartAnnotate = async (task: ManualEvaluationTask) => {
    setCurrentTask(task);
    setAnnotateModalVisible(true);

    // 加载待标注样本
    try {
      const sampleData = await ManualEvaluationService.getSamples(task.id, 20);
      setSamples(sampleData);
    } catch (error) {
      message.error('加载样本失败');
      console.error(error);
    }
  };

  // 标注样本
  const handleAnnotateSample = (sample: AnnotationSample) => {
    setCurrentSample(sample);
    annotateForm.setFieldsValue({
      text: sample.text,
      pred_label: sample.pred_label,
      true_label: sample.true_label || '',
      is_correct: sample.is_correct !== undefined ? sample.is_correct.toString() : undefined,
      confidence_score: sample.confidence_score?.toString() || undefined,
      notes: sample.notes || ''
    });
  };

  // 提交标注
  const handleSubmitAnnotation = async (values: any) => {
    if (!currentTask || !currentSample) return;

    try {
      await ManualEvaluationService.submitAnnotation({
        task_id: currentTask.id,
        text: values.text,
        pred_label: values.pred_label,
        true_label: values.true_label,
        model_confidence: currentSample.confidence,
        is_correct: values.is_correct ? parseInt(values.is_correct) : undefined,
        confidence_score: values.confidence_score ? parseInt(values.confidence_score) : undefined,
        notes: values.notes
      });

      message.success('标注提交成功');

      // 重新加载样本
      const sampleData = await ManualEvaluationService.getSamples(currentTask.id, 20);
      setSamples(sampleData);
      setCurrentSample(null);
      annotateForm.resetFields();

      // 刷新任务列表
      loadTasks();
    } catch (error: any) {
      message.error(`标注提交失败: ${error.response?.data?.detail || error.message}`);
    }
  };

  // 查看任务详情
  const handleViewDetail = async (task: ManualEvaluationTask) => {
    setCurrentTask(task);
    setGuidelineModalVisible(true);

    // 加载任务详情和指标
    try {
      const detail = await ManualEvaluationService.getTask(task.id);
      setCurrentTask(detail);
    } catch (error) {
      message.error('加载任务详情失败');
    }
  };

  // 状态映射
  const statusConfig: Record<number, { text: string; color: string; icon: React.ReactNode }> = {
    0: { text: '待处理', color: 'default', icon: <ClockCircleOutlined /> },
    1: { text: '进行中', color: 'processing', icon: <SyncOutlined spin /> },
    2: { text: '已完成', color: 'success', icon: <CheckCircleOutlined /> },
    3: { text: '已取消', color: 'default', icon: <ClockCircleOutlined /> }
  };

  // 表格列定义
  const columns: ColumnsType<ManualEvaluationTask> = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 80 },
    { title: '评估任务ID', dataIndex: 'evaluation_task_id', key: 'evaluation_task_id', width: 120 },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 120,
      render: (status: number) => {
        const config = statusConfig[status];
        return <Tag icon={config.icon} color={config.color}>{config.text}</Tag>;
      }
    },
    { title: '样本数量', dataIndex: 'sample_size', key: 'sample_size', width: 100 },
    {
      title: '进度',
      key: 'progress',
      width: 150,
      render: (_, record) => (
        <Progress
          percent={Math.round((record.annotated_count / record.sample_size) * 100)}
          size="small"
        />
      )
    },
    { title: '采样方法', dataIndex: 'sampling_method', key: 'sampling_method', width: 120 },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 160 },
    {
      title: '操作',
      key: 'action',
      width: 200,
      fixed: 'right',
      render: (_, record) => (
        <Space>
          <Button
            type="primary"
            size="small"
            icon={<EyeOutlined />}
            onClick={() => handleStartAnnotate(record)}
            disabled={record.status === 2 || record.status === 3}
          >
            标注
          </Button>
          <Button
            size="small"
            onClick={() => handleViewDetail(record)}
          >
            详情
          </Button>
        </Space>
      )
    }
  ];

  return (
    <div style={{ padding: '24px' }}>
      <h1>手动评估</h1>

      {/* 统计卡片 */}
      <Row gutter={16} style={{ marginBottom: '24px' }}>
        <Col span={6}>
          <Card>
            <Statistic title="总任务数" value={totalTasks} />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="进行中"
              value={tasks.filter(t => t.status === 1).length}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="已完成"
              value={tasks.filter(t => t.status === 2).length}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Button
              type="primary"
              icon={<PlusOutlined />}
              onClick={() => setCreateModalVisible(true)}
              block
            >
              创建任务
            </Button>
          </Card>
        </Col>
      </Row>

      {/* 任务列表 */}
      <Card
        title="手动评估任务"
        extra={
          <Space>
            <Button icon={<SyncOutlined />} onClick={loadTasks} loading={loading}>
              刷新
            </Button>
            <Button
              onClick={() => setGuidelineModalVisible(true)}
            >
              查看标注指南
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
        {tasks.length === 0 && !loading && (
          <div style={{ textAlign: 'center', padding: '40px', color: '#999' }}>
            <p>暂无手动评估任务</p>
            <p>请点击上方"创建任务"按钮创建一个新任务</p>
          </div>
        )}
      </Card>

      {/* 创建任务Modal */}
      <Modal
        title="创建手动评估任务"
        open={createModalVisible}
        onCancel={() => setCreateModalVisible(false)}
        onOk={() => createForm.submit()}
        width={600}
      >
        <Form
          form={createForm}
          layout="vertical"
          onFinish={handleCreateTask}
        >
          <Form.Item
            label="评估任务ID"
            name="evaluation_task_id"
            rules={[{ required: true, message: '请输入评估任务ID' }]}
          >
            <Input type="number" placeholder="请输入要手动评估的任务ID" />
          </Form.Item>

          <Form.Item
            label="样本数量"
            name="sample_size"
            initialValue={100}
            rules={[{ required: true, message: '请输入样本数量' }]}
          >
            <Input type="number" placeholder="默认100个样本" />
          </Form.Item>

          <Form.Item
            label="采样方法"
            name="sampling_method"
            initialValue="random"
          >
            <Select>
              <Option value="random">随机采样</Option>
              <Option value="stratified">分层采样</Option>
              <Option value="uncertain">不确定性采样</Option>
            </Select>
          </Form.Item>

          <Form.Item label="备注" name="notes">
            <TextArea rows={3} placeholder="任务备注说明" />
          </Form.Item>
        </Form>
      </Modal>

      {/* 标注Modal */}
      <Modal
        title={`标注任务 - ${currentTask?.id || ''}`}
        open={annotateModalVisible}
        onCancel={() => {
          setAnnotateModalVisible(false);
          setCurrentTask(null);
          setCurrentSample(null);
          setSamples([]);
        }}
        footer={null}
        width={900}
      >
        <Row gutter={16}>
          {/* 样本列表 */}
          <Col span={10}>
            <Card title="待标注样本" size="small" style={{ height: '500px', overflow: 'auto' }}>
              <Table
                dataSource={samples}
                rowKey={(record) => record.id || record.text}
                size="small"
                pagination={false}
                columns={[
                  { title: '原文', dataIndex: 'text', key: 'text', ellipsis: true },
                  { title: '预测', dataIndex: 'pred_label', key: 'pred_label', width: 80 },
                  {
                    title: '操作',
                    key: 'action',
                    width: 80,
                    render: (_, record) => (
                      <Button
                        type="primary"
                        size="small"
                        onClick={() => handleAnnotateSample(record)}
                      >
                        标注
                      </Button>
                    )
                  }
                ]}
              />
            </Card>
          </Col>

          {/* 标注表单 */}
          <Col span={14}>
            <Card title="样本标注" size="small">
              {currentSample ? (
                <Form
                  form={annotateForm}
                  layout="vertical"
                  onFinish={handleSubmitAnnotation}
                >
                  <Form.Item label="原文" name="text">
                    <TextArea rows={3} disabled />
                  </Form.Item>

                  <Form.Item label="预测标签" name="pred_label">
                    <Input disabled />
                  </Form.Item>

                  {guideline?.labels && (
                    <Form.Item
                      label="真实标签"
                      name="true_label"
                      rules={[{ required: true, message: '请选择真实标签' }]}
                    >
                      <Select placeholder="请选择真实标签">
                        {guideline.labels.map(label => (
                          <Option key={label.name} value={label.name}>
                            {label.name} - {label.description}
                          </Option>
                        ))}
                      </Select>
                    </Form.Item>
                  )}

                  <Form.Item label="预测是否正确" name="is_correct">
                    <Select placeholder="请选择">
                      <Option value="1">正确</Option>
                      <Option value="0">错误</Option>
                      <Option value="-1">未标注</Option>
                    </Select>
                  </Form.Item>

                  <Form.Item label="置信度" name="confidence_score">
                    <Select placeholder="请选择">
                      <Option value="3">高</Option>
                      <Option value="2">中</Option>
                      <Option value="1">低</Option>
                    </Select>
                  </Form.Item>

                  <Form.Item label="备注" name="notes">
                    <TextArea rows={2} placeholder="标注备注" />
                  </Form.Item>

                  <Form.Item>
                    <Space>
                      <Button type="primary" htmlType="submit">
                        提交标注
                      </Button>
                      <Button onClick={() => setCurrentSample(null)}>
                        取消
                      </Button>
                    </Space>
                  </Form.Item>
                </Form>
              ) : (
                <div style={{ textAlign: 'center', padding: '50px', color: '#999' }}>
                  请从左侧选择样本进行标注
                </div>
              )}
            </Card>
          </Col>
        </Row>
      </Modal>

      {/* 任务详情/标注指南Modal */}
      <Modal
        title={currentTask ? `任务详情 - #${currentTask.id}` : '标注指南'}
        open={guidelineModalVisible}
        onCancel={() => {
          setGuidelineModalVisible(false);
          setCurrentTask(null);
        }}
        footer={null}
        width={800}
      >
        {currentTask && (
          <Tabs
            defaultActiveKey="detail"
            items={[
              {
                key: 'detail',
                label: '任务详情',
                children: (
                  <Descriptions column={2} bordered>
                    <Descriptions.Item label="任务ID">{currentTask.id}</Descriptions.Item>
                    <Descriptions.Item label="评估任务ID">{currentTask.evaluation_task_id}</Descriptions.Item>
                    <Descriptions.Item label="状态">
                      <Tag icon={statusConfig[currentTask.status].icon} color={statusConfig[currentTask.status].color}>
                        {statusConfig[currentTask.status].text}
                      </Tag>
                    </Descriptions.Item>
                    <Descriptions.Item label="样本数量">{currentTask.sample_size}</Descriptions.Item>
                    <Descriptions.Item label="已标注">{currentTask.annotated_count}</Descriptions.Item>
                    <Descriptions.Item label="采样方法">{currentTask.sampling_method}</Descriptions.Item>
                    <Descriptions.Item label="创建时间">{currentTask.created_at}</Descriptions.Item>
                    <Descriptions.Item label="完成时间">{currentTask.completed_at || '-'}</Descriptions.Item>
                    <Descriptions.Item label="备注" span={2}>
                      {currentTask.notes || '-'}
                    </Descriptions.Item>
                  </Descriptions>
                )
              },
              {
                key: 'metrics',
                label: '评估指标',
                children: currentTask.metrics ? (
                  <Row gutter={16}>
                    <Col span={8}>
                      <Statistic
                        title="总样本数"
                        value={currentTask.metrics.total}
                      />
                    </Col>
                    <Col span={8}>
                      <Statistic
                        title="准确率"
                        value={currentTask.metrics.accuracy}
                        precision={4}
                        suffix="%"
                      />
                    </Col>
                    <Col span={8}>
                      <Statistic
                        title="正确数"
                        value={currentTask.metrics.correct}
                        valueStyle={{ color: '#52c41a' }}
                      />
                    </Col>
                  </Row>
                ) : (
                  <div style={{ textAlign: 'center', padding: '30px', color: '#999' }}>
                    暂无指标数据
                  </div>
                )
              },
              {
                key: 'guideline',
                label: '标注指南',
                children: guideline ? (
                  <div>
                    <Descriptions column={1} bordered>
                      <Descriptions.Item label="指南名称">{guideline.name}</Descriptions.Item>
                      <Descriptions.Item label="描述">{guideline.description}</Descriptions.Item>
                      <Descriptions.Item label="版本">{guideline.version}</Descriptions.Item>
                    </Descriptions>

                    <div style={{ marginTop: '16px' }}>
                      <h4>标签定义</h4>
                      <ul>
                        {guideline.labels.map((label, index) => (
                          <li key={index}>
                            <strong>{label.name}</strong>: {label.description}
                          </li>
                        ))}
                      </ul>
                    </div>

                    {guideline.guidelines && (
                      <div style={{ marginTop: '16px' }}>
                        <h4>标注规则</h4>
                        <pre style={{ whiteSpace: 'pre-wrap', background: '#f5f5f5', padding: '10px' }}>
                          {guideline.guidelines}
                        </pre>
                      </div>
                    )}

                    {guideline.examples && guideline.examples.length > 0 && (
                      <div style={{ marginTop: '16px' }}>
                        <h4>标注示例</h4>
                        {guideline.examples.map((example, index) => (
                          <Card key={index} size="small" style={{ marginBottom: '8px' }}>
                            <p><strong>文本:</strong> {example.text}</p>
                            <p><strong>标签:</strong> <Tag>{example.label}</Tag></p>
                            <p><strong>理由:</strong> {example.reason}</p>
                          </Card>
                        ))}
                      </div>
                    )}
                  </div>
                ) : (
                  <div style={{ textAlign: 'center', padding: '30px', color: '#999' }}>
                    暂无标注指南
                  </div>
                )
              }
            ]}
          />
        )}
      </Modal>
    </div>
  );
};

export default ManualEvaluation;
