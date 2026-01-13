/**
 * 部署任务详情页面
 * 集成部署日志展示组件
 */
import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Row, Col, Button, Space, message, Spin, Tag, Badge } from 'antd';
import { ArrowLeftOutlined, ReloadOutlined, CheckCircleOutlined, CloseCircleOutlined } from '@ant-design/icons';
import { deploymentService } from '../../services/deploymentService';
import { DeploymentLogDisplay, DeploymentDetailPanel } from '../../components/DeploymentLogDisplay';

interface DeploymentDetail {
  id: number;
  deployment_name: string;
  model_id: number;
  deploy_status: number;
  deployment_strategy: string;
  replica_count: number;
  endpoint_url?: string;
  deployment_log?: string; // JSON string
  created_at: string;
  updated_at: string;
}

const DeploymentDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [deployment, setDeployment] = useState<DeploymentDetail | null>(null);

  const loadDeploymentDetail = async () => {
    if (!id) return;
    try {
      setLoading(true);
      const data = await deploymentService.get(parseInt(id));
      setDeployment(data);
    } catch (error) {
      message.error('加载部署详情失败');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDeploymentDetail();
    // 如果部署正在进行,每3秒自动刷新
    const interval = setInterval(() => {
      if (deployment?.deploy_status === 2) {
        loadDeploymentDetail();
      }
    }, 3000);
    return () => clearInterval(interval);
  }, [id, deployment?.deploy_status]);

  // 状态标签
  const getStatusBadge = () => {
    const statusMap: Record<number, { text: string; color: string; icon?: React.ReactNode }> = {
      1: { text: '待部署', color: 'default', icon: <ClockCircleOutlined /> },
      2: { text: '部署中', color: 'processing', icon: <SyncOutlined spin /> },
      3: { text: '运行中', color: 'success', icon: <CheckCircleOutlined /> },
      4: { text: '失败', color: 'error', icon: <CloseCircleOutlined /> },
      5: { text: '已停止', color: 'default', icon: <CloseCircleOutlined /> }
    };
    const info = statusMap[deployment?.deploy_status || 1] || statusMap[1];
    return <Badge status={info.color as any} text={info.text} />;
  };

  if (loading || !deployment) {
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
        <Space style={{ width: '100%', justifyContent: 'space-between' }}>
          <Space>
            <Button icon={<ArrowLeftOutlined />} onClick={() => navigate(-1)}>
              返回列表
            </Button>
            <Button icon={<ReloadOutlined />} onClick={loadDeploymentDetail}>
              刷新
            </Button>
          </Space>
          {getStatusBadge()}
        </Space>
      </Card>

      <DeploymentDetailPanel deployment={deployment} onRefresh={loadDeploymentDetail} />

      {/* 额外操作 */}
      {deployment.deploy_status === 3 && (
        <Card title="部署操作" style={{ marginTop: 16 }}>
          <Space>
            <Button type="primary" onClick={() => message.info('扩缩容功能开发中')}>
              扩缩容
            </Button>
            <Button onClick={() => message.info('重启功能开发中')}>
              重启服务
            </Button>
            {deployment.endpoint_url && (
              <Button
                type="link"
                onClick={() => window.open(deployment.endpoint_url, '_blank')}
              >
                访问服务
              </Button>
            )}
          </Space>
        </Card>
      )}
    </div>
  );
};

export default DeploymentDetailPage;
