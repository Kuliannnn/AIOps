/**
 * 训练曲线可视化组件
 * 使用 Recharts 绘制训练损失曲线
 */
import React, { useEffect, useState } from 'react';
import { Card, Empty, Spin } from 'antd';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';

interface LossDataPoint {
  epoch: number;
  loss: number;
  timestamp?: string;
}

interface TrainingCurveChartProps {
  lossCurve?: string; // JSON string of loss data
  loading?: boolean;
  title?: string;
  height?: number;
}

export const TrainingCurveChart: React.FC<TrainingCurveChartProps> = ({
  lossCurve,
  loading = false,
  title = '训练损失曲线',
  height = 400
}) => {
  const [chartData, setChartData] = useState<LossDataPoint[]>([]);

  useEffect(() => {
    if (lossCurve) {
      try {
        const data: LossDataPoint[] = JSON.parse(lossCurve);
        setChartData(data);
      } catch (error) {
        console.error('解析损失曲线数据失败:', error);
        setChartData([]);
      }
    } else {
      setChartData([]);
    }
  }, [lossCurve]);

  if (loading) {
    return (
      <Card title={title}>
        <div style={{ height, display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
          <Spin tip="加载中..." />
        </div>
      </Card>
    );
  }

  if (!chartData || chartData.length === 0) {
    return (
      <Card title={title}>
        <div style={{ height, display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
          <Empty description="暂无训练数据" />
        </div>
      </Card>
    );
  }

  return (
    <Card title={title}>
      <ResponsiveContainer width="100%" height={height}>
        <LineChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="epoch"
            label={{ value: 'Epoch', position: 'insideBottom', offset: -5 }}
          />
          <YAxis
            label={{ value: 'Loss', angle: -90, position: 'insideLeft' }}
          />
          <Tooltip
            formatter={(value: number, name: string) => [value.toFixed(4), name]}
            labelFormatter={(label: number) => `Epoch: ${label}`}
          />
          <Legend />
          <Line
            type="monotone"
            dataKey="loss"
            stroke="#8884d8"
            name="训练损失"
            strokeWidth={2}
            dot={{ r: 4 }}
            activeDot={{ r: 6 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </Card>
  );
};

export default TrainingCurveChart;
