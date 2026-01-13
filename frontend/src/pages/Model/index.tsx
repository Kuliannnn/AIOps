/** 模型管理页面 */
import React, { useState, useEffect } from 'react';
import { Table, Button, Space, message, Card, Tag, Modal, Form, Input, Select, Switch, Upload, Drawer, Descriptions, Divider } from 'antd';
import { PlusOutlined, ReloadOutlined, UploadOutlined, DownloadOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import type { UploadProps } from 'antd';
import { ModelService } from '../../services/modelService';

const { TextArea } = Input;

interface Model {
  id: number;
  model_name: string;
  model_type: number;
  model_version: string;
  description?: string;
  is_public: boolean;
  is_active: boolean;
  created_at: string;
}

// Form values type for both create and update
type ModelFormValues = {
  model_name: string;
  model_type: number;
  model_version: string;
  description?: string;
  is_public: boolean;
  is_active: boolean;
  remark?: string;
};

const ModelPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [models, setModels] = useState<Model[]>([]);
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [editingModel, setEditingModel] = useState<Model | null>(null);
  const [detailModel, setDetailModel] = useState<Model | null>(null);
  const [isDrawerVisible, setIsDrawerVisible] = useState(false);
  const [form] = Form.useForm();

  const loadModels = async () => {
    try {
      setLoading(true);
      const data = await ModelService.getList();
      setModels(data.items || []);
    } catch {
      message.error('加载模型列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadModels();
  }, []);

  const handleCreateModel = async (values: ModelFormValues) => {
    try {
      if (editingModel) {
        // 编辑模式
        await ModelService.update(editingModel.id, values);
        message.success('模型更新成功');
      } else {
        // 新建模式
        await ModelService.create(values);
        message.success('模型创建成功');
      }
      setIsModalVisible(false);
      setEditingModel(null);
      form.resetFields();
      loadModels();
    } catch {
      message.error(editingModel ? '更新模型失败' : '创建模型失败');
    }
  };

  const handleEditModel = (record: Model) => {
    setEditingModel(record);
    form.setFieldsValue({
      model_name: record.model_name,
      model_type: record.model_type,
      model_version: record.model_version,
      description: record.description,
      is_public: record.is_public,
      is_active: record.is_active,
    });
    setIsModalVisible(true);
  };

  const handleDeleteModel = async (id: number) => {
    Modal.confirm({
      title: '确认删除',
      content: '确定要删除这个模型吗？',
      onOk: async () => {
        try {
          await ModelService.delete(id);
          message.success('删除成功');
          loadModels();
        } catch {
          message.error('删除失败');
        }
      },
    });
  };

  const handleViewDetail = async (record: Model) => {
    try {
      setDetailModel(record);
      setIsDrawerVisible(true);
    } catch {
      message.error('加载模型详情失败');
    }
  };

  const handleUploadFile = async (modelId: number, file: File) => {
    try {
      const allowedTypes = ['.pt', '.pth', '.bin', '.safetensors', '.keras', '.h5'];
      const fileExt = '.' + file.name.split('.').pop();

      if (!allowedTypes.includes(fileExt)) {
        message.error(`不支持的文件格式。支持的格式: ${allowedTypes.join(', ')}`);
        return false;
      }

      const maxSize = 500 * 1024 * 1024; // 500MB
      if (file.size > maxSize) {
        message.error('文件大小超过限制（最大500MB）');
        return false;
      }

      await ModelService.uploadFile(modelId, file);
      message.success('模型文件上传成功');
      loadModels();
      return true;
    } catch (error) {
      message.error('上传失败');
      return false;
    }
  };

  const handleDownloadFile = async (modelId: number, modelName: string) => {
    try {
      const response = await fetch(`/api/v1/models/${modelId}/download`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        }
      });

      if (!response.ok) {
        throw new Error('下载失败');
      }

      // 从Content-Disposition头获取原始文件名
      let filename = `${modelName}.bin`;
      const contentDisposition = response.headers.get('content-disposition');
      if (contentDisposition) {
        const match = contentDisposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/);
        if (match && match[1]) {
          filename = match[1].replace(/['"]/g, '');
        }
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      message.success('下载成功');
    } catch {
      message.error('下载失败');
    }
  };

  const columns: ColumnsType<Model> = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 80,
    },
    {
      title: '模型名称',
      dataIndex: 'model_name',
      key: 'model_name',
      render: (text: string, record: Model) => (
        <a
          onClick={() => handleViewDetail(record)}
          style={{ color: 'var(--primary-color)', cursor: 'pointer' }}
        >
          {text}
        </a>
      ),
    },
    {
      title: '类型',
      dataIndex: 'model_type',
      key: 'model_type',
      width: 120,
      render: (type: number) => {
        const typeMap = { 1: 'GPT', 2: 'BERT', 3: '传统' };
        return <Tag>{typeMap[type as keyof typeof typeMap] || '未知'}</Tag>;
      },
    },
    {
      title: '版本',
      dataIndex: 'model_version',
      key: 'model_version',
      width: 100,
    },
    {
      title: '状态',
      key: 'status',
      width: 120,
      render: (_, record) => (
        <Space>
          {record.is_public ? <Tag color="blue">公开</Tag> : <Tag>私有</Tag>}
          {record.is_active ? <Tag color="green">激活</Tag> : <Tag color="red">未激活</Tag>}
        </Space>
      ),
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 180,
    },
    {
      title: '操作',
      key: 'action',
      width: 280,
      render: (_, record) => (
        <Space size="small">
          <Button size="small" onClick={() => handleEditModel(record)}>编辑</Button>
          <Upload
            showUploadList={false}
            beforeUpload={(file) => handleUploadFile(record.id, file)}
            accept=".pt,.pth,.bin,.safetensors,.keras,.h5"
          >
            <Button size="small" icon={<UploadOutlined />}>上传</Button>
          </Upload>
          <Button
            size="small"
            icon={<DownloadOutlined />}
            onClick={() => handleDownloadFile(record.id, record.model_name)}
          >
            下载
          </Button>
          <Button size="small" danger onClick={() => handleDeleteModel(record.id)}>删除</Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Card
        title="📦 模型管理"
        extra={
          <Space>
            <Button
              type="primary"
              icon={<PlusOutlined />}
              onClick={() => {
                setEditingModel(null);
                form.resetFields();
                setIsModalVisible(true);
              }}
            >
              新建模型
            </Button>
            <Button icon={<ReloadOutlined />} onClick={loadModels}>
              刷新
            </Button>
          </Space>
        }
      >
        <Table
          columns={columns}
          dataSource={models}
          rowKey="id"
          loading={loading}
          pagination={{
            pageSize: 20,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 条`,
          }}
        />
      </Card>

      <Modal
        title={editingModel ? '编辑模型' : '新建模型'}
        open={isModalVisible}
        onCancel={() => {
          setIsModalVisible(false);
          setEditingModel(null);
          form.resetFields();
        }}
        onOk={() => {
          form.validateFields().then((values) => {
            handleCreateModel(values);
          });
        }}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{
            model_type: 1,
            is_public: false,
            is_active: true,
          }}
        >
          <Form.Item
            label="模型名称"
            name="model_name"
            rules={[{ required: true, message: '请输入模型名称' }]}
          >
            <Input placeholder="请输入模型名称" />
          </Form.Item>

          <Form.Item
            label="模型类型"
            name="model_type"
            rules={[{ required: true, message: '请选择模型类型' }]}
          >
            <Select>
              <Select.Option value={1}>GPT大模型</Select.Option>
              <Select.Option value={2}>BERT模型</Select.Option>
              <Select.Option value={3}>传统深度学习</Select.Option>
            </Select>
          </Form.Item>

          <Form.Item
            label="模型版本"
            name="model_version"
            rules={[{ required: true, message: '请输入模型版本' }]}
          >
            <Input placeholder="例如: 1.0.0" />
          </Form.Item>

          <Form.Item
            label="模型描述"
            name="description"
          >
            <TextArea rows={4} placeholder="请输入模型描述" />
          </Form.Item>

          <Form.Item
            label="是否公开"
            name="is_public"
            valuePropName="checked"
          >
            <Switch />
          </Form.Item>

          <Form.Item
            label="是否激活"
            name="is_active"
            valuePropName="checked"
          >
            <Switch />
          </Form.Item>
        </Form>
      </Modal>

      {/* 模型详情抽屉 */}
      <Drawer
        title={
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <span style={{ fontSize: 16, fontWeight: 600 }}>📦 模型详情</span>
          </div>
        }
        placement="right"
        width={720}
        open={isDrawerVisible}
        onClose={() => {
          setIsDrawerVisible(false);
          setDetailModel(null);
        }}
        styles={{
          body: { padding: '24px' },
        }}
      >
        {detailModel && (
          <div>
            <Descriptions
              title="基本信息"
              bordered
              column={2}
              size="middle"
              items={[
                {
                  label: '模型ID',
                  children: <Tag color="blue">{detailModel.id}</Tag>,
                },
                {
                  label: '模型名称',
                  children: <span style={{ fontWeight: 600 }}>{detailModel.model_name}</span>,
                  span: 2,
                },
                {
                  label: '模型类型',
                  children: (
                    <Tag color="processing">
                      {{ 1: 'GPT大模型', 2: 'BERT模型', 3: '传统深度学习' }[detailModel.model_type] || '未知'}
                    </Tag>
                  ),
                },
                {
                  label: '版本',
                  children: <Tag color="purple">{detailModel.model_version}</Tag>,
                },
                {
                  label: '是否公开',
                  children: detailModel.is_public ? <Tag color="green">公开</Tag> : <Tag>私有</Tag>,
                },
                {
                  label: '是否激活',
                  children: detailModel.is_active ? <Tag color="success">激活</Tag> : <Tag color="error">未激活</Tag>,
                },
                {
                  label: '创建时间',
                  children: <span style={{ color: 'var(--text-secondary)' }}>{detailModel.created_at}</span>,
                  span: 2,
                },
              ]}
            />

            {detailModel.description && (
              <>
                <Divider orientation="left" style={{ marginTop: 24, marginBottom: 16 }}>
                  模型描述
                </Divider>
                <div
                  style={{
                    padding: 16,
                    background: 'var(--bg-spotlight)',
                    borderRadius: 8,
                    border: '1px solid var(--border-color)',
                    lineHeight: 1.8,
                  }}
                >
                  {detailModel.description}
                </div>
              </>
            )}

            <Divider orientation="left" style={{ marginTop: 24, marginBottom: 16 }}>
              操作
            </Divider>

            <Space size="middle" style={{ marginTop: 16 }}>
              <Button
                type="primary"
                onClick={() => {
                  setIsDrawerVisible(false);
                  handleEditModel(detailModel);
                }}
              >
                编辑模型
              </Button>
              <Upload
                showUploadList={false}
                beforeUpload={(file) => handleUploadFile(detailModel.id, file)}
                accept=".pt,.pth,.bin,.safetensors,.keras,.h5"
              >
                <Button icon={<UploadOutlined />}>上传模型文件</Button>
              </Upload>
              <Button
                icon={<DownloadOutlined />}
                onClick={() => handleDownloadFile(detailModel.id, detailModel.model_name)}
              >
                下载模型文件
              </Button>
              <Button
                danger
                onClick={() => {
                  setIsDrawerVisible(false);
                  handleDeleteModel(detailModel.id);
                }}
              >
                删除模型
              </Button>
            </Space>
          </div>
        )}
      </Drawer>
    </div>
  );
};

export default ModelPage;
