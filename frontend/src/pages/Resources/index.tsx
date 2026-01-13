/**
 * 资源监控页面
 */
import React, { useState, useEffect } from 'react';
import {
  Card,
  Row,
  Col,
  Statistic,
  Progress,
  Table,
  Tag,
  Button,
  message,
  Typography,
  Spin,
  Alert
} from 'antd';
import {
  CloudServerOutlined,
  DatabaseOutlined,
  HddOutlined,
  ApiOutlined,
  ReloadOutlined,
  CheckCircleOutlined,
  WarningOutlined
} from '@ant-design/icons';
import { ResourceService, ResourceNode, SystemInfo, ResourceQuota } from '../../services/resourceService';

const { Title, Text } = Typography;

/**
 * 资源监控页面组件
 */
const ResourcesPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [systemInfo, setSystemInfo] = useState<SystemInfo | null>(null);
  const [nodes, setNodes] = useState<ResourceNode[]>([]);
  const [quota, setQuota] = useState<ResourceQuota | null>(null);
  const [quotaCheck, setQuotaCheck] = useState<{ exceeded: boolean; warnings: string[] } | null>(null);

  // 加载数据
  const loadData = async (shouldRefreshNodes: boolean = false) => {
    setLoading(true);
    try {
      // 如果需要刷新节点状态(触发告警检测)
      if (shouldRefreshNodes && nodes.length > 0) {
        console.log('Refreshing nodes and checking alerts...');
        for (const node of nodes) {
          try {
            await ResourceService.refreshNode(node.id);
            await ResourceService.heartbeat(node.id);
          } catch (error) {
            console.error(`Failed to refresh node ${node.id}:`, error);
          }
        }
      }

      // 串行加载以便调试
      console.log('Loading system info...');
      const sysInfo = await ResourceService.getSystemInfo();
      console.log('System info loaded:', sysInfo);

      console.log('Loading nodes...');
      const nodesData = await ResourceService.getNodes();
      console.log('Nodes loaded:', nodesData);

      console.log('Loading quota...');
      const quotaData = await ResourceService.getMyQuota();
      console.log('Quota loaded:', quotaData);

      console.log('Checking quota...');
      const quotaCheckData = await ResourceService.checkQuota();
      console.log('Quota check loaded:', quotaCheckData);

      setSystemInfo(sysInfo);
      setNodes(nodesData);
      setQuota(quotaData);
      setQuotaCheck(quotaCheckData);
    } catch (error: unknown) {
      console.error('Error loading resource data:', error);
      const err = error as { response?: { data?: { detail?: string } } };
      message.error(err.response?.data?.detail || '加载资源数据失败');
    } finally {
      setLoading(false);
    }
  };

  // 刷新节点状态
  const refreshNode = async (nodeId: number) => {
    setRefreshing(true);
    try {
      await ResourceService.refreshNode(nodeId);
      await ResourceService.heartbeat(nodeId);
      message.success('节点状态已刷新');
      await loadData(false); // 刷新数据,不需要再次刷新节点
    } catch (error: unknown) {
      const err = error as { response?: { data?: { detail?: string } } };
      message.error(err.response?.data?.detail || '刷新失败');
    } finally {
      setRefreshing(false);
    }
  };

  // 初始加载
  useEffect(() => {
    loadData();
    // 每10秒自动刷新,并触发告警检测
    const interval = setInterval(() => loadData(true), 10000);
    return () => clearInterval(interval);
  }, []);

  // 格式化字节
  const formatBytes = (bytes: number) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
  };

  // 节点表格列
  const nodeColumns = [
    {
      title: '节点名称',
      dataIndex: 'name',
      key: 'name',
      render: (name: string, record: ResourceNode) => (
        <div>
          <div><strong>{name}</strong></div>
          <div style={{ fontSize: 12, color: '#999' }}>{record.hostname}</div>
        </div>
      )
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={status === 'active' ? 'green' : status === 'maintenance' ? 'orange' : 'red'}>
          {status === 'active' ? '运行中' : status === 'maintenance' ? '维护中' : '离线'}
        </Tag>
      )
    },
    {
      title: 'CPU使用率',
      dataIndex: 'cpu_usage_percent',
      key: 'cpu_usage_percent',
      render: (percent: number) => (
        <Progress
          percent={Math.round(percent || 0)}
          size="small"
          status={percent > 80 ? 'exception' : 'active'}
        />
      )
    },
    {
      title: '内存使用率',
      dataIndex: 'memory_usage_percent',
      key: 'memory_usage_percent',
      render: (percent: number) => (
        <Progress
          percent={Math.round(percent || 0)}
          size="small"
          status={percent > 80 ? 'exception' : 'active'}
        />
      )
    },
    {
      title: '磁盘使用率',
      dataIndex: 'disk_usage_percent',
      key: 'disk_usage_percent',
      render: (percent: number) => (
        <Progress
          percent={Math.round(percent || 0)}
          size="small"
          status={percent > 80 ? 'exception' : 'active'}
        />
      )
    },
    {
      title: '系统负载',
      dataIndex: 'load_average',
      key: 'load_average',
      render: (load: number) => load?.toFixed(2) || '-'
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: ResourceNode) => (
        <Button
          size="small"
          icon={<ReloadOutlined />}
          loading={refreshing}
          onClick={() => refreshNode(record.id)}
        >
          刷新
        </Button>
      )
    }
  ];

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '100px 0' }}>
        <Spin size="large" />
        <div style={{ marginTop: 16 }}>加载中...</div>
      </div>
    );
  }

  return (
    <div>
      <div style={{ marginBottom: 24 }}>
        <Title level={2}>🖥️ 资源监控</Title>
        <Text type="secondary">实时监控系统资源和配额使用情况</Text>
      </div>

      {/* 配额警告 */}
      {quotaCheck?.exceeded && (
        <Alert
          message="配额超限警告"
          description={quotaCheck.warnings.join('、')}
          type="error"
          showIcon
          style={{ marginBottom: 24 }}
        />
      )}

      {quotaCheck?.warnings && quotaCheck.warnings.length > 0 && !quotaCheck.exceeded && (
        <Alert
          message="配额使用提醒"
          description={quotaCheck.warnings.join('、')}
          type="warning"
          showIcon
          closable
          style={{ marginBottom: 24 }}
        />
      )}

      {/* 我的配额 */}
      {quota && (
        <Card
          title={
            <span>
              <DatabaseOutlined /> 我的资源配额
            </span>
          }
          style={{ marginBottom: 24 }}
          extra={
            <Tag color={quota.quota_exceeded ? 'red' : 'green'}>
              {quota.quota_exceeded ? '已超限' : '正常'}
            </Tag>
          }
        >
          <Row gutter={16}>
            <Col span={6}>
              <Statistic
                title="CPU配额"
                value={quota.used_cpu_hours}
                suffix={`/ ${quota.max_cpu_hours} 小时`}
                prefix={<ApiOutlined />}
              />
              <Progress
                percent={quota.cpu_usage_percent}
                status={quota.cpu_usage_percent > 90 ? 'exception' : 'active'}
                size="small"
              />
            </Col>
            <Col span={6}>
              <Statistic
                title="内存配额"
                value={quota.used_memory_gb}
                suffix={`/ ${quota.max_memory_gb} GB`}
                prefix={<DatabaseOutlined />}
              />
              <Progress
                percent={quota.memory_usage_percent}
                status={quota.memory_usage_percent > 90 ? 'exception' : 'active'}
                size="small"
              />
            </Col>
            <Col span={6}>
              <Statistic
                title="GPU配额"
                value={quota.used_gpu_hours}
                suffix={`/ ${quota.max_gpu_hours} 小时`}
                prefix={<CloudServerOutlined />}
              />
              <Progress
                percent={quota.gpu_usage_percent}
                status={quota.gpu_usage_percent > 90 ? 'exception' : 'active'}
                size="small"
              />
            </Col>
            <Col span={6}>
              <Statistic
                title="存储配额"
                value={quota.used_storage_gb}
                suffix={`/ ${quota.max_storage_gb} GB`}
                prefix={<HddOutlined />}
              />
              <Progress
                percent={quota.storage_usage_percent}
                status={quota.storage_usage_percent > 90 ? 'exception' : 'active'}
                size="small"
              />
            </Col>
          </Row>
        </Card>
      )}

      {/* 计算节点列表 */}
      <Card
        title={
          <span>
            <CloudServerOutlined /> 计算节点
          </span>
        }
        extra={
          <Button
            icon={<ReloadOutlined />}
            loading={refreshing}
            onClick={async () => {
              setRefreshing(true);
              try {
                // 刷新所有节点并触发告警检测
                for (const node of nodes) {
                  await ResourceService.refreshNode(node.id);
                  await ResourceService.heartbeat(node.id);
                }
                message.success(`已刷新${nodes.length}个节点状态`);
                await loadData(false);
              } catch (error: unknown) {
                const err = error as { response?: { data?: { detail?: string } } };
                message.error(err.response?.data?.detail || '刷新失败');
              } finally {
                setRefreshing(false);
              }
            }}
          >
            刷新状态
          </Button>
        }
      >
        <Table
          columns={nodeColumns}
          dataSource={nodes}
          rowKey="id"
          pagination={false}
        />
      </Card>
    </div>
  );
};

export default ResourcesPage;
