/**
 * 告警管理页面
 */
import React, { useState, useEffect } from 'react';
import {
  Card,
  Row,
  Col,
  Statistic,
  Table,
  Tag,
  Button,
  message,
  Typography,
  Tabs,
  Alert as AntAlert,
  Space
} from 'antd';
import {
  AlertOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined,
  CloseCircleOutlined,
  ReloadOutlined,
  BellOutlined
} from '@ant-design/icons';
import { AlertService, AlertHistory, AlertRule, AlertStatistics } from '../../services/alertService';

const { Title, Text } = Typography;
const { TabPane } = Tabs;

/**
 * 告警管理页面组件
 */
const AlertsPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [statistics, setStatistics] = useState<AlertStatistics | null>(null);
  const [alertHistory, setAlertHistory] = useState<AlertHistory[]>([]);
  const [alertRules, setAlertRules] = useState<AlertRule[]>([]);

  // 加载统计数据
  const loadStatistics = async () => {
    try {
      const stats = await AlertService.getAlertStatistics(24);
      setStatistics(stats);
    } catch (error: unknown) {
      const err = error as { response?: { data?: { detail?: string } } };
      message.error(err.response?.data?.detail || '加载统计数据失败');
    }
  };

  // 加载告警历史
  const loadAlertHistory = async () => {
    try {
      const result = await AlertService.getAlertHistory({ limit: 50 });
      setAlertHistory(result.alerts);
    } catch (error: unknown) {
      const err = error as { response?: { data?: { detail?: string } } };
      message.error(err.response?.data?.detail || '加载告警历史失败');
    }
  };

  // 加载告警规则
  const loadAlertRules = async () => {
    try {
      const rules = await AlertService.getAlertRules();
      setAlertRules(rules);
    } catch (error: unknown) {
      const err = error as { response?: { data?: { detail?: string } } };
      message.error(err.response?.data?.detail || '加载告警规则失败');
    }
  };

  // 初始加载
  useEffect(() => {
    setLoading(true);
    Promise.all([
      loadStatistics(),
      loadAlertHistory(),
      loadAlertRules()
    ]).finally(() => {
      setLoading(false);
    });

    // 每10秒自动刷新数据
    const interval = setInterval(() => {
      Promise.all([
        loadStatistics(),
        loadAlertHistory(),
        loadAlertRules()
      ]);
    }, 10000);

    return () => clearInterval(interval);
  }, []);

  // 刷新数据
  const refreshData = async () => {
    setLoading(true);
    try {
      await Promise.all([
        loadStatistics(),
        loadAlertHistory(),
        loadAlertRules()
      ]);
      message.success('数据已刷新');
    } catch (error) {
      message.error('刷新失败');
    } finally {
      setLoading(false);
    }
  };

  // 告警历史表格列
  const historyColumns = [
    {
      title: '规则名称',
      dataIndex: 'rule_name',
      key: 'rule_name',
      render: (name: string) => <strong>{name}</strong>
    },
    {
      title: '级别',
      dataIndex: 'severity',
      key: 'severity',
      render: (severity: string) => {
        const color = severity === 'critical' ? 'red' : severity === 'warning' ? 'orange' : 'blue';
        const text = severity === 'critical' ? '严重' : severity === 'warning' ? '警告' : '信息';
        return <Tag color={color}>{text}</Tag>;
      }
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        if (status === 'firing') {
          return <Tag color="red" icon={<ExclamationCircleOutlined />}>触发中</Tag>;
        } else {
          return <Tag color="green" icon={<CheckCircleOutlined />}>已恢复</Tag>;
        }
      }
    },
    {
      title: '当前值',
      dataIndex: 'current_value',
      key: 'current_value',
      render: (value: number) => value !== undefined ? `${value.toFixed(2)}%` : '-'
    },
    {
      title: '阈值',
      dataIndex: 'threshold_value',
      key: 'threshold_value',
      render: (value: number) => value !== undefined ? `${value.toFixed(2)}%` : '-'
    },
    {
      title: '节点',
      dataIndex: 'node_name',
      key: 'node_name'
    },
    {
      title: '消息',
      dataIndex: 'message',
      key: 'message',
      ellipsis: true
    },
    {
      title: '触发时间',
      dataIndex: 'fired_at',
      key: 'fired_at',
      render: (time: string) => new Date(time).toLocaleString('zh-CN')
    },
    {
      title: '持续时间',
      dataIndex: 'duration_seconds',
      key: 'duration_seconds',
      render: (seconds: number) => {
        if (!seconds) return '-';
        const minutes = Math.floor(seconds / 60);
        if (minutes > 0) {
          return `${minutes}分钟${seconds % 60}秒`;
        }
        return `${seconds}秒`;
      }
    }
  ];

  // 告警规则表格列
  const ruleColumns = [
    {
      title: '规则名称',
      dataIndex: 'name',
      key: 'name',
      render: (name: string) => <strong>{name}</strong>
    },
    {
      title: '类型',
      dataIndex: 'rule_type',
      key: 'rule_type',
      render: (type: string) => {
        const typeMap: Record<string, string> = {
          cpu: 'CPU',
          memory: '内存',
          disk: '磁盘',
          gpu: 'GPU'
        };
        return typeMap[type] || type;
      }
    },
    {
      title: '指标',
      dataIndex: 'metric_name',
      key: 'metric_name'
    },
    {
      title: '条件',
      key: 'condition',
      render: (_: any, record: AlertRule) => {
        const operatorMap: Record<string, string> = {
          greater: '>',
          less: '<',
          equal: '='
        };
        return `${record.metric_name} ${operatorMap[record.threshold_type]} ${record.threshold_value}%`;
      }
    },
    {
      title: '持续时间',
      dataIndex: 'duration',
      key: 'duration',
      render: (duration: number) => `${duration}秒`
    },
    {
      title: '级别',
      dataIndex: 'severity',
      key: 'severity',
      render: (severity: string) => {
        const color = severity === 'critical' ? 'red' : severity === 'warning' ? 'orange' : 'blue';
        const text = severity === 'critical' ? '严重' : severity === 'warning' ? '警告' : '信息';
        return <Tag color={color}>{text}</Tag>;
      }
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      render: (active: boolean) => (
        <Tag color={active ? 'green' : 'red'}>
          {active ? '启用' : '禁用'}
        </Tag>
      )
    }
  ];

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '100px 0' }}>
        <ReloadOutlined spin style={{ fontSize: 48, marginBottom: 16 }} />
        <div>加载中...</div>
      </div>
    );
  }

  return (
    <div>
      <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <Title level={2} style={{ margin: 0 }}>
            <BellOutlined /> 监控告警
          </Title>
          <Text type="secondary">实时监控资源使用情况并及时告警</Text>
        </div>
        <Button
          icon={<ReloadOutlined />}
          loading={loading}
          onClick={refreshData}
        >
          刷新
        </Button>
      </div>

      {/* 告警统计卡片 */}
      {statistics && (
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={6}>
            <Card>
              <Statistic
                title="24小时总告警"
                value={statistics.total_alerts}
                prefix={<AlertOutlined />}
                valueStyle={{ color: statistics.total_alerts > 0 ? '#cf1322' : '#3f8600' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="触发中"
                value={statistics.firing_count}
                prefix={<ExclamationCircleOutlined />}
                valueStyle={{ color: statistics.firing_count > 0 ? '#cf1322' : '#3f8600' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="已恢复"
                value={statistics.resolved_count}
                prefix={<CheckCircleOutlined />}
                valueStyle={{ color: '#3f8600' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="严重告警"
                value={statistics.critical_count}
                prefix={<CloseCircleOutlined />}
                valueStyle={{ color: statistics.critical_count > 0 ? '#cf1322' : '#3f8600' }}
              />
            </Card>
          </Col>
        </Row>
      )}

      {/* 触发中告警提示 */}
      {statistics && statistics.firing_count > 0 && (
        <AntAlert
          message={`当前有 ${statistics.firing_count} 个告警正在触发中，请及时处理！`}
          type="error"
          showIcon
          closable
          style={{ marginBottom: 24 }}
        />
      )}

      {/* 标签页 */}
      <Tabs defaultActiveKey="history">
        <TabPane tab="告警历史" key="history">
          <Card title="告警历史记录">
            <Table
              columns={historyColumns}
              dataSource={alertHistory}
              rowKey="id"
              pagination={{
                pageSize: 20,
                showSizeChanger: true,
                showTotal: (total) => `共 ${total} 条记录`
              }}
              rowClassName={(record) => {
                if (record.status === 'firing') return 'error-row';
                return '';
              }}
            />
          </Card>
        </TabPane>

        <TabPane tab="告警规则" key="rules">
          <Card title="告警规则配置">
            <Table
              columns={ruleColumns}
              dataSource={alertRules}
              rowKey="id"
              pagination={false}
            />
          </Card>
        </TabPane>
      </Tabs>
    </div>
  );
};

export default AlertsPage;
