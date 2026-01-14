#!/bin/bash
# 医保平台 - 快速初始化脚本

set -e

echo "========================================="
echo "  医保 AI 平台 - 项目初始化"
echo "========================================="
echo ""

# 检查 Python 版本
echo "1. 检查 Python 版本..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   ✅ Python 版本: $python_version"
echo ""

# 创建虚拟环境
if [ ! -d "venv" ]; then
    echo "2. 创建虚拟环境..."
    python3 -m venv venv
    echo "   ✅ 虚拟环境创建完成"
else
    echo "2. 虚拟环境已存在，跳过"
fi
echo ""

# 激活虚拟环境
echo "3. 激活虚拟环境..."
source venv/bin/activate
echo "   ✅ 虚拟环境已激活"
echo ""

# 安装依赖
echo "4. 安装 Python 依赖..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
echo "   ✅ 依赖安装完成"
echo ""

# 创建 .env 文件
if [ ! -f ".env" ]; then
    echo "5. 创建配置文件..."
    cp .env.example .env
    echo "   ✅ 配置文件已创建: .env"
    echo "   ⚠️  请根据需要修改 .env 文件中的配置"
else
    echo "5. 配置文件已存在，跳过"
fi
echo ""

# 初始化数据库
echo "6. 初始化数据库..."
if [ ! -f "medical_ai.db" ]; then
    python -m scripts.init_db
    echo "   ✅ 数据库初始化完成"
else
    echo "   数据库已存在，跳过"
fi
echo ""

# 创建必要的目录
echo "7. 创建必要的目录..."
mkdir -p uploads/models
mkdir -p uploads/datasets
mkdir -p logs
mkdir -p checkpoints
echo "   ✅ 目录创建完成"
echo ""

echo "========================================="
echo "  ✅ 初始化完成！"
echo "========================================="
echo ""
echo "启动方法："
echo "  1. 激活虚拟环境: source venv/bin/activate"
echo "  2. 启动后端服务: python -m uvicorn app.main:app --reload"
echo ""
echo "访问地址："
echo "  - 后端 API: http://localhost:8000"
echo "  - API 文档: http://localhost:8000/docs"
echo ""
echo "默认登录："
echo "  - 用户名: admin"
echo "  - 密码: admin123"
echo ""
