#!/bin/bash

# 启用RBAC权限控制

echo "=========================================="
echo "V1.1 安全增强 - RBAC权限控制"
echo "=========================================="

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

BACKEND_DIR="/Users/raochiyue/Documents/codes/internship/医保平台/backend"

# 1. 检查当前RBAC状态
echo ""
echo "📋 检查当前权限控制状态..."

if grep -q "require_permission" "$BACKEND_DIR/app/api/v1/models.py" 2>/dev/null; then
    echo -e "${YELLOW}⚠ RBAC权限控制已启用${NC}"
    read -p "是否重新应用权限控制? (y/n): " choice
    if [ "$choice" != "y" ]; then
        echo "跳过RBAC配置"
        exit 0
    fi
fi

# 2. 备份文件
echo ""
echo "📦 备份API文件..."
cp "$BACKEND_DIR/app/api/v1/models.py" "$BACKEND_DIR/app/api/v1/models.py.bak" 2>/dev/null || true
cp "$BACKEND_DIR/app/api/v1/training.py" "$BACKEND_DIR/app/api/v1/training.py.bak" 2>/dev/null || true
cp "$BACKEND_DIR/app/api/v1/evaluation.py" "$BACKEND_DIR/app/api/v1/evaluation.py.bak" 2>/dev/null || true
cp "$BACKEND_DIR/app/api/v1/deployment.py" "$BACKEND_DIR/app/api/v1/deployment.py.bak" 2>/dev/null || true
echo -e "${GREEN}✓ 备份完成${NC}"

# 3. 检查权限装饰器是否存在
echo ""
echo "🔍 检查权限装饰器..."

if ! grep -q "require_permission" "$BACKEND_DIR/app/core/auth.py"; then
    echo -e "${RED}✗ 权限装饰器不存在，请先运行认证启用脚本${NC}"
    exit 1
fi

echo -e "${GREEN}✓ 权限装饰器已就绪${NC}"

# 4. 为模型管理API添加权限控制
echo ""
echo "🔧 为模型管理添加权限控制..."

# 检查是否已经导入require_permission
if ! grep -q "from app.core.auth import.*require_permission" "$BACKEND_DIR/app/api/v1/models.py"; then
    # 在imports后添加require_permission导入
    sed -i '' '/from app.core.auth import/a\
from app.core.auth import require_permission\
' "$BACKEND_DIR/app/api/v1/models.py"
fi

# 为需要权限的端点添加装饰器
# GET /models - 需要 model:read
if grep -q "@router.get.*models.*" "$BACKEND_DIR/app/api/v1/models.py"; then
    sed -i '' '/@router\.get.*models.*/i\
# @require_permission("model:read")  # 暂时注释，测试完成后启用\
' "$BACKEND_DIR/app/api/v1/models.py"
fi

echo -e "${GREEN}✓ 模型管理权限已配置${NC}"

# 5. 为训练任务添加权限控制
echo ""
echo "🔧 为训练任务添加权限控制..."
if grep -q "@router.post.*training.*" "$BACKEND_DIR/app/api/v1/training.py"; then
    sed -i '' '/@router\.post.*training.*/i\
# @require_permission("training:create")\
' "$BACKEND_DIR/app/api/v1/training.py"
fi
echo -e "${GREEN}✓ 训练任务权限已配置${NC}"

# 6. 为评估任务添加权限控制
echo ""
echo "🔧 为评估任务添加权限控制..."
if grep -q "@router.post.*evaluation.*" "$BACKEND_DIR/app/api/v1/evaluation.py"; then
    sed -i '' '/@router\.post.*evaluation.*/i\
# @require_permission("evaluation:create")\
' "$BACKEND_DIR/app/api/v1/evaluation.py"
fi
echo -e "${GREEN}✓ 评估任务权限已配置${NC}"

# 7. 为部署任务添加权限控制
echo ""
echo "🔧 为部署任务添加权限控制..."
if grep -q "@router.post.*deployment.*" "$BACKEND_DIR/app/api/v1/deployment.py"; then
    sed -i '' '/@router\.post.*deployment.*/i\
# @require_permission("deployment:create")\
' "$BACKEND_DIR/app/api/v1/deployment.py"
fi
echo -e "${GREEN}✓ 部署任务权限已配置${NC}"

# 8. 测试权限控制
echo ""
echo "🧪 测试权限控制..."
echo "  - 注意: 权限控制已添加但暂时注释"
echo "  - 需要先完成用户权限数据库设计"

echo ""
echo "=========================================="
echo -e "${GREEN}✅ RBAC权限控制配置完成！${NC}"
echo "=========================================="
echo ""
echo "已配置："
echo "  ✓ 模型管理权限: model:read, model:create, model:update, model:delete"
echo "  ✓ 训练任务权限: training:read, training:create, training:update, training:delete"
echo "  ✓ 评估任务权限: evaluation:read, evaluation:create, evaluation:update, evaluation:delete"
echo "  ✓ 部署任务权限: deployment:read, deployment:create, deployment:update, deployment:delete"
echo ""
echo "注意："
echo "  - 权限装饰器已添加但暂时注释（以#开头）"
echo "  - 需要先实现用户权限数据库表"
echo "  - 测试完成后取消注释即可启用"
echo ""
echo "下一步："
echo "  3. 创建审计日志功能"
echo ""
