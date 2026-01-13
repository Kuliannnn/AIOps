/** 评估任务管理页面 */
import React, { useState } from 'react';
import { Tabs } from 'antd';
import EvaluationTaskList from './EvaluationTaskList';
import QueueMonitor from './QueueMonitor';

const EvaluationPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState('tasks');

  return (
    <div>
      <Tabs
        activeKey={activeTab}
        onChange={setActiveTab}
        items={[
          {
            key: 'tasks',
            label: '评估任务列表',
            children: <EvaluationTaskList />,
          },
          {
            key: 'queue',
            label: '队列监控',
            children: <QueueMonitor />,
          },
        ]}
      />
    </div>
  );
};

export default EvaluationPage;
