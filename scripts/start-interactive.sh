#!/bin/bash

###############################################################################
# 医保平台 - 启动所有服务 (交互式选择)
###############################################################################

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                                                              ║"
echo "║          医保AI平台 - 启动所有服务 (交互式)                  ║"
echo "║                                                              ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# 进入项目根目录
cd "/Users/raochiyue/Documents/codes/internship/医保平台"

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[0;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

###############################################################################
# 交互式选择
###############################################################################

echo -e "${CYAN}请选择训练模式:${NC}"
echo ""
echo "  1) 模拟训练 (快速，用于测试)"
echo "  2) ${GREEN}MPS真实训练${NC} (Apple Silicon GPU加速)"
echo "  3) 正常模式 (与之前一样)"
echo ""
read -p "请输入选项 [1-3]: " choice

case $choice in
    1)
        USE_MPS=false
        MODE_NAME="模拟训练"
        ;;
    2)
        USE_MPS=true
        MODE_NAME="MPS真实训练"
        ;;
    3)
        USE_MPS=false
        MODE_NAME="正常模式"
        ;;
    *)
        echo -e "${RED}无效选项，使用正常模式${NC}"
        USE_MPS=false
        MODE_NAME="正常模式"
        ;;
esac

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}您选择了:${NC} ${GREEN}$MODE_NAME${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

###############################################################################
# 启动后端
###############################################################################

echo -e "${BLUE}启动后端服务...${NC}"
echo ""

cd backend

# 激活虚拟环境
source venv/bin/activate

# 设置环境变量
export USE_MPS_TRAINING=$USE_MPS

if [ "$USE_MPS" = "true" ]; then
    echo -e "${GREEN}✅ MPS真实训练已启用${NC}"
else
    echo -e "${YELLOW}ℹ️ 使用模拟训练模式${NC}"
fi
echo ""

# 启动后端（后台运行）
echo "后端启动中... (端口 8000)"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > ../logs/backend.log 2>&1 &
BACKEND_PID=$!

echo -e "${GREEN}✅ 后端已启动 (PID: $BACKEND_PID)${NC}"
echo ""

# 等待后端启动
sleep 3

###############################################################################
# 启动前端
###############################################################################

echo -e "${BLUE}启动前端服务...${NC}"
echo ""

cd ../frontend

# 启动前端（后台运行）
echo "前端启动中... (端口 3000)"
npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!

echo -e "${GREEN}✅ 前端已启动 (PID: $FRONTEND_PID)${NC}"
echo ""

###############################################################################
# 显示访问信息
###############################################################################

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}服务已全部启动！${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}📱 前端访问地址:${NC}     http://localhost:3000"
echo -e "${GREEN}🔧 后端API文档:${NC}      http://localhost:8000/docs"
echo -e "${GREEN}❤️  后端健康检查:${NC}     http://localhost:8000/health"
echo ""

if [ "$USE_MPS" = "true" ]; then
    echo -e "${RED}🚀 MPS训练状态:${NC}       ${GREEN}已启用${NC}"
    echo -e "${RED}   使用Apple Silicon GPU进行真实训练${NC}"
else
    echo -e "${YELLOW}🎯 训练模式:${NC}         $MODE_NAME"
fi

echo ""
echo -e "${YELLOW}💡 提示:${NC}"
echo "   - 后端进程 PID: $BACKEND_PID"
echo "   - 前端进程 PID: $FRONTEND_PID"
echo "   - 日志文件: logs/backend.log, logs/frontend.log"
echo "   - 查看后端日志: tail -f logs/backend.log"
echo ""
echo -e "${YELLOW}🛑 停止服务:${NC}"
echo "   kill $BACKEND_PID  # 停止后端"
echo "   kill $FRONTEND_PID # 停止前端"
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# 保存PID到文件
echo "$BACKEND_PID" > ../logs/backend.pid
echo "$FRONTEND_PID" > ../logs/frontend.pid

echo -e "${GREEN}✅ 进程ID已保存到 logs/backend.pid 和 logs/frontend.pid${NC}"
echo ""

# 持续运行，等待Ctrl+C
trap "echo ''; echo '🛑 正在停止所有服务...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo '✅ 所有服务已停止'; exit 0" INT TERM

# 等待用户按Ctrl+C
echo -e "${YELLOW}按 Ctrl+C 停止所有服务${NC}"
echo ""
wait
