/** 数据集管理页面 */
import React, { useState, useEffect } from 'react';
import { Table, Button, Space, message, Card, Tag, Modal, Form, Input, Select, Switch, InputNumber, Upload, Drawer, Descriptions, Tooltip } from 'antd';
import { PlusOutlined, ReloadOutlined, UploadOutlined, DownloadOutlined, EyeOutlined, InfoCircleOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { datasetService } from '../../services/datasetService';

const { TextArea } = Input;

interface Dataset {
  id: number;
  dataset_name: string;
  dataset_type: number;
  data_size: number;
  file_path: string;
  description: string;
  tags: string;
  is_public: number;
  is_active: number;
  created_at: string;
}

const DatasetPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [previewVisible, setPreviewVisible] = useState(false);
  const [previewData, setPreviewData] = useState<any>(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form] = Form.useForm();

  const loadDatasets = async () => {
    try {
      setLoading(true);
      setError(null);
      console.log('[Dataset] 开始加载数据集...');
      const data = await datasetService.list();
      console.log('[Dataset] API返回:', data);
      setDatasets(data.items || []);
      console.log('[Dataset] 数据集已设置, 数量:', (data.items || []).length);
    } catch (error: any) {
      console.error('[Dataset] 加载失败:', error);
      setError(error?.message || '加载数据集失败');
      message.error('加载数据集失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    console.log('[Dataset] 组件已挂载, 开始加载数据');
    loadDatasets();
  }, []);

  // 添加全局错误捕获
  React.useEffect(() => {
    const handleError = (event: ErrorEvent) => {
      console.error('[Dataset] 全局错误:', event.error);
      setError(event.error?.message || '未知错误');
    };

    window.addEventListener('error', handleError);
    return () => window.removeEventListener('error', handleError);
  }, []);

  // 如果有错误,显示错误信息
  if (error) {
    return (
      <div style={{ padding: '50px', textAlign: 'center' }}>
        <h2 style={{ color: 'red' }}>页面加载失败</h2>
        <p>错误信息: {error}</p>
        <Button onClick={() => window.location.reload()}>重新加载</Button>
      </div>
    );
  }

  const handleCreateDataset = async (values: Record<string, unknown>) => {
    try {
      await datasetService.create(values);
      message.success('数据集创建成功');
      setIsModalVisible(false);
      form.resetFields();
      loadDatasets();
    } catch {
      message.error('创建数据集失败');
    }
  };

  const handleDeleteDataset = async (id: number, datasetName: string) => {
    Modal.confirm({
      title: '确认删除',
      content: `确定要删除数据集"${datasetName}"吗？`,
      okText: '确定',
      cancelText: '取消',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await datasetService.delete(id);
          message.success('数据集删除成功');
          loadDatasets();
        } catch {
          message.error('删除数据集失败');
        }
      },
    });
  };

  const handleUploadFile = async (datasetId: number, file: File) => {
    try {
      const allowedTypes = ['.csv', '.json', '.jsonl', '.txt', '.parquet', '.pq'];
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

      const result = await datasetService.uploadFile(datasetId, file);
      message.success(result.message || '数据集文件上传成功');
      loadDatasets();
      return true;
    } catch (error) {
      message.error('上传失败');
      return false;
    }
  };

  const handleDownloadFile = async (datasetId: number, datasetName: string) => {
    try {
      const blob = await datasetService.downloadFile(datasetId);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${datasetName}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      message.success('下载成功');
    } catch {
      message.error('下载失败');
    }
  };

  const handlePreviewFile = async (datasetId: number) => {
    try {
      setPreviewLoading(true);
      setPreviewVisible(true);
      const data = await datasetService.previewFile(datasetId, 100);
      setPreviewData(data);
    } catch {
      message.error('预览失败');
    } finally {
      setPreviewLoading(false);
    }
  };

  const columns: ColumnsType<Dataset> = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 80 },
    {
      title: '数据集名称',
      dataIndex: 'dataset_name',
      key: 'dataset_name',
      width: 200,
    },
    {
      title: '类型',
      dataIndex: 'dataset_type',
      key: 'dataset_type',
      width: 100,
      render: (type: number) => {
        const typeMap = { 1: '训练集', 2: '验证集', 3: '测试集' };
        return <Tag>{typeMap[type as keyof typeof typeMap] || '未知'}</Tag>;
      },
    },
    {
      title: '数据量',
      dataIndex: 'data_size',
      key: 'data_size',
      width: 100,
      render: (size: number | null) => size ? `${size.toLocaleString()}条` : '-',
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description',
      ellipsis: true,
    },
    {
      title: '标签',
      dataIndex: 'tags',
      key: 'tags',
      width: 150,
      render: (tags: string) => {
        if (!tags) return '-';
        return tags.split(',').map((tag, index) => (
          <Tag key={index} style={{ marginBottom: 4 }}>{tag.trim()}</Tag>
        ));
      },
    },
    {
      title: '权限',
      key: 'permission',
      width: 80,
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
          <Upload
            showUploadList={false}
            beforeUpload={(file) => handleUploadFile(record.id, file)}
          >
            <Button size="small" icon={<UploadOutlined />}>上传</Button>
          </Upload>
          <Button
            size="small"
            icon={<DownloadOutlined />}
            onClick={() => handleDownloadFile(record.id, record.dataset_name)}
          >
            下载
          </Button>
          <Button
            size="small"
            icon={<EyeOutlined />}
            onClick={() => handlePreviewFile(record.id)}
          >
            预览
          </Button>
          <Button
            size="small"
            danger
            onClick={() => handleDeleteDataset(record.id, record.dataset_name)}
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
        title="📚 数据集管理"
        extra={
          <Space>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => setIsModalVisible(true)}>
              新建数据集
            </Button>
            <Button icon={<ReloadOutlined />} onClick={loadDatasets}>
              刷新
            </Button>
          </Space>
        }
      >
        <Table
          columns={columns}
          dataSource={datasets}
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
        title="新建数据集"
        open={isModalVisible}
        onCancel={() => {
          setIsModalVisible(false);
          form.resetFields();
        }}
        onOk={() => {
          form.validateFields().then((values) => {
            handleCreateDataset(values);
          });
        }}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{
            dataset_type: 1,
            is_public: false,
            is_active: true,
          }}
        >
          <Form.Item
            label="数据集名称"
            name="dataset_name"
            rules={[
              { required: true, message: '请输入数据集名称' },
              { max: 100, message: '名称不能超过100个字符' }
            ]}
          >
            <Input placeholder="请输入数据集名称（全局唯一）" />
          </Form.Item>

          <Form.Item
            label="数据集类型"
            name="dataset_type"
            rules={[{ required: true, message: '请选择数据集类型' }]}
          >
            <Select>
              <Select.Option value={1}>训练集</Select.Option>
              <Select.Option value={2}>验证集</Select.Option>
              <Select.Option value={3}>测试集</Select.Option>
            </Select>
          </Form.Item>

          <Form.Item
            label="数据量"
            name="data_size"
            extra="可选填。上传文件后会自动计算数据条数，也可手动填写"
          >
            <InputNumber
              style={{ width: '100%' }}
              placeholder="留空，上传文件后自动计算"
              min={1}
              max={100000000}
              formatter={(value) => `${value}`.replace(/\B(?=(\d{3})+(?!\d))/g, ',')}
              parser={(value) => {
                if (!value) return null;
                const parsed = value.replace(/\$\s?|(,*)/g, '');
                const num = parseInt(parsed, 10);
                return isNaN(num) || num < 1 ? null : (num > 100000000 ? 100000000 : num);
              }}
            />
          </Form.Item>

          <Form.Item
            label={
              <Space>
                文件路径
                <Tooltip title="可选填。方式1: 如果文件已在服务器上,填写服务器绝对路径。方式2: 留空或随意填写,使用'上传'按钮从本地上传时会自动更新。">
                  <InfoCircleOutlined style={{ color: '#1890ff' }} />
                </Tooltip>
              </Space>
            }
            name="file_path"
            extra="支持CSV/JSON/JSONL/TXT/Parquet格式,最大500MB。推荐留空,使用'上传'按钮从本地上传文件,系统会自动设置路径。"
          >
            <Input placeholder="留空使用上传功能,或填服务器路径如 /data/dataset.csv" />
          </Form.Item>

          <Form.Item label="描述" name="description">
            <TextArea rows={3} placeholder="请输入数据集描述" />
          </Form.Item>

          <Form.Item label="标签" name="tags">
            <Input placeholder="标签1,标签2,标签3（逗号分隔）" />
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

      <Drawer
        title="数据集预览"
        placement="right"
        width={800}
        open={previewVisible}
        onClose={() => setPreviewVisible(false)}
      >
        {previewLoading ? (
          <div style={{ textAlign: 'center', padding: '50px' }}>加载中...</div>
        ) : previewData ? (
          <div>
            <Descriptions column={2} bordered size="small" style={{ marginBottom: 16 }}>
              <Descriptions.Item label="数据集名称">{previewData.dataset_name}</Descriptions.Item>
              <Descriptions.Item label="版本">{previewData.version}</Descriptions.Item>
              <Descriptions.Item label="文件格式">{previewData.file_format}</Descriptions.Item>
              <Descriptions.Item label="文件大小">
                {previewData.file_size ? `${(previewData.file_size / 1024).toFixed(2)} KB` : '-'}
              </Descriptions.Item>
              <Descriptions.Item label="预览行数">{previewData.total_preview_rows}</Descriptions.Item>
            </Descriptions>

            {previewData.format === 'csv' && previewData.rows && previewData.rows.length > 0 && (
              <div>
                <h4>CSV数据预览</h4>
                <p style={{ color: '#666', marginBottom: 12 }}>列名：{previewData.headers?.join(', ')}</p>
                <Table
                  columns={previewData.headers?.map((h: string) => ({
                    title: h,
                    dataIndex: h,
                    key: h,
                    ellipsis: true
                  }))}
                  dataSource={previewData.rows.map((row: any, index: number) => ({
                    ...row,
                    key: index
                  }))}
                  size="small"
                  pagination={false}
                  scroll={{ x: 'max-content', y: 400 }}
                />
              </div>
            )}

            {previewData.format === 'json' && previewData.type === 'array' && (
              <div>
                <h4>JSON数组预览</h4>
                <p style={{ color: '#666', marginBottom: 12 }}>共 {previewData.total_preview_rows} 条数据</p>
                <pre style={{
                  background: '#f5f5f5',
                  padding: '12px',
                  borderRadius: '4px',
                  maxHeight: '500px',
                  overflow: 'auto',
                  fontSize: '12px',
                  lineHeight: '1.5'
                }}>
                  {JSON.stringify(previewData.rows, null, 2)}
                </pre>
              </div>
            )}

            {previewData.format === 'json' && previewData.type === 'object' && (
              <div>
                <h4>JSON对象预览</h4>
                <pre style={{
                  background: '#f5f5f5',
                  padding: '12px',
                  borderRadius: '4px',
                  maxHeight: '500px',
                  overflow: 'auto',
                  fontSize: '12px',
                  lineHeight: '1.5'
                }}>
                  {JSON.stringify(previewData.data, null, 2)}
                </pre>
              </div>
            )}

            {previewData.format === 'txt' && (
              <div>
                <h4>文本预览</h4>
                <p style={{ color: '#666', marginBottom: 12 }}>共 {previewData.total_preview_rows} 行</p>
                <pre style={{
                  background: '#f5f5f5',
                  padding: '12px',
                  borderRadius: '4px',
                  maxHeight: '500px',
                  overflow: 'auto',
                  fontSize: '12px',
                  lineHeight: '1.5',
                  whiteSpace: 'pre-wrap',
                  wordBreak: 'break-word'
                }}>
                  {previewData.rows?.join('\n')}
                </pre>
              </div>
            )}

            {!previewData.format && (
              <div style={{ textAlign: 'center', padding: '50px', color: '#999' }}>
                不支持的文件格式或无法预览
              </div>
            )}
          </div>
        ) : (
          <div style={{ textAlign: 'center', padding: '50px' }}>无数据</div>
        )}
      </Drawer>
    </div>
  );
};

export default DatasetPage;
