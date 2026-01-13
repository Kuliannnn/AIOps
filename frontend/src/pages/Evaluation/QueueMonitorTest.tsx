/**
 * 队列监控页面 - 最简测试版本
 */
import React from 'react';
import { Card, Statistic, Row, Col } from 'antd';
import { ClockCircleOutlined } from '@ant-design/icons';

const QueueMonitorTest: React.FC = () => {
  console.log('QueueMonitorTest 组件渲染');

  return (
    <div style={{ padding: '24px' }}>
      <h1>队列监控测试页面</h1>

      <Row gutter={16} style={{ marginBottom: '24px' }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="待处理"
              value={0}
              prefix={<ClockCircleOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="已调度"
              value={0}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="运行中"
              value={0}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="总计"
              value={0}
            />
          </Card>
        </Col>
      </Row>

      <Card title="测试">
        <p>如果你能看到这个页面，说明基本的渲染是正常的。</p>
        <p>问题可能出在API调用或数据加载上。</p>
      </Card>
    </div>
  );
};

export default QueueMonitorTest;
