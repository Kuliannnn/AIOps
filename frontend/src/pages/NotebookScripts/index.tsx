/** 训练脚本管理页面 */
import React, { useState, useEffect } from 'react';
import {
  Table,
  Button,
  Space,
  message,
  Card,
  Modal,
  Form,
  Input,
  Upload,
  Tag,
  Drawer,
  Tooltip,
  Popconfirm
} from 'antd';
import {
  PlusOutlined,
  ReloadOutlined,
  DeleteOutlined,
  EyeOutlined,
  UploadOutlined,
  FileTextOutlined
} from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { notebookService, NotebookScript } from '../../services/notebookService';

const { TextArea } = Input;

const NotebookScriptsPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [scripts, setScripts] = useState<NotebookScript[]>([]);
  const [isUploadModalVisible, setIsUploadModalVisible] = useState(false);
  const [previewVisible, setPreviewVisible] = useState(false);
  const [previewData, setPreviewData] = useState<any>(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [form] = Form.useForm();

  const loadScripts = async () => {
    try {
      setLoading(true);
      const data = await notebookService.list();
      setScripts(data.items || []);
    } catch (error: any) {
      message.error(error?.response?.data?.detail || '加载脚本列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadScripts();
  }, []);

  const handleUpload = async (values: any) => {
    console.log('handleUpload called with values:', values);

    // 获取上传的文件对象
    const fileList = values.file;
    if (!fileList || fileList.length === 0) {
      message.error('请选择文件');
      return;
    }

    const file = fileList[0].originFileObj;
    if (!file) {
      message.error('请选择文件');
      return;
    }

    if (!file.name.endsWith('.ipynb')) {
      message.error('只支持.ipynb文件');
      return;
    }

    console.log('开始上传文件:', file.name);

    try {
      setUploading(true);
      await notebookService.upload(file, values.name, values.description);
      message.success('上传成功');
      setIsUploadModalVisible(false);
      form.resetFields();
      loadScripts();
    } catch (error: any) {
      console.error('上传失败:', error);
      message.error(error?.response?.data?.detail || '上传失败');
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (filename: string) => {
    try {
      await notebookService.delete(filename);
      message.success('删除成功');
      loadScripts();
    } catch (error: any) {
      message.error(error?.response?.data?.detail || '删除失败');
    }
  };

  const handlePreview = async (filename: string) => {
    try {
      setPreviewLoading(true);
      setPreviewVisible(true);
      const data = await notebookService.preview(filename);
      setPreviewData(data);
    } catch (error: any) {
      message.error(error?.response?.data?.detail || '预览失败');
    } finally {
      setPreviewLoading(false);
    }
  };

  const formatFileSize = (bytes?: number): string => {
    if (!bytes) return '-';
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
  };

  const formatDate = (timestamp?: number): string => {
    if (!timestamp) return '-';
    return new Date(timestamp * 1000).toLocaleString('zh-CN');
  };

  const columns: ColumnsType<NotebookScript> = [
    {
      title: '脚本名称',
      dataIndex: 'name',
      key: 'name',
      width: 200,
      render: (text, record) => (
        <Space>
          <FileTextOutlined />
          <span>{text}</span>
        </Space>
      )
    },
    {
      title: '文件名',
      dataIndex: 'filename',
      key: 'filename',
      width: 200,
      ellipsis: true
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description',
      ellipsis: true
    },
    {
      title: '单元格数',
      dataIndex: 'cells_count',
      key: 'cells_count',
      width: 100,
      render: (count) => count ?? '-'
    },
    {
      title: '文件大小',
      dataIndex: 'size',
      key: 'size',
      width: 100,
      render: (size) => formatFileSize(size)
    },
    {
      title: '上传时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 180,
      render: (timestamp) => formatDate(timestamp)
    },
    {
      title: '操作',
      key: 'action',
      width: 180,
      render: (_, record) => (
        <Space size="small">
          <Tooltip title="预览">
            <Button
              size="small"
              icon={<EyeOutlined />}
              onClick={() => handlePreview(record.filename)}
            />
          </Tooltip>
          <Popconfirm
            title="确认删除"
            description="确定要删除这个脚本吗?"
            onConfirm={() => handleDelete(record.filename)}
            okText="确定"
            cancelText="取消"
          >
            <Button size="small" danger icon={<DeleteOutlined />} />
          </Popconfirm>
        </Space>
      )
    }
  ];

  return (
    <div>
      <Card
        title="📓 训练脚本管理"
        extra={
          <Space>
            <Button
              type="primary"
              icon={<PlusOutlined />}
              onClick={() => {
                console.log('上传脚本按钮被点击');
                setIsUploadModalVisible(true);
                console.log('Modal visible状态已设置为:', true);
              }}
            >
              上传脚本
            </Button>
            <Button icon={<ReloadOutlined />} onClick={loadScripts}>
              刷新
            </Button>
          </Space>
        }
      >
        <Table
          columns={columns}
          dataSource={scripts}
          rowKey="filename"
          loading={loading}
          pagination={{
            pageSize: 20,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 个脚本`
          }}
        />
      </Card>

      <Modal
        title="上传训练脚本"
        open={isUploadModalVisible}
        onCancel={() => {
          setIsUploadModalVisible(false);
          form.resetFields();
        }}
        footer={null}
        width={600}
        zIndex={1000}
        maskClosable={false}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleUpload}
        >
          <Form.Item
            label="脚本名称"
            name="name"
            rules={[
              { required: true, message: '请输入脚本名称' },
              { max: 100, message: '名称不能超过100个字符' }
            ]}
          >
            <Input placeholder="请输入脚本名称" />
          </Form.Item>

          <Form.Item
            label="脚本文件"
            name="file"
            rules={[{ required: true, message: '请选择脚本文件' }]}
            extra="只支持.ipynb格式的Jupyter Notebook文件"
            valuePropName="fileList"
            getValueFromEvent={(e) => {
              if (Array.isArray(e)) {
                return e;
              }
              return e && e.fileList;
            }}
          >
            <Upload
              maxCount={1}
              accept=".ipynb"
              beforeUpload={() => false}  // 阻止自动上传
            >
              <Button icon={<UploadOutlined />}>选择文件</Button>
            </Upload>
          </Form.Item>

          <Form.Item
            label="描述"
            name="description"
          >
            <TextArea rows={3} placeholder="请输入脚本描述" />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit" loading={uploading}>
                上传
              </Button>
              <Button onClick={() => setIsUploadModalVisible(false)}>
                取消
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>

      <Drawer
        title="脚本预览"
        placement="right"
        width={800}
        open={previewVisible}
        onClose={() => setPreviewVisible(false)}
      >
        {previewLoading ? (
          <div style={{ textAlign: 'center', padding: '50px' }}>加载中...</div>
        ) : previewData ? (
          <div>
            <Card size="small" style={{ marginBottom: 16 }}>
              <p><strong>文件名:</strong> {previewData.filename}</p>
              <p><strong>总单元格数:</strong> {previewData.total_cells}</p>
            </Card>

            <h4>单元格预览 (前10个)</h4>
            <div style={{ background: '#f5f5f5', padding: '12px', borderRadius: '4px' }}>
              {previewData.cells.map((cell: any, index: number) => (
                <div
                  key={index}
                  style={{
                    marginBottom: '12px',
                    padding: '8px',
                    background: cell.cell_type === 'code' ? '#e8f4ff' : '#fff',
                    borderRadius: '4px'
                  }}
                >
                  <Tag color={cell.cell_type === 'code' ? 'blue' : 'green'}>
                    {cell.cell_type === 'code' ? 'Code' : 'Markdown'}
                  </Tag>
                  <pre
                    style={{
                      marginTop: '8px',
                      whiteSpace: 'pre-wrap',
                      wordBreak: 'break-word',
                      fontSize: '12px'
                    }}
                  >
                    {cell.source}
                  </pre>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <div style={{ textAlign: 'center', padding: '50px' }}>无数据</div>
        )}
      </Drawer>
    </div>
  );
};

export default NotebookScriptsPage;
