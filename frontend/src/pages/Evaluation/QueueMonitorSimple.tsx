/**
 * 队列监控页面 - 简化版本
 */
import React, { useState, useEffect } from 'react';
import { Card, Button, Space, Statistic, Row, Col, message } from 'antd';
import { ReloadOutlined, ClockCircleOutlined, SyncOutlined, CheckCircleOutlined } from '@ant-design/icons';
import { queueService } from '../../services/queueService';

interface QueueStats {
  pending: number;
  scheduled: number;
  running: number;
  total_waiting: number;
}

const QueueMonitorSimple: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState<QueueStats>({
    pending: 0,
    scheduled: 0,
    running: 0,
    total_waiting: 0,
  });

  const loadData = async () => {
    try {
      setLoading(true);
      const statsRes = await queueService.getQueueStats();
      setStats(statsRes);
    } catch (error) {
      console.error('加载失败:', error);
      message.error('加载失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div style={{ padding: '24px' }}>
      <Row gutter={16} style={{ marginBottom: '24px' }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="待处理"
              value={stats.pending}
              prefix={<ClockCircleOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="已调度"
              value={stats.scheduled}
              prefix={<ClockCircleOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="运行中"
              value={stats.running}
              prefix={<SyncOutlined spin={stats.running > 0} />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="等待中"
              value={stats.total_waiting}
              prefix={<CheckCircleOutlined />}
            />
          </Card>
        </Col>
      </Row>

      <Card
        title="队列监控"
        extra={
          <Space>
            <Button icon={<ReloadOutlined />} onClick={loadData} loading={loading}>
              刷新
            </Button>
          </Space>
        }
      >
        <p>队列监控功能正常工作中...</p>
        <p>待处理: {stats.pending}</p>
        <p>已调度: {stats.scheduled}</p>
        <p>运行中: {stats.running}</p>
      </Card>
    </div>
  );
};

export default QueueMonitorSimple;
