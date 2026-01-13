#!/bin/bash

# V1.9 前端可视化组件依赖安装脚本
# 用途: 安装 Recharts 图表库

set -e  # 遇到错误立即退出

echo "======================================"
echo "V1.9 前端可视化组件依赖安装"
echo "======================================"
echo ""

# 检查是否在项目根目录
if [ ! -d "frontend" ]; then
  echo "❌ 错误: 请在项目根目录运行此脚本"
  echo "   当前目录: $(pwd)"
  exit 1
fi

# 进入前端目录
cd frontend

echo "📦 检查现有依赖..."
echo ""

# 检查是否已安装 echarts (如果有,提示卸载)
if npm list echarts echarts-for-react &> /dev/null; then
  echo "⚠️  检测到 echarts 相关包"
  echo "   是否需要卸载 echarts? (y/n)"
  read -r response
  if [[ "$response" =~ ^[Yy]$ ]]; then
    echo "   卸载 echarts..."
    npm uninstall echarts echarts-for-react
    echo "   ✅ echarts 已卸载"
  fi
  echo ""
fi

# 检查是否已安装 recharts
if npm list recharts &> /dev/null; then
  echo "✅ recharts 已安装"
  echo "   版本: $(npm list recharts --depth=0 | grep recharts)"
  echo ""
  read -p "是否重新安装? (y/n) " -r response
  if [[ ! "$response" =~ ^[Yy]$ ]]; then
    echo "跳过安装"
    exit 0
  fi
fi

echo "📦 正在安装 recharts..."
echo ""

# 安装 recharts
npm install recharts --save

echo ""
echo "✅ 安装完成!"
echo ""

# 显示安装的包信息
echo "📋 已安装的包:"
npm list recharts --depth=0
echo ""

# 检查 package.json
if grep -q "recharts" package.json; then
  echo "✅ package.json 已更新"
  echo ""
  echo "📄 相关组件文件:"
  echo "   - frontend/src/components/TrainingCurveChart.tsx"
  echo "   - frontend/src/components/EvaluationMetricsChart.tsx"
  echo "   - frontend/src/components/TaskProgressDisplay.tsx"
  echo "   - frontend/src/components/DeploymentLogDisplay.tsx"
  echo ""
  echo "📖 集成指南: docs/guides/V1.9前端可视化组件集成指南.md"
  echo ""
  echo "🚀 下一步:"
  echo "   1. 在路由中注册详情页面 (见集成指南)"
  echo "   2. 在列表页添加'查看详情'按钮"
  echo "   3. 启动前端测试: npm run dev"
else
  echo "❌ 警告: package.json 似乎没有正确更新"
  exit 1
fi

echo ""
echo "======================================"
echo "安装完成! 🎉"
echo "======================================"
