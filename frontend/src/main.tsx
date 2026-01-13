import React from 'react'
import ReactDOM from 'react-dom/client'

// 导入主题样式
import './styles/theme.css'
import './styles/dark-theme.css'

// 导入主题上下文
import { ThemeProvider } from './contexts/ThemeContext'

// Polyfill for older browsers
if (!Object.fromEntries) {
  Object.fromEntries = function(entries: any[]) {
    const obj: any = {}
    for (const [key, value] of entries) {
      obj[key] = value
    }
    return obj
  }
}

import { ConfigProvider, Layout, Menu, Button, Dropdown, Space } from 'antd'
import { BrowserRouter, Routes, Route, Link, useLocation, Navigate } from 'react-router-dom'
import zhCN from 'antd/locale/zh_CN'
import {
  HomeOutlined,
  DatabaseOutlined,
  ThunderboltOutlined,
  ExperimentOutlined,
  CloudServerOutlined,
  UserOutlined,
  LogoutOutlined,
  FolderOutlined,
  MonitorOutlined,
  BellOutlined,
  ClockCircleOutlined,
  FileTextOutlined
} from '@ant-design/icons'
import { AuthService } from './services/authService'
import { ThemeToggle } from './components/ThemeToggle'
import { useThemeStyles } from './hooks/useThemeStyles'

// 页面组件
const HomePage = () => (
  <div style={{ padding: '24px' }}>
    <h1>🏥 欢迎使用医保AI平台</h1>
    <p>请从左侧菜单选择功能模块</p>
    <p>
      <strong>后端 API 文档：</strong>
      <a href="http://localhost:8000/docs" target="_blank" rel="noopener noreferrer">
        http://localhost:8000/docs
      </a>
    </p>
  </div>
)

const ModelPage = React.lazy(() => import('./pages/Model'))
const DatasetPage = React.lazy(() => import('./pages/Dataset'))
const TrainingPage = React.lazy(() => import('./pages/Training'))
const TrainingDetailPage = React.lazy(() => import('./pages/Training/Detail'))
const EvaluationPage = React.lazy(() => import('./pages/Evaluation'))
const DeploymentPage = React.lazy(() => import('./pages/Deployment'))
const ResourcesPage = React.lazy(() => import('./pages/Resources'))
const AlertsPage = React.lazy(() => import('./pages/Alerts'))
const TaskQueuePage = React.lazy(() => import('./pages/TaskQueue'))
const NotebookScriptsPage = React.lazy(() => import('./pages/NotebookScripts'))
const ManualEvaluationPage = React.lazy(() => import('./pages/Evaluation/ManualEvaluation'))
const LoginPage = React.lazy(() => import('./pages/Login'))
const RegisterPage = React.lazy(() => import('./pages/Register'))

// 受保护路由组件
const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  if (!AuthService.isAuthenticated()) {
    return <Navigate to="/login" replace />
  }
  return <>{children}</>
}

const { Header, Content, Sider } = Layout

// 侧边栏菜单组件
const Sidebar: React.FC = () => {
  const location = useLocation()

  const menuItems = [
    {
      key: '/',
      icon: <HomeOutlined />,
      label: <Link to="/">首页</Link>,
    },
    {
      key: '/model',
      icon: <DatabaseOutlined />,
      label: <Link to="/model">模型管理</Link>,
    },
    {
      key: '/dataset',
      icon: <FolderOutlined />,
      label: <Link to="/dataset">数据集管理</Link>,
    },
    {
      key: 'training',
      icon: <ThunderboltOutlined />,
      label: '训练管理',
      children: [
        {
          key: '/training',
          label: <Link to="/training">训练任务</Link>,
        },
        {
          key: '/notebooks',
          label: <Link to="/notebooks">训练脚本</Link>,
        },
      ],
    },
    {
      key: 'evaluation',
      icon: <ExperimentOutlined />,
      label: '评估管理',
      children: [
        {
          key: '/evaluation',
          label: <Link to="/evaluation">自动评估</Link>,
        },
        {
          key: '/manual-evaluation',
          label: <Link to="/manual-evaluation">手动评估</Link>,
        },
      ],
    },
    {
      key: '/deployment',
      icon: <CloudServerOutlined />,
      label: <Link to="/deployment">模型部署</Link>,
    },
    {
      key: 'resources',
      icon: <MonitorOutlined />,
      label: '资源管理',
      children: [
        {
          key: '/resources',
          label: <Link to="/resources">资源监控</Link>,
        },
        {
          key: '/alerts',
          label: <Link to="/alerts">监控告警</Link>,
        },
        {
          key: '/taskqueue',
          label: <Link to="/taskqueue">任务队列</Link>,
        },
      ],
    },
  ]

  const themeStyles = useThemeStyles()

  return (
    <Sider width={220} style={themeStyles.sidebarStyle}>
      <div style={{ height: 64, display: 'flex', alignItems: 'center', justifyContent: 'center', ...themeStyles.logoStyle }}>
        <strong style={{ fontSize: 17, letterSpacing: '0.5px', ...themeStyles.titleStyle }}>医保AI平台</strong>
      </div>
      <Menu
        mode="inline"
        selectedKeys={[location.pathname]}
        defaultOpenKeys={['training', 'evaluation', 'resources']}
        style={{ height: 'calc(100% - 64px)', borderRight: 0, paddingTop: '8px' }}
        items={menuItems}
      />
    </Sider>
  )
}

// 主布局组件(包含侧边栏、Header、用户菜单)
const MainLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const currentUser = AuthService.getCurrentUser()

  const handleLogout = () => {
    AuthService.logout()
  }

  const userMenuItems = [
    {
      key: 'user-info',
      label: (
        <span>
          <UserOutlined /> {currentUser?.username || '用户'}
        </span>
      ),
      disabled: true
    },
    {
      type: 'divider' as const
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      onClick: handleLogout
    }
  ]

  const themeStyles = useThemeStyles()

  return (
    <Layout style={{ minHeight: '100vh', ...themeStyles.layoutStyle }}>
      <Sidebar />
      <Layout>
        <Header style={{ padding: '0 32px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', ...themeStyles.headerStyle }}>
          <h2 style={{ margin: 0, fontSize: 18, fontWeight: 600, ...themeStyles.titleStyle }}>医保大模型管理与服务平台</h2>
          <Space size="middle">
            <ThemeToggle />
            <Dropdown menu={{ items: userMenuItems }} placement="bottomRight">
              <Button type="text" icon={<UserOutlined />} style={{ color: '#595959', fontWeight: 500 }}>
                {currentUser?.username || '用户'}
              </Button>
            </Dropdown>
          </Space>
        </Header>
        <Content style={{ margin: '24px', ...themeStyles.contentStyle, padding: '24px', borderRadius: '8px', boxShadow: '0 1px 2px 0 rgba(0, 0, 0, 0.03)' }}>
          {children}
        </Content>
      </Layout>
    </Layout>
  )
}

// 主应用组件
const App: React.FC = () => {
  return (
    <Routes>
      {/* 公开路由 - 不需要布局 */}
      <Route path="/login" element={
        <React.Suspense fallback={<div style={{display:'flex',justifyContent:'center',alignItems:'center',height:'100vh'}}>加载中...</div>}>
          <LoginPage />
        </React.Suspense>
      } />
      <Route path="/register" element={
        <React.Suspense fallback={<div style={{display:'flex',justifyContent:'center',alignItems:'center',height:'100vh'}}>加载中...</div>}>
          <RegisterPage />
        </React.Suspense>
      } />

      {/* 受保护路由 - 需要登录 + 布局 */}
      <Route path="/" element={
        <ProtectedRoute>
          <MainLayout>
            <React.Suspense fallback={<div>加载中...</div>}>
              <HomePage />
            </React.Suspense>
          </MainLayout>
        </ProtectedRoute>
      } />
      <Route path="/model" element={
        <ProtectedRoute>
          <MainLayout>
            <React.Suspense fallback={<div>加载中...</div>}>
              <ModelPage />
            </React.Suspense>
          </MainLayout>
        </ProtectedRoute>
      } />
      <Route path="/dataset" element={
        <ProtectedRoute>
          <MainLayout>
            <React.Suspense fallback={<div>加载中...</div>}>
              <DatasetPage />
            </React.Suspense>
          </MainLayout>
        </ProtectedRoute>
      } />
      <Route path="/training" element={
        <ProtectedRoute>
          <MainLayout>
            <React.Suspense fallback={<div>加载中...</div>}>
              <TrainingPage />
            </React.Suspense>
          </MainLayout>
        </ProtectedRoute>
      } />
      <Route path="/training/:id" element={
        <ProtectedRoute>
          <MainLayout>
            <React.Suspense fallback={<div>加载中...</div>}>
              <TrainingDetailPage />
            </React.Suspense>
          </MainLayout>
        </ProtectedRoute>
      } />
      <Route path="/evaluation" element={
        <ProtectedRoute>
          <MainLayout>
            <React.Suspense fallback={<div>加载中...</div>}>
              <EvaluationPage />
            </React.Suspense>
          </MainLayout>
        </ProtectedRoute>
      } />
      <Route path="/manual-evaluation" element={
        <ProtectedRoute>
          <MainLayout>
            <React.Suspense fallback={<div>加载中...</div>}>
              <ManualEvaluationPage />
            </React.Suspense>
          </MainLayout>
        </ProtectedRoute>
      } />
      <Route path="/deployment" element={
        <ProtectedRoute>
          <MainLayout>
            <React.Suspense fallback={<div>加载中...</div>}>
              <DeploymentPage />
            </React.Suspense>
          </MainLayout>
        </ProtectedRoute>
      } />
      <Route path="/resources" element={
        <ProtectedRoute>
          <MainLayout>
            <React.Suspense fallback={<div>加载中...</div>}>
              <ResourcesPage />
            </React.Suspense>
          </MainLayout>
        </ProtectedRoute>
      } />
      <Route path="/alerts" element={
        <ProtectedRoute>
          <MainLayout>
            <React.Suspense fallback={<div>加载中...</div>}>
              <AlertsPage />
            </React.Suspense>
          </MainLayout>
        </ProtectedRoute>
      } />
      <Route path="/taskqueue" element={
        <ProtectedRoute>
          <MainLayout>
            <React.Suspense fallback={<div>加载中...</div>}>
              <TaskQueuePage />
            </React.Suspense>
          </MainLayout>
        </ProtectedRoute>
      } />
      <Route path="/notebooks" element={
        <ProtectedRoute>
          <MainLayout>
            <React.Suspense fallback={<div>加载中...</div>}>
              <NotebookScriptsPage />
            </React.Suspense>
          </MainLayout>
        </ProtectedRoute>
      } />
    </Routes>
  )
}

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ThemeProvider>
      <BrowserRouter>
        <ConfigProvider
          locale={zhCN}
          theme={{
            token: {
              // 主色调 - 专业蓝灰色
              colorPrimary: '#2B5F8C',
              colorSuccess: '#52C41A',
              colorWarning: '#FAAD14',
              colorError: '#F5222D',
              colorInfo: '#1890FF',

              // 中性色
              colorTextBase: '#262626',
              colorTextSecondary: '#595959',
              colorBorder: '#D9D9D9',
              colorBgLayout: '#F5F7FA',
              colorBgContainer: '#FFFFFF',

              // 圆角
              borderRadius: 4,

              // 阴影
              boxShadow: '0 1px 2px 0 rgba(0, 0, 0, 0.03)',
              boxShadowSecondary: '0 1px 3px 0 rgba(0, 0, 0, 0.1)',

              // 字体
              fontSize: 14,
              fontFamily: `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'Noto Sans', sans-serif`,
            },
            components: {
              // 按钮样式
              Button: {
                defaultShadow: 'none',
                primaryShadow: 'none',
              },
              // 卡片样式
              Card: {
                borderRadiusLG: 8,
              },
              // 表格样式
              Table: {
                borderRadiusLG: 4,
              },
              // 输入框样式
              Input: {
                borderRadius: 4,
              },
              // Modal 样式
              Modal: {
                borderRadiusLG: 8,
              },
            },
          }}
        >
          <App />
        </ConfigProvider>
      </BrowserRouter>
    </ThemeProvider>
  </React.StrictMode>,
)
