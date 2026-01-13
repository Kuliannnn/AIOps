/**
 * 评估指标图表组件
 * 使用 Recharts 绘制柱状图和雷达图
 */
import React, { useEffect, useState } from 'react';
import { Card, Empty, Spin, Row, Col } from 'antd';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Radar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
} from 'recharts';

interface EvaluationMetrics {
  accuracy?: number;
  precision?: number;
  recall?: number;
  f1_score?: number;
  [key: string]: number | undefined;
}

interface EvaluationMetricsChartProps {
  metrics?: EvaluationMetrics;
  loading?: boolean;
  title?: string;
}

export const EvaluationMetricsChart: React.FC<EvaluationMetricsChartProps> = ({
  metrics,
  loading = false,
  title = '评估指标'
}) => {
  const [barData, setBarData] = useState<{ name: string; value: number }[]>([]);
  const [radarData, setRadarData] = useState<{ metric: string; value: number; fullMark: number }[]>([]);

  useEffect(() => {
    if (metrics) {
      // 转换为柱状图数据
      const barChartData = Object.entries(metrics)
        .filter(([_, value]) => value !== undefined)
        .map(([key, value]) => ({
          name: key.toUpperCase(),
          value: Number((value! * 100).toFixed(2))
        }));
      setBarData(barChartData);

      // 转换为雷达图数据
      const radarChartData = Object.entries(metrics)
        .filter(([_, value]) => value !== undefined)
        .map(([key, value]) => ({
          metric: key.toUpperCase(),
          value: Number((value! * 100).toFixed(2)),
          fullMark: 100
        }));
      setRadarData(radarChartData);
    } else {
      setBarData([]);
      setRadarData([]);
    }
  }, [metrics]);

  if (loading) {
    return (
      <Card title={title}>
        <Row gutter={[16, 16]}>
          <Col span={24}>
            <div style={{ height: 300, display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
              <Spin tip="加载中..." />
            </div>
          </Col>
        </Row>
      </Card>
    );
  }

  if (!barData || barData.length === 0) {
    return (
      <Card title={title}>
        <div style={{ height: 300, display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
          <Empty description="暂无评估数据" />
        </div>
      </Card>
    );
  }

  return (
    <Card title={title}>
      <Row gutter={[16, 16]}>
        {/* 柱状图 */}
        <Col xs={24} md={12}>
          <div style={{ height: 300 }}>
            <h4 style={{ textAlign: 'center', marginBottom: 16 }}>指标对比</h4>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={barData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis label={{ value: '分数 (%)', angle: -90, position: 'insideLeft' }} />
                <Tooltip formatter={(value: number) => `${value}%`} />
                <Legend />
                <Bar dataKey="value" fill="#8884d8" name="指标值" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Col>

        {/* 雷达图 */}
        <Col xs={24} md={12}>
          <div style={{ height: 300 }}>
            <h4 style={{ textAlign: 'center', marginBottom: 16 }}>综合评估</h4>
            <ResponsiveContainer width="100%" height={250}>
              <RadarChart data={radarData} margin={{ top: 20, right: 30, bottom: 20, left: 30 }}>
                <PolarGrid />
                <PolarAngleAxis dataKey="metric" />
                <PolarRadiusAxis angle={90} domain={[0, 100]} />
                <Radar
                  name="评估指标"
                  dataKey="value"
                  stroke="#8884d8"
                  fill="#8884d8"
                  fillOpacity={0.6}
                />
                <Legend />
                <Tooltip formatter={(value: number) => `${value}%`} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </Col>
      </Row>

      {/* 详细数据表格 */}
      <Row style={{ marginTop: 16 }}>
        <Col span={24}>
          <Card size="small" title="详细指标" type="inner">
            <Row gutter={[16, 8]}>
              {barData.map((item) => (
                <Col key={item.name} xs={12} sm={8} md={6}>
                  <div style={{ textAlign: 'center' }}>
                    <div style={{ color: '#666', fontSize: 12 }}>{item.name}</div>
                    <div style={{ fontSize: 20, fontWeight: 'bold', color: '#1890ff' }}>
                      {item.value}%
                    </div>
                  </div>
                </Col>
              ))}
            </Row>
          </Card>
        </Col>
      </Row>
    </Card>
  );
};

export default EvaluationMetricsChart;
