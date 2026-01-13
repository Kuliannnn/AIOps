#!/bin/bash
# 医保AI平台 - 自动化实施主控脚本
# 一键执行所有自动化任务

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}"
echo "=========================================="
echo "   医保AI平台 - 自动化实施主控"
echo "=========================================="
echo -e "${NC}"

# 显示菜单
show_menu() {
    echo ""
    echo "请选择要执行的自动化阶段："
    echo ""
    echo "  ${GREEN}1${NC}. V1.1 - 启用安全增强（JWT+RBAC+审计）"
    echo "  ${GREEN}2${NC}. V1.2 - 实现核心业务逻辑（训练+评估+部署）"
    echo "  ${GREEN}3${NC}. V2.0 - 资源管理系统"
    echo "  ${GREEN}4${NC}. V2.1 - 监控告警系统"
    echo "  ${GREEN}5${NC}. V3.0 - 国产化适配"
    echo "  ${GREEN}6${NC}. 全自动执行（V1.1 → V3.0）"
    echo "  ${GREEN}7${NC}. 检查当前状态"
    echo "  ${RED}0${NC}. 退出"
    echo ""
    echo -n "请输入选项 [0-7]: "
}

# V1.1 安全增强
run_v11() {
    echo ""
    echo "=========================================="
    echo "执行 V1.1 - 安全增强"
    echo "=========================================="

    cd "$PROJECT_ROOT"

    # 1. 启用认证
    echo "步骤 1/5: 启用JWT认证..."
    bash scripts/enable_auth.sh

    # 2. 启用权限
    echo "步骤 2/5: 启用RBAC权限..."
    bash scripts/enable_rbac.sh

    # 3. 审计日志
    echo "步骤 3/5: 创建审计日志..."
    bash scripts/enable_audit_log.sh

    # 4. 数据脱敏
    echo "步骤 4/5: 实现数据脱敏..."
    bash scripts/enable_data_masking.sh

    # 5. API限流
    echo "步骤 5/5: 启用API限流..."
    bash scripts/enable_rate_limit.sh

    echo ""
    echo -e "${GREEN}✅ V1.1 安全增强完成！${NC}"
    echo ""
}

# 检查当前状态
check_status() {
    echo ""
    echo "=========================================="
    echo "检查当前状态"
    echo "=========================================="

    cd "$PROJECT_ROOT/backend"

    # 检查认证状态
    echo ""
    echo "📋 认证状态:"
    if grep -q "TEST_MODE = False" app/core/auth.py; then
        echo -e "  ${GREEN}✓${NC} JWT认证已启用"
    else
        echo -e "  ${RED}✗${NC} JWT认证未启用"
    fi

    # 检查权限状态
    echo ""
    echo "📋 权限状态:"
    if grep -q "@require_permission" app/api/v1/models.py 2>/dev/null; then
        echo -e "  ${GREEN}✓${NC} RBAC权限已启用"
    else
        echo -e "  ${YELLOW}⚠${NC} RBAC权限未启用（部分启用）"
    fi

    # 检查功能完成度
    echo ""
    echo "📋 功能完成度:"
    mysql -u root medical_ai -e "
        SELECT
            '模型管理' as 模块, COUNT(*) as 数量
        FROM t_model_info
        UNION ALL
        SELECT
            '训练任务', COUNT(*)
        FROM t_training_task
        UNION ALL
        SELECT
            '评估任务', COUNT(*)
        FROM t_evaluation_task
        UNION ALL
        SELECT
            '部署管理', COUNT(*)
        FROM t_model_deployment
    " 2>/dev/null || echo "  数据库连接失败"

    # 测试API健康状态
    echo ""
    echo "📋 API状态:"
    if curl -s http://localhost:8000/health | grep -q "healthy"; then
        echo -e "  ${GREEN}✓${NC} 后端服务运行中"
    else
        echo -e "  ${RED}✗${NC} 后端服务未运行"
    fi

    if curl -s http://localhost:3000 > /dev/null; then
        echo -e "  ${GREEN}✓${NC} 前端服务运行中"
    else
        echo -e "  ${YELLOW}⚠${NC} 前端服务未运行"
    fi

    echo ""
    echo "=========================================="
}

# 主循环
while true; do
    show_menu
    read -r choice

    case $choice in
        1)
            run_v11
            ;;
        2)
            echo ""
            echo "V1.2 实施脚本开发中..."
            echo ""
            ;;
        3)
            echo ""
            echo "V2.0 实施脚本开发中..."
            echo ""
            ;;
        4)
            echo ""
            echo "V2.1 实施脚本开发中..."
            echo ""
            ;;
        5)
            echo ""
            echo "V3.0 实施脚本开发中..."
            echo ""
            ;;
        6)
            echo ""
            echo "全自动执行模式..."
            echo "这将依次执行 V1.1 → V3.0 的所有步骤"
            echo "预计总耗时：19周"
            echo ""
            echo -n "确认开始？(y/N): "
            read -r confirm
            if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
                run_v11
                # 继续其他版本...
            else
                echo "已取消"
            fi
            ;;
        7)
            check_status
            ;;
        0)
            echo ""
            echo "退出"
            echo ""
            exit 0
            ;;
        *)
            echo ""
            echo -e "${RED}无效选项，请重新选择${NC}"
            echo ""
            ;;
    esac
done
