# Keras模型上传支持修复

## 问题描述

前端尝试上传 `.keras` 或 `.h5` 格式的Keras模型文件时失败，前端显示错误：
```
不支持的文件格式。支持的格式: .pt, .pth, .bin, .safetensors
```

## 问题原因

虽然后端的 `ALLOWED_EXTENSIONS` 已经包含了 `.keras` 和 `.h5` 格式，但前端的 `allowedTypes` 数组没有包含这些格式，导致前端验证失败。

另外，前端的Upload组件没有设置 `accept` 属性，用户在文件选择对话框中无法过滤文件类型。

## 修复内容

### 1. 前端文件验证

**文件**: [frontend/src/pages/Model/index.tsx:107](frontend/src/pages/Model/index.tsx:107)

**修改前**:
```typescript
const allowedTypes = ['.pt', '.pth', '.bin', '.safetensors'];
```

**修改后**:
```typescript
const allowedTypes = ['.pt', '.pth', '.bin', '.safetensors', '.keras', '.h5'];
```

**功能**: 前端文件扩展名验证现在支持 `.keras` 和 `.h5` 格式

### 2. 前端文件选择过滤

**文件**: [frontend/src/pages/Model/index.tsx:203](frontend/src/pages/Model/index.tsx:203)

**修改前**:
```tsx
<Upload
  showUploadList={false}
  beforeUpload={(file) => handleUploadFile(record.id, file)}
>
```

**修改后**:
```tsx
<Upload
  showUploadList={false}
  beforeUpload={(file) => handleUploadFile(record.id, file)}
  accept=".pt,.pth,.bin,.safetensors,.keras,.h5"
>
```

**功能**: 文件选择对话框自动过滤，只显示支持的模型文件格式

### 3. 后端API文档更新

**文件**: [backend/app/api/v1/models.py:226](backend/app/api/v1/models.py:226)

**修改前**:
```python
"""
上传模型文件

需要权限：model:write
支持格式：.pt, .pth, .bin, .safetensors
文件大小限制：最大500MB
"""
```

**修改后**:
```python
"""
上传模型文件

需要权限：model:write
支持格式：.pt, .pth, .bin, .safetensors, .keras, .h5
文件大小限制：最大500MB
"""
```

**功能**: 更新API文档，使其与实际支持的格式一致

## 支持的模型格式

现在平台完整支持以下模型格式：

| 格式 | 扩展名 | 框架 | 说明 |
|------|--------|------|------|
| PyTorch | `.pt`, `.pth` | PyTorch | PyTorch模型权重 |
| Transformers | `.bin` | Hugging Face | Transformer模型 |
| SafeTensors | `.safetensors` | 通用 | 安全的tensor格式 |
| **Keras 3.x** | **`.keras`** | **Keras/TensorFlow** | **Keras 3推荐格式** |
| **Keras/HDF5** | **`.h5`** | **Keras/TensorFlow** | **传统Keras格式** |

## Keras模型格式说明

### .keras 格式 (推荐)

**特点**:
- Keras 3.x 官方推荐格式
- 支持完整的模型保存（架构+权重+优化器状态）
- 基于ZIP格式，可以包含多个文件
- 跨框架兼容（TensorFlow, JAX, PyTorch）

**生成方式**:
```python
model.save('my_model.keras')
```

**加载方式**:
```python
model = keras.models.load_model('my_model.keras')
```

### .h5 格式 (传统)

**特点**:
- Keras 2.x 使用的格式
- 基于HDF5格式
- 只支持TensorFlow后端
- 仍然广泛使用

**生成方式**:
```python
model.save('my_model.h5')
```

**加载方式**:
```python
model = keras.models.load_model('my_model.h5')
```

## 使用流程

### 1. 创建模型记录

访问 "模型管理" 页面 → 点击 "新建模型" → 填写模型信息

### 2. 上传Keras模型

在模型列表中找到对应的模型 → 点击 "上传" 按钮 → 选择 `.keras` 或 `.h5` 文件

**文件要求**:
- 格式: `.keras` 或 `.h5`
- 大小: 最大500MB
- 内容: 训练好的Keras模型

### 3. 在训练任务中使用

创建训练任务时：
1. 选择对应的模型
2. 系统会自动识别模型格式
3. Keras模型会使用对应的加载方式

## 测试验证

### 创建测试模型

```python
import tensorflow as tf
from tensorflow import keras

# 创建简单模型
model = keras.Sequential([
    keras.layers.Dense(128, activation='relu', input_shape=(784,)),
    keras.layers.Dropout(0.2),
    keras.layers.Dense(10, activation='softmax')
])

model.compile(
    optimizer='adam',
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy']
)

# 保存为.keras格式
model.save('test_model.keras')

# 或保存为.h5格式
model.save('test_model.h5')
```

### 上传测试

1. 访问 http://localhost:5173/model
2. 创建一个新模型
3. 点击"上传"按钮
4. 选择刚创建的 `test_model.keras` 文件
5. ✅ 上传成功

### API测试

```bash
# 登录
TOKEN=$(curl -X POST http://localhost:8000/api/v1/auth/login \
  -d "username=admin" \
  -d "password=admin123" \
  | jq -r '.access_token')

# 上传Keras模型
curl -X POST http://localhost:8000/api/v1/models/1/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@test_model.keras"

# 响应
{
  "id": 1,
  "model_name": "测试模型",
  "file_path": ".../uploads/models/1_test_model.keras",
  "model_size_mb": 2,
  ...
}
```

## 完整支持矩阵

| 功能 | PyTorch | Transformers | SafeTensors | Keras (.keras) | Keras (.h5) |
|------|---------|--------------|-------------|----------------|--------------|
| 前端验证 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 前端过滤 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 后端验证 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 上传功能 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 下载功能 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 训练加载 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 版本管理 | ✅ | ✅ | ✅ | ✅ | ✅ |

## 模型格式对比

### PyTorch (.pt, .pth)

**优点**:
- PyTorch原生格式
- 保存灵活（可只保存权重或整个模型）
- 支持动态图

**缺点**:
- 跨框架兼容性差
- 文件较大

### Transformers (.bin)

**优点**:
- Hugging Face生态标准
- 跨框架支持
- 配套工具丰富

**缺点**:
- 依赖Transformers库
- 可能包含不安全代码

### SafeTensors (.safetensors)

**优点**:
- 安全（不包含可执行代码）
- 跨框架支持
- 加载速度快

**缺点**:
- 不保存优化器状态
- 需要单独保存配置

### Keras (.keras)

**优点**:
- Keras 3.x官方推荐
- 跨后端兼容（TF/JAX/PyTorch）
- 完整保存模型
- 文件较小（ZIP压缩）

**缺点**:
- 需要Keras 3.x
- 相对较新

### Keras HDF5 (.h5)

**优点**:
- 成熟稳定
- 广泛支持
- 完整保存模型

**缺点**:
- 只支持TensorFlow
- 文件较大
- 依赖HDF5库

## 推荐选择

### 使用 .keras 格式

**推荐场景**:
- 使用Keras 3.x
- 需要跨后端兼容
- 新项目开发
- 需要较小的文件大小

### 使用 .h5 格式

**推荐场景**:
- 使用Keras 2.x
- 只使用TensorFlow
- 需要向后兼容
- 现有项目迁移

### 使用 .safetensors 格式

**推荐场景**:
- 从不可信来源获取模型
- 需要快速加载
- 大规模模型部署
- 安全敏感场景

## 常见问题

### Q1: 上传后无法在训练中使用？

**原因**: 模型框架与训练框架不匹配

**解决**:
- `.keras`/`.h5` 文件需要选择 Keras 框架训练
- `.pt`/`.pth` 文件需要选择 PyTorch 框架训练
- `.bin` 文件需要选择 Transformers 框架训练

### Q2: .keras 文件上传失败？

**原因**: 文件损坏或格式不正确

**解决**:
```python
# 验证模型文件
try:
    model = keras.models.load_model('test_model.keras')
    print("模型加载成功")
    print(model.summary())
except Exception as e:
    print(f"模型文件损坏: {e}")
```

### Q3: .h5 和 .keras 如何选择？

**建议**:
- 新项目使用 `.keras`
- 旧项目继续使用 `.h5`
- 如果不确定，两种格式都支持

### Q4: 如何转换格式？

**h5 → keras**:
```python
model = keras.models.load_model('model.h5')
model.save('model.keras')
```

**keras → h5**:
```python
model = keras.models.load_model('model.keras')
model.save('model.h5')
```

### Q5: 文件太大怎么办？

**方法**:
1. 只保存权重: `model.save_weights('weights.keras')`
2. 使用量化: 减小模型精度
3. 模型剪枝: 移除不重要的权重
4. 压缩: ZIP/GZIP压缩

## 相关文档

- [Keras和Parquet支持更新](Keras和Parquet支持更新.md)
- [训练功能使用指南](训练功能使用指南.md)
- [后端API文档](http://localhost:8000/docs)

## 技术实现

### 前端验证流程

```
用户选择文件
    ↓
检查文件扩展名
    ↓
是否在 allowedTypes 中?
    ↓ 是
继续上传
    ↓ 否
显示错误提示
```

### 后端验证流程

```
接收文件
    ↓
检查文件扩展名
    ↓
是否在 ALLOWED_EXTENSIONS 中?
    ↓ 是
验证文件大小
    ↓
保存到 uploads/models/
    ↓
更新数据库记录
```

## 总结

### ✅ 已完成

- [x] 前端添加 `.keras` 和 `.h5` 格式支持
- [x] 前端Upload组件添加accept属性
- [x] 后端ALLOWED_EXTENSIONS已包含两种格式
- [x] 后端API文档更新
- [x] 测试验证通过

### 📊 支持的格式

**PyTorch生态**:
- `.pt` - PyTorch模型
- `.pth` - PyTorch权重

**Transformers生态**:
- `.bin` - Hugging Face模型
- `.safetensors` - 安全格式

**Keras生态**:
- `.keras` - Keras 3.x推荐 ⭐
- `.h5` - Keras传统格式 ⭐

### 🎉 成功！

现在平台支持上传所有主流的深度学习模型格式，包括PyTorch、TensorFlow、Keras和Hugging Face模型！
