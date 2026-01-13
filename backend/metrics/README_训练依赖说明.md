# 真实训练环境配置说明

## 问题说明

目前训练任务启动后立即失败,原因是缺少训练所需的依赖包。

## 解决方案

### 方案1: 安装完整训练依赖(推荐,用于真实训练)

在项目根目录执行:

```bash
# 激活虚拟环境
source venv/bin/activate

# 安装训练依赖
pip install papermill==2.6.0 nbformat==5.10.4 nbconvert==7.16.4
pip install transformers==4.35.0 peft==0.7.1 accelerate==0.24.0
pip install datasets==2.14.0
```

### 方案2: 使用模拟训练(快速测试,无需GPU)

修改 `/backend/app/api/v1/training.py` 第13行:

```python
# 从
from app.services.training_executor import training_executor

# 改为
from app.services.training_executor_v2 import TrainingExecutorV2
training_executor = TrainingExecutorV2()
```

## 真实训练要求

### 1. 硬件要求
- **GPU**: NVIDIA GPU (8GB+ VRAM) 或 Apple Silicon (M1/M2/M3)
- **内存**: 16GB+ RAM
- **磁盘**: 50GB+ 可用空间

### 2. 软件要求
- Python 3.8+
- CUDA 11.8+ (NVIDIA GPU)
- PyTorch 2.0+

### 3. 模型要求
- 需要预训练模型文件(如: Llama、Qwen、Baichuan等)
- 模型需要已注册到系统中
- 数据集需要已上传并验证格式

## 当前状态

- ✅ 状态值已修复(待训练=1, 训练中=2, 已完成=3, 失败=4, 已取消=5)
- ✅ 前端自动刷新已添加(每3秒)
- ✅ 删除任务可重用名称
- ⏳ 训练依赖安装中...
- ⏳ 真实训练功能测试

## 下一步

1. 等待依赖安装完成
2. 重启后端服务
3. 创建新训练任务测试

## 训练数据格式要求

训练脚本支持以下数据格式:

1. **JSONL** (推荐)
```json
{"text": "训练文本1"}
{"text": "训练文本2"}
```

2. **JSON**
```json
[
  {"text": "训练文本1"},
  {"text": "训练文本2"}
]
```

3. **CSV**
```csv
text
训练文本1
训练文本2
```

## 常见问题

### Q: 训练立即失败?
A: 检查模型文件和数据集文件是否存在,路径是否正确

### Q: 训练没有GPU怎么办?
A: 可以使用CPU训练,但速度会很慢。建议使用小模型和少轮次

### Q: 如何查看训练日志?
A: 训练日志保存在 `backend/notebooks/outputs/task_{id}_output.ipynb`
