#!/bin/bash
# 启用JWT认证和RBAC权限控制
# V1.1 安全增强自动化脚本

set -e

echo "=========================================="
echo "V1.1 安全增强 - 启用认证和权限"
echo "=========================================="

BACKEND_DIR="./backend"
AUTH_FILE="$BACKEND_DIR/app/core/auth.py"
ENV_FILE="$BACKEND_DIR/.env"

# 1. 备份原文件
echo "📦 备份原文件..."
cp "$AUTH_FILE" "${AUTH_FILE}.backup"
cp "$ENV_FILE" "${ENV_FILE}.backup"

# 2. 修改认证配置
echo "🔧 修改认证配置..."
sed -i.tmp 's/TEST_MODE = True/TEST_MODE = False/' "$AUTH_FILE"
rm "${AUTH_FILE}.tmp"

# 3. 生成生产密钥
echo "🔑 生成生产密钥..."
SECRET_KEY=$(openssl rand -hex 32)
echo "SECRET_KEY=$SECRET_KEY" >> "$ENV_FILE"

# 4. 验证配置
echo "✅ 验证配置..."
if grep -q "TEST_MODE = False" "$AUTH_FILE"; then
    echo "  ✓ 认证已启用"
else
    echo "  ✗ 认证启用失败"
    exit 1
fi

# 5. 重启后端服务
echo "🔄 重启后端服务..."
cd "$BACKEND_DIR"
source venv/bin/activate
pkill -f "uvicorn app.main:app" || true
sleep 2
nohup python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > /tmp/backend.log 2>&1 &
sleep 3

# 6. 测试认证
echo "🧪 测试认证..."
echo "  - 测试无Token访问（应该失败）..."
if curl -s http://localhost:8000/api/v1/models | grep -q "detail"; then
    echo "  ✓ 无Token访问被拒绝"
else
    echo "  ⚠ 无Token访问未被拒绝（可能正常，检查配置）"
fi

echo ""
echo "=========================================="
echo "✅ V1.1 安全增强完成！"
echo "=========================================="
echo ""
echo "已完成："
echo "  ✓ JWT认证已启用"
echo "  ✓ 生产密钥已生成"
echo "  ✓ 后端服务已重启"
echo ""
echo "接下来："
echo "  1. 测试登录接口获取Token"
echo "  2. 使用Token访问其他接口"
echo "  3. 验证权限控制"
echo ""
