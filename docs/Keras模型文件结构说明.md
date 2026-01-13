# Keras模型文件结构说明

## .keras 文件格式

### 什么是 .keras 文件？

`.keras` 是 Keras 3.x 引入的新格式，是官方推荐的模型保存格式。它本质上是一个 **ZIP 压缩包**，包含模型的所有信息。

### 文件结构

下载的 `.keras` 文件解压后包含以下3个文件：

```
model_name.keras
├── metadata.json          # 模型元数据
├── config.json            # 模型配置（架构）
└── model.weights.h5       # 模型权重
```

#### 1. metadata.json (64 bytes)

**内容**: 模型的元数据信息

**示例**:
```json
{
  "keras_version": "3.0.0",
  "date_saved": "2025-07-03@20:23:45",
  "model_format": "keras_v3"
}
```

**说明**:
- `keras_version`: 保存模型时使用的Keras版本
- `date_saved`: 保存时间
- `model_format`: 格式标识

#### 2. config.json (2508 bytes)

**内容**: 模型的完整架构配置

**示例**:
```json
{
  "class_name": "Sequential",
  "config": {
    "name": "sequential",
    "layers": [
      {
        "class_name": "InputLayer",
        "config": {
          "batch_input_shape": [null, 784],
          "dtype": "float32",
          "sparse": false
        }
      },
      {
        "class_name": "Dense",
        "config": {
          "units": 128,
          "activation": "relu",
          "use_bias": true
        }
      },
      {
        "class_name": "Dropout",
        "config": {
          "rate": 0.2
        }
      },
      {
        "class_name": "Dense",
        "config": {
          "units": 10,
          "activation": "softmax",
          "use_bias": true
        }
      }
    ]
  }
}
```

**说明**:
- 完整描述模型架构
- 包含所有层的类型和参数
- 可以用来重建模型结构（无需权重）

#### 3. model.weights.h5 (20KB+)

**内容**: 模型的训练权重

**说明**:
- HDF5格式存储
- 包含所有层的权重矩阵
- 通常占文件大小的90%以上

## 为什么是ZIP格式？

### 优点

1. **跨平台兼容**
   - ZIP是通用格式，所有系统都支持
   - 不依赖特殊工具

2. **压缩效率高**
   - 比单个HDF5文件更小
   - 文本文件（JSON）被压缩

3. **完整保存**
   - 架构 + 权重 + 优化器状态
   - 训练配置等元数据

4. **易于查看**
   - 可以解压查看配置
   - 便于调试和验证

5. **跨后端支持**
   - TensorFlow
   - JAX
   - PyTorch (通过Keras)

### 与 .h5 格式对比

| 特性 | .keras | .h5 |
|------|--------|-----|
| 格式 | ZIP | HDF5 |
| Keras版本 | 3.x+ | 2.x/3.x |
| 跨后端 | ✅ | ❌ (仅TF) |
| 可读性 | ✅ 可解压 | ❌ 二进制 |
| 压缩率 | ⭐ 更高 | 中等 |
| 文件大小 | ⭐ 更小 | 较大 |
| 工具支持 | 通用 | 需HDF5 |

## 下载功能说明

### 前端下载逻辑

**文件**: [frontend/src/pages/Model/index.tsx:131-166](frontend/src/pages/Model/index.tsx:131-166)

```typescript
const handleDownloadFile = async (modelId: number, modelName: string) => {
  // 使用fetch API下载
  const response = await fetch(`/api/v1/models/${modelId}/download`, {
    headers: {
      'Authorization': `Bearer ${localStorage.getItem('token')}`
    }
  });

  // 从响应头获取原始文件名
  let filename = `${modelName}.bin`;
  const contentDisposition = response.headers.get('content-disposition');
  if (contentDisposition) {
    const match = contentDisposition.match(/filename=([^;]+)/);
    if (match) {
      filename = match[1].replace(/['"]/g, '');
    }
  }

  // 创建下载链接
  const blob = await response.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;  // 使用原始文件名
  a.click();
};
```

**改进点**:
- ✅ 从响应头获取原始文件名
- ✅ 保持文件扩展名（.keras, .h5, .pt等）
- ✅ 不再硬编码为 `.bin`

### 后端下载逻辑

**文件**: [backend/app/api/v1/models.py:309-349](backend/app/api/v1/models.py:309-349)

```python
@router.get("/{model_id}/download")
async def download_model_file(model_id: int, ...):
    # 获取模型文件路径
    file_path = Path(model.file_path)

    # 提取原始文件名
    filename = file_path.name  # 例如: 19_model_cls.keras

    # 返回文件
    return FileResponse(
        path=str(file_path),
        filename=filename,  # 设置正确的文件名
        media_type='application/octet-stream'
    )
```

**响应头**:
```
Content-Disposition: attachment; filename="19_model_cls.keras"
Content-Type: application/octet-stream
```

## 使用下载的模型

### 方法1: 直接加载（推荐）

```python
from tensorflow import keras

# 加载完整的.keras文件
model = keras.models.load_model('downloaded_model.keras')

# 查看模型结构
model.summary()

# 使用模型进行预测
predictions = model.predict(X_test)
```

### 方法2: 查看配置

```bash
# 解压文件
unzip downloaded_model.keras -d model_dir

# 查看配置
cat model_dir/config.json | python -m json.tool

# 查看元数据
cat model_dir/metadata.json | python -m json.tool
```

### 方法3: 分离加载

```python
import json
import h5py
from tensorflow import keras

# 读取配置
with open('model_dir/config.json', 'r') as f:
    config = json.load(f)

# 重建模型架构
model = keras.models.model_from_json(config)

# 加载权重
model.load_weights('model_dir/model.weights.h5')
```

## 验证下载的文件

### 检查文件完整性

```bash
# 1. 检查文件类型
file downloaded_model.keras
# 输出: Zip data, at least v2.0 to extract

# 2. 查看压缩内容
unzip -l downloaded_model.keras
# 输出:
# Archive:  downloaded_model.keras
#   Length  Date    Time    Name
#    ------- ----    ----    ----
#        64  ...     metadata.json
#      2508  ...     config.json
#     20280  ...     model.weights.h5
#    -------                     -------
#     22852                     3 files

# 3. 解压验证
unzip -t downloaded_model.keras
# 输出: No errors detected in compressed data

# 4. 查看JSON配置
unzip -p downloaded_model.keras config.json | jq .
```

### Python验证

```python
import zipfile
import json

# 打开.keras文件（实际是ZIP）
with zipfile.ZipFile('downloaded_model.keras', 'r') as zip:
    # 列出文件
    print("文件列表:", zip.namelist())

    # 读取元数据
    with zip.open('metadata.json') as f:
        metadata = json.load(f)
        print("Keras版本:", metadata['keras_version'])

    # 读取配置
    with zip.open('config.json') as f:
        config = json.load(f)
        print("层数量:", len(config['config']['layers']))
```

## 常见问题

### Q1: 下载后为什么是ZIP文件？

**答**: `.keras` 格式就是ZIP压缩包！这是正常的。

- Keras 3.x使用ZIP作为容器格式
- 包含3个文件：metadata.json, config.json, model.weights.h5
- 可以直接用 `keras.models.load_model()` 加载
- 也可以解压查看内部结构

### Q2: 能否在浏览器中直接解压？

**答**: 不能也不需要。

- `.keras` 文件应该直接加载到Keras
- 浏览器不需要解压
- Python代码会自动处理ZIP格式

### Q3: 如何转换为.h5格式？

**答**: 加载后重新保存：

```python
from tensorflow import keras

# 加载.keras
model = keras.models.load_model('model.keras')

# 保存为.h5
model.save('model.h5')
```

### Q4: 文件大小是否正常？

**答**: 是的，取决于模型复杂度。

**示例模型**:
- 简单模型: ~20KB
- 中型模型: ~500KB
- 大型模型: ~100MB+
- 预训练模型: ~500MB+

**影响因素**:
- 层数和神经元数量
- 权重精度（float32 vs float16）
- 是否包含优化器状态
- 是否压缩

### Q5: 下载的文件名不正确？

**答**: 已修复！

现在下载的文件会保留原始文件名：
- `model_cls.keras` → 下载为 `model_cls.keras` ✅
- `bert-base.bin` → 下载为 `bert-base.bin` ✅
- `resnet.pt` → 下载为 `resnet.pt` ✅

而不是强制改为 `.bin` ❌

## 安全说明

### ZIP炸弹风险

**问题**: 恶意的`.keras`文件可能包含巨大的压缩文件。

**防护**:
- 服务器端验证文件大小（最大500MB）
- 使用Keras官方API加载（有安全检查）
- 不要用unzip直接解压未知来源的文件

### 代码注入风险

**问题**: `config.json` 可能包含恶意配置。

**防护**:
- 只从可信来源下载模型
- 检查`config.json`内容
- 使用沙盒环境加载未知模型

## 实际示例

### 示例1: 加载下载的分类模型

```python
from tensorflow import keras
import numpy as np

# 1. 加载模型
model = keras.models.load_model('19_model_cls.keras')

# 2. 查看结构
model.summary()
# 输出:
# Model: "sequential"
# _________________________________________________________________
#  Layer (type)                Output Shape              Param #
# =================================================================
#  dense (Dense)               (None, 128)               100480
#  dropout (Dropout)           (None, 128)               0
#  dense_1 (Dense)             (None, 10)                1290
# =================================================================
# Total params: 101770 (397.54 KB)

# 3. 准备测试数据
X_test = np.random.rand(10, 784)

# 4. 预测
predictions = model.predict(X_test)
print("预测结果:", predictions.argmax(axis=1))
```

### 示例2: 转换格式

```python
from tensorflow import keras

# .keras → .h5
model_keras = keras.models.load_model('model.keras')
model_keras.save('model.h5')

# .h5 → .keras
model_h5 = keras.models.load_model('model.h5')
model_h5.save('model.keras')
```

### 示例3: 提取权重和配置

```bash
# 解压.keras文件
unzip model.keras -d model_extracted

# 查看配置
cat model_extracted/config.json | jq .

# 只加载配置（不含权重）
python -c "
import json
from tensorflow import keras

with open('model_extracted/config.json') as f:
    config = json.load(f)

model = keras.models.model_from_json(config)
model.summary()
"
```

## 总结

### ✅ 正常的.keras文件结构

```
model.keras (ZIP压缩包)
├── metadata.json (元数据)
├── config.json (模型架构)
└── model.weights.h5 (训练权重)
```

### ✅ 下载功能已完善

- 保持原始文件名
- 支持所有格式（.keras, .h5, .pt, .bin等）
- 正确的Content-Type和文件头

### ✅ 使用方式

```python
# 最简单的方式
from tensorflow import keras
model = keras.models.load_model('downloaded_model.keras')
```

### 📚 相关文档

- [Keras模型上传支持修复](Keras模型上传支持修复.md)
- [Keras和Parquet支持更新](Keras和Parquet支持更新.md)
- [Keras官方文档](https://keras.io/guides/saving_and_loading/)

---

**最后更新**: 2026-01-07
**测试文件**: `19_model_cls.keras` (23KB)
**包含**: metadata.json (64B) + config.json (2508B) + model.weights.h5 (20KB)
