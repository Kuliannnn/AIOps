# 真实评估功能使用指南

## 📋 概述

医保AI平台支持两种评估模式：

1. **模拟评估**（默认）- 快速演示，数据为模拟生成
2. **真实评估**（需启用）- 真实模型推理，准确评估模型性能

## 🔄 评估模式对比

| 特性 | 模拟评估 | 真实评估 |
|------|---------|---------|
| **速度** | 快（~5秒） | 慢（取决于数据集大小） |
| **数据** | 模拟生成 | 真实模型推理 |
| **准确性** | 假数据 | 真实评估指标 |
| **依赖** | 无额外依赖 | PyTorch + Transformers |
| **GPU加速** | 不需要 | 支持MPS（Apple Silicon） |
| **适用场景** | 演示、测试 | 生产环境、模型对比 |

## 🚀 启用真实评估

### 方法1：使用启动脚本（推荐）

```bash
cd backend
./start_with_real_eval.sh
```

### 方法2：手动设置环境变量

```bash
cd backend

# 设置环境变量
export USE_MPS_TRAINING=true

# 启动服务器
python -m uvicorn app.main:app --reload
```

### 方法3：在代码中设置（开发环境）

在 `.env` 文件中添加：
```bash
USE_MPS_TRAINING=true
```

## 📦 前置要求

真实评估需要安装以下依赖：

```bash
pip install torch transformers datasets scikit-learn
```

**各平台PyTorch安装**：
- **CPU版本**：`pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu`
- **Apple Silicon (M1/M2)**：`pip install torch torchvision torchaudio`
- **NVIDIA GPU**：`pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118`

## 🔍 查看评估模式

启动后端后，查看日志输出：

**启用真实评估**：
```
✅ MPS真实评估已启用（Apple Silicon GPU加速）
```

**使用模拟评估**：
```
ℹ️ 使用模拟评估模式（可通过环境变量USE_MPS_TRAINING=true启用真实评估）
⚠️ MPS不可用，将使用模拟评估
```

## 📊 评估结果说明

### 模拟评估结果
- **固定指标**：Accuracy ~85-95%
- **假数据**：用于演示和测试
- **快速完成**：约5秒

### 真实评估结果
- **真实指标**：基于模型实际推理
- **详细报告**：包含混淆矩阵、ROC/AUC、PR曲线
- **可重现**：相同输入产生相同输出
- **支持多指标**：
  - Accuracy（准确率）
  - Precision（精确率）
  - Recall（召回率）
  - F1 Score
  - 混淆矩阵
  - ROC曲线和AUC
  - PR曲线和AP

## ⚠️ 常见问题

### 1. 启动真实评估后仍然使用模拟？

**原因**：PyTorch未安装或MPS不可用

**解决**：
```bash
# 检查PyTorch
python -c "import torch; print(torch.__version__)"

# 检查MPS
python -c "import torch; print('MPS:', torch.backends.mps.is_available())"
```

### 2. 真实评估报错：模型文件不存在

**原因**：模型文件路径不正确或文件不存在

**解决**：
- 确保模型已上传到系统
- 检查模型路径：`backend/uploads/models/`
- 模型必须包含：`config.json`、`model.safetensors`或`pytorch_model.bin`

### 3. 真实评估报错：数据集格式错误

**原因**：数据集格式不符合要求

**解决**：
- 数据集必须是JSONL、CSV或JSON格式
- 必须包含 `text` 字段和 `label` 字段（用于分类任务）
- 检查数据集预览功能

### 4. 评估速度太慢

**原因**：数据集过大或使用CPU

**解决**：
- 减少评估样本数
- 使用GPU加速（MPS或CUDA）
- 使用采样评估

## 💡 推荐使用场景

### 使用模拟评估
- ✅ 快速演示系统功能
- ✅ 测试前端界面
- ✅ 开发和调试
- ✅ 不需要安装PyTorch

### 使用真实评估
- ✅ 生产环境评估
- ✅ 模型性能对比
- ✅ 生成评估报告
- ✅ 论文/文档数据
- ✅ 模型选型和优化

## 📝 评估报告查看

无论使用哪种评估模式，评估结果都会保存到数据库：

1. 在评估任务列表中点击"详情"
2. 查看评估指标和报告
3. **真实评估额外提供**：
   - 混淆矩阵
   - ROC曲线
   - PR曲线
   - Kappa系数
   - 详细统计信息

## 🔧 切换评估模式

随时可以通过环境变量切换：

```bash
# 启用真实评估
export USE_MPS_TRAINING=true

# 禁用真实评估（使用模拟）
export USE_MPS_TRAINING=false

# 重启服务器
python -m uvicorn app.main:app --reload
```

## 📚 更多信息

- [真实训练准备指南](../真实训练准备指南.md)
- [支持格式说明](../SUPPORTED_FORMATS.md)
- [API文档](http://localhost:8000/docs)
