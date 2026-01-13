/**
 * 获取主题相关的样式
 */
import { useTheme } from '../contexts/ThemeContext';

export const useThemeStyles = () => {
  const { isDark } = useTheme();

  return {
    sidebarStyle: {
      background: isDark ? '#1A1D23' : '#FFFFFF',
      borderRight: isDark ? '1px solid #3A3A3A' : '1px solid #F0F0F0',
      boxShadow: isDark ? '0 1px 2px 0 rgba(0, 0, 0, 0.4)' : '0 1px 2px 0 rgba(0, 0, 0, 0.03)',
    },
    logoStyle: {
      background: isDark ? '#242830' : '#FAFAFA',
      borderBottom: isDark ? '1px solid #3A3A3A' : '1px solid #F0F0F0',
      color: isDark ? '#E8E8E8' : '#262626',
    },
    headerStyle: {
      background: isDark ? '#1A1D23' : '#FFFFFF',
      borderBottom: isDark ? '1px solid #3A3A3A' : '1px solid #F0F0F0',
      boxShadow: isDark ? '0 1px 2px 0 rgba(0, 0, 0, 0.4)' : '0 1px 2px 0 rgba(0, 0, 0, 0.03)',
    },
    titleStyle: {
      color: isDark ? '#E8E8E8' : '#262626',
    },
    layoutStyle: {
      background: isDark ? '#0F1216' : '#F5F7FA',
    },
    contentStyle: {
      background: isDark ? '#1A1D23' : '#FFFFFF',
    },
  };
};
