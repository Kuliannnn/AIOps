#!/bin/bash
# 启动后端服务器 - 启用真实评估功能

echo "🚀 启动医保AI平台后端（真实评估模式）"
echo "=================================="

# 设置环境变量
export USE_MPS_TRAINING=true

echo "✅ 环境变量设置:"
echo "   USE_MPS_TRAINING=$USE_MPS_TRAINING"

# 检查Python依赖
echo ""
echo "📦 检查PyTorch..."
if python -c "import torch; print('PyTorch版本:', torch.__version__); print('MPS可用:', torch.backends.mps.is_available())" 2>/dev/null; then
    echo "✅ PyTorch已安装"
else
    echo "❌ PyTorch未安装，将使用模拟评估模式"
    echo "   安装命令: pip install torch transformers datasets scikit-learn"
fi

echo ""
echo "🚀 启动FastAPI服务器..."
echo "   后端地址: http://localhost:8000"
echo "   API文档: http://localhost:8000/docs"
echo ""

# 启动服务器
cd "$(dirname "$0")"
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
