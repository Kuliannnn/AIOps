/**
 * 主题切换按钮组件
 */
import React from 'react';
import { Button, Tooltip } from 'antd';
import { SunOutlined, MoonOutlined } from '@ant-design/icons';
import { useTheme } from '../contexts/ThemeContext';

export const ThemeToggle: React.FC = () => {
  const { isDark, toggleMode } = useTheme();

  return (
    <Tooltip title={isDark ? '切换到亮色模式' : '切换到深色模式'}>
      <Button
        type="text"
        icon={isDark ? <SunOutlined /> : <MoonOutlined />}
        onClick={toggleMode}
        style={{
          color: isDark ? '#FFD700' : '#595959',
          fontWeight: 500,
        }}
      />
    </Tooltip>
  );
};
