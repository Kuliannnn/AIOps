# Keras框架和Parquet格式支持更新

## 更新内容

### ✅ 1. Keras框架完整支持

**文件**: [`backend/app/services/notebook_executor.py`](backend/app/services/notebook_executor.py:1)

#### 导入库生成
```python
elif framework == "keras":
    return [
        "import tensorflow as tf\n",
        "from tensorflow import keras\n",
        "from tensorflow.keras import layers\n",
        # ... 完整的Keras导入
    ]
```

#### 模型构建
自动生成Sequential模型:
- Embedding层
- LSTM层(支持多层)
- Dense全连接层
- Dropout正则化
- Softmax输出层

#### 训练配置
- 自动添加ModelCheckpoint回调(保存最佳模型)
- 自动添加EarlyStopping回调(patience=3)
- 支持验证集评估
- 训练历史记录

#### 模型保存
- 保存为`.keras`格式(Keras 3.x推荐格式)
- 保存训练信息JSON

### ✅ 2. TensorFlow框架增强

#### 分布式训练
```python
strategy = tf.distribute.MirroredStrategy()
with strategy.scope():
    model = TFAutoModelForCausalLM.from_pretrained(MODEL_PATH)
```

- 自动检测可用GPU
- 多GPU并行训练
- 使用SavedModel格式保存

### ✅ 3. Parquet数据格式支持

**文件**: [`backend/app/services/notebook_executor.py`](backend/app/services/notebook_executor.py:538)

#### 数据加载
```python
elif data_format == "parquet":
    return [
        "import pandas as pd\n",
        "df = pd.read_parquet(DATASET_PATH)\n",
        "train_data = df.to_dict('records')\n",
        "print(f'数据集大小: {len(train_data)} 条')\n",
        "print(f'列名: {df.columns.tolist()}')\n",
        "print(f'数据形状: {df.shape}')\n"
    ]
```

#### Parquet优势
- **高压缩比**: 比CSV/JSON节省50-80%存储空间
- **快速读取**: 列式存储,只读取需要的列
- **大规模支持**: 适合GB级别数据集
- **类型保留**: 保留数据类型信息
- **并行处理**: 支持多线程读取

### ✅ 4. TXT格式支持

新增TXT纯文本格式加载:
```python
elif data_format == "txt":
    return [
        "with open(DATASET_PATH, 'r', encoding='utf-8') as f:\n",
        "    lines = f.readlines()\n",
        "train_data = [{'text': line.strip()} for line in lines if line.strip()]\n"
    ]
```

### ✅ 5. 依赖更新

**文件**: [`backend/requirements.txt`](backend/requirements.txt:47)

新增依赖:
```
pyarrow==14.0.0  # Parquet支持
tensorboard==2.15.0  # TensorFlow日志支持
```

## 使用示例

### Keras训练任务

```python
POST /api/v1/training/tasks
{
    "task_name": "医保文本分类-Keras",
    "model_id": 1,
    "dataset_id": 1,
    "algorithm": "full",
    "framework": "keras",  # 使用Keras框架
    "model_type": "text_classification",
    "data_format": "jsonl",
    "device_type": "gpu",
    "hyperparameters": {
        "epochs": 10,
        "batch_size": 32,
        "learning_rate": 0.001
    }
}
```

自动生成的模型架构:
```python
model = Sequential([
    Embedding(10000, 128),
    LSTM(64, return_sequences=True),
    LSTM(32),
    Dense(64, activation='relu'),
    Dropout(0.5),
    Dense(num_classes, activation='softmax')
])
```

### Parquet数据集使用

1. **准备Parquet数据**:
```python
import pandas as pd

# 创建DataFrame
df = pd.DataFrame({
    'text': ['医保政策咨询', '药品报销问题', '医保卡办理'],
    'label': [0, 1, 0]
})

# 保存为Parquet
df.to_parquet('medical_insurance.parquet', index=False)
```

2. **上传数据集并创建训练任务**:
```python
POST /api/v1/training/tasks
{
    "task_name": "使用Parquet数据训练",
    "model_id": 1,
    "dataset_id": 1,  # 指向Parquet文件
    "algorithm": "lora",
    "framework": "pytorch",
    "data_format": "parquet",  # 使用Parquet格式
    "device_type": "gpu"
}
```

## 框架对比

| 特性 | PyTorch | TensorFlow | Keras |
|------|---------|------------|-------|
| LoRA支持 | ✅ | ❌ | ❌ |
| QLoRA支持 | ✅ | ❌ | ❌ |
| 分布式训练 | ✅ DDP | ✅ MirroredStrategy | ❌ |
| 模型保存 | save_pretrained | SavedModel | .keras |
| 易用性 | 中等 | 中等 | ⭐最简单 |
| 灵活性 | ⭐最高 | 高 | 中等 |
| 适用场景 | 研究/生产 | 生产 | 快速原型 |

**推荐选择:**
- **Keras**: 初学者、快速实验、标准CNN/LSTM
- **TensorFlow**: 多GPU训练、TF Serving部署
- **PyTorch**: 最新算法研究、LoRA/QLoRA微调

## 数据格式对比

| 格式 | 大小 | 读取速度 | 适用场景 |
|------|------|----------|----------|
| JSONL | 大 | 慢 | 流式处理、日志数据 |
| JSON | 大 | 慢 | 小数据集、配置文件 |
| CSV | 中 | 中 | 表格数据、Excel兼容 |
| TXT | 小 | 快 | 纯文本、预训练数据 |
| Parquet | ⭐小 | ⭐快 | ⭐大规模数据集 |

**Parquet最佳实践:**
- 数据量 > 100MB: 优先使用Parquet
- 需要快速查询: Parquet(列式读取)
- 需要压缩存储: Parquet(高压缩比)
- 多人协作: Parquet(保留数据类型)

## 技术实现细节

### Keras模型架构生成

根据`model_type`自动选择架构:

1. **text_classification**: LSTM + Dense
2. **text_generation**: LSTM/GRU
3. **question_answering**: 双向LSTM
4. **summarization**: Seq2Seq
5. **translation**: Transformer

### Parquet数据流程

```
Parquet文件
    ↓
pandas.read_parquet()
    ↓
DataFrame
    ↓
to_dict('records')
    ↓
List[Dict] (训练数据)
```

### 回调函数说明

**ModelCheckpoint**:
- 监控验证集loss
- 只保存最佳模型
- 保存路径: `checkpoints/task_{id}/best_model.keras`

**EarlyStopping**:
- 监控验证集loss
- patience=3 (3轮无改善就停止)
- restore_best_weights=True (恢复最佳权重)

## 测试验证

### Keras训练测试
```bash
# 创建Keras训练任务
curl -X POST http://localhost:8000/api/v1/training/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "task_name": "Keras测试",
    "framework": "keras",
    "model_type": "text_classification",
    ...
  }'

# 查看训练进度
curl http://localhost:8000/api/v1/training/tasks/{id}
```

### Parquet数据测试
```python
# 生成测试数据
import pandas as pd
df = pd.DataFrame({
    'text': ['测试文本1', '测试文本2', '测试文本3'],
    'label': [0, 1, 0]
})
df.to_parquet('test.parquet')

# 上传到系统
# 创建训练任务时指定data_format="parquet"
```

## 更新文档

- ✅ 训练功能使用指南已更新
- ✅ 添加Keras框架详细说明
- ✅ 添加Parquet格式使用示例
- ✅ 添加框架对比表
- ✅ 添加数据格式对比表

## 后续优化建议

1. **Keras优化**:
   - 支持自定义模型架构
   - 添加更多预训练模型
   - 支持Tuner超参数优化

2. **Parquet优化**:
   - 支持分区Parquet
   - 支持Parquet文件压缩选项
   - 添加数据预处理管道

3. **其他框架**:
   - 添加JAX框架支持
   - 添加ONNX格式支持

## 总结

现在平台支持:
- ✅ **4个训练框架**: PyTorch, TensorFlow, Keras, Transformers
- ✅ **5种数据格式**: JSONL, JSON, CSV, TXT, Parquet
- ✅ **3种训练算法**: Full, LoRA, QLoRA
- ✅ **3种设备类型**: GPU, CPU, MPS
- ✅ **5种模型类型**: 文本生成、分类、问答、摘要、翻译

满足从快速原型(Keras)到前沿研究(PyTorch+LoRA)的各种需求!🎉
