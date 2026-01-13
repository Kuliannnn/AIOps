/**
 * 评估任务详情页面
 * 集成评估指标图表和进度显示组件
 */
import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Row, Col, Button, Space, message, Spin, Descriptions } from 'antd';
import { ArrowLeftOutlined, ReloadOutlined } from '@ant-design/icons';
import { evaluationService } from '../../services/evaluationService';
import { EvaluationMetricsChart } from '../../components/EvaluationMetricsChart';
import { EvaluationProgressDisplay } from '../../components/TaskProgressDisplay';

interface EvaluationDetail {
  id: number;
  eval_name: string;
  model_id: number;
  dataset_id: number;
  eval_status: number;
  eval_progress?: number;
  eval_mode: number;
  eval_result?: string; // JSON string
  accuracy?: number;
  precision?: number;
  recall?: number;
  f1_score?: number;
  eval_report?: string; // JSON string
  created_at: string;
  updated_at: string;
}

const EvaluationDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [evaluation, setEvaluation] = useState<EvaluationDetail | null>(null);

  const loadEvaluationDetail = async () => {
    if (!id) return;
    try {
      setLoading(true);
      const data = await evaluationService.get(parseInt(id));
      setEvaluation(data);
    } catch (error) {
      message.error('加载评估详情失败');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadEvaluationDetail();
    // 如果评估正在运行,每3秒自动刷新
    const interval = setInterval(() => {
      if (evaluation?.eval_status === 2) {
        loadEvaluationDetail();
      }
    }, 3000);
    return () => clearInterval(interval);
  }, [id, evaluation?.eval_status]);

  // 解析评估报告
  const parseEvalReport = () => {
    if (!evaluation?.eval_report) return null;
    try {
      return JSON.parse(evaluation.eval_report);
    } catch {
      return null;
    }
  };

  const report = parseEvalReport();

  if (loading || !evaluation) {
    return (
      <div style={{ padding: 24, textAlign: 'center' }}>
        <Spin size="large" tip="加载中..." />
      </div>
    );
  }

  return (
    <div style={{ padding: 24 }}>
      {/* 头部操作栏 */}
      <Card style={{ marginBottom: 16 }}>
        <Space>
          <Button icon={<ArrowLeftOutlined />} onClick={() => navigate(-1)}>
            返回列表
          </Button>
          <Button icon={<ReloadOutlined()} onClick={loadEvaluationDetail}>
            刷新
          </Button>
        </Space>
      </Card>

      <Row gutter={[16, 16]}>
        {/* 评估进度 */}
        <Col span={24}>
          <EvaluationProgressDisplay
            progress={evaluation.eval_progress || 0}
            status={evaluation.eval_status}
            currentStep={evaluation.eval_progress ? Math.floor(evaluation.eval_progress / 25) : 0}
            totalSteps={4}
          />
        </Col>

        {/* 评估指标图表 */}
        {evaluation.eval_status === 3 && (
          <Col span={24}>
            <EvaluationMetricsChart
              metrics={{
                accuracy: evaluation.accuracy,
                precision: evaluation.precision,
                recall: evaluation.recall,
                f1_score: evaluation.f1_score
              }}
              title="评估指标"
            />
          </Col>
        )}

        {/* 评估基本信息 */}
        <Col span={24}>
          <Card title="评估信息" size="small">
            <Descriptions column={2} size="small">
              <Descriptions.Item label="评估名称">{evaluation.eval_name}</Descriptions.Item>
              <Descriptions.Item label="评估ID">{evaluation.id}</Descriptions.Item>
              <Descriptions.Item label="模型ID">{evaluation.model_id}</Descriptions.Item>
              <Descriptions.Item label="数据集ID">{evaluation.dataset_id}</Descriptions.Item>
              <Descriptions.Item label="评估模式">
                {evaluation.eval_mode === 1 ? '自动评估' : '人工评估'}
              </Descriptions.Item>
              <Descriptions.Item label="创建时间">
                {new Date(evaluation.created_at).toLocaleString()}
              </Descriptions.Item>
            </Descriptions>
          </Card>
        </Col>

        {/* 评估报告 */}
        {report && (
          <Col span={24}>
            <Card title="评估报告" size="small">
              <Descriptions column={1} size="small">
                {report.summary && (
                  <Descriptions.Item label="总结">{report.summary}</Descriptions.Item>
                )}
                {report.recommendations && (
                  <Descriptions.Item label="改进建议">
                    {report.recommendations}
                  </Descriptions.Item>
                )}
                {report.details && (
                  <Descriptions.Item label="详细信息">
                    <pre style={{ background: '#f5f5f5', padding: 12, borderRadius: 4 }}>
                      {JSON.stringify(report.details, null, 2)}
                    </pre>
                  </Descriptions.Item>
                )}
              </Descriptions>
            </Card>
          </Col>
        )}
      </Row>
    </div>
  );
};

export default EvaluationDetailPage;
