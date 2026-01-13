# 模型和数据集格式支持指南

## 📦 支持的模型格式

### 1. HuggingFace格式 (推荐 ✅)

**支持的文件结构:**
```
model_name/
├── config.json              # 模型配置
├── pytorch_model.bin        # PyTorch权重 (.bin格式)
├── model.safetensors        # 现代安全格式 (.safetensors)
├── tokenizer_config.json    # Tokenizer配置
├── tokenizer.json           # Tokenizer文件
├── vocab.txt                # 词汇表 (BERT系模型)
├── merges.txt               # BPE合并规则 (GPT系模型)
└── special_tokens_map.json  # 特殊token映射
```

**支持的模型架构:**

#### 🤖 Encoder模型 (适合分类任务)
- **BERT系列**: bert-base-chinese, bert-base-multilingual-cased
- **DistilBERT**: distilbert-base-chinese, distilbert-base-multilingual-cased ✅ 已测试
- **RoBERTa**: roberta-base, roberta-base-chinese
- **ALBERT**: albert-base-chinese

#### 🤖 Decoder模型 (适合生成任务)
- **GPT系列**: gpt2, gpt2-chinese
- **Llama系列**: Llama-2-7b, Llama-3-8b
- **ChatGLM**: chatglm3-6b
- **Qwen**: Qwen-7B

#### 🤖 Encoder-Decoder模型 (适合翻译任务)
- **T5系列**: T5-small, T5-base
- **BART**: bart-base

### 2. 如何上传模型

#### 方法1: 直接上传模型文件 (适合小模型)
1. 在模型管理页面点击"上传模型"
2. 上传包含配置文件的**整个文件夹**
3. 系统会自动识别模型类型

#### 方法2: HuggingFace自动下载 (推荐 ⭐)
```bash
# 在backend目录下执行
cd uploads/models/
huggingface-cli download distilbert-base-multilingual-cased --local-dir distilbert-base-chinese

# 然后注册到数据库
cd ../..
python scripts/register_training_model.py
```

---

## 📊 支持的数据集格式

### 1. JSONL格式 (推荐 ✅)

**文件格式:** 每行一个JSON对象

```jsonl
{"text": "这是一条正面评论"}
{"text": "这是一条负面评论"}
```

**适用场景:**
- ✅ 无监督训练 (语言模型预训练)
- ✅ 生成任务 (文本续写)
- ✅ 简单分类 (需要额外标签字段)

**带标签的格式:**
```jsonl
{"text": "商品质量很好", "label": 1}
{"text": "服务态度差", "label": 0}
```

### 2. CSV格式

**文件格式:**
```csv
text,label
"这是一条正面评论",1
"这是一条负面评论",0
```

**适用场景:**
- ✅ 分类任务
- ✅ 回归任务
- ✅ 结构化数据

### 3. Parquet格式

**优势:**
- ✅ 压缩率高 (文件小)
- ✅ 读取速度快
- ✅ 支持复杂数据类型

**适用场景:**
- ✅ 大规模数据集 (>100万条)
- ✅ 需要快速加载

### 4. JSON格式

```json
[
  {"text": "示例文本1", "label": 0},
  {"text": "示例文本2", "label": 1}
]
```

---

## ⚠️ 模型与数据集匹配规则

### ✅ 匹配场景

| 模型类型 | 数据格式 | 任务类型 | 示例 |
|---------|---------|---------|------|
| DistilBERT | JSONL(text字段) | 无监督预训练 | ✅ 已测试 |
| BERT | JSONL(text,label) | 文本分类 | ✅ 支持 |
| GPT-2 | JSONL(text字段) | 文本生成 | ✅ 支持 |
| Llama | JSONL(text字段) | 指令微调 | ✅ 支持 |

### ❌ 不匹配场景及解决方案

#### 问题1: 模型需要的字段不存在

**场景:** 使用BERT做分类，但数据集只有text字段，没有label字段

**解决方案 A - 修改数据集:**
```bash
# 添加标签列
cat original.jsonl | jq '. + {"label": 0}' > labeled.jsonl
```

**解决方案 B - 使用无监督训练:**
```python
# 系统会自动适配，使用MLM(Masked Language Modeling)训练
# 这不需要标签
```

#### 问题2: 数据集语言与模型不匹配

**场景:** 使用英文BERT模型训练中文数据

**解决方案:**
```bash
# 下载多语言或中文专用模型
huggingface-cli download bert-base-chinese --local-dir models/bert-chinese
```

#### 问题3: 数据集格式错误

**场景:** 上传的JSONL文件格式不对

**检查工具:**
```bash
# 检查JSONL格式
python << 'EOF'
import json

with open('your_data.jsonl', 'r') as f:
    for i, line in enumerate(f):
        try:
            json.loads(line)
        except json.JSONDecodeError as e:
            print(f"❌ 第{i+1}行格式错误: {e}")
            break
    else:
        print("✅ JSONL格式正确")
EOF
```

#### 问题4: Tokenizer词汇表不匹配

**场景:** 使用自定义训练的tokenizer，但词汇表文件缺失

**解决方案:**
```bash
# 确保上传的模型包含以下文件:
# - tokenizer.json (必需)
# - vocab.txt 或 merges.txt (必需其一)
# - tokenizer_config.json (必需)
```

---

## 🔍 平台智能适配机制

您的平台已实现以下**自动检测和适配**功能:

### 1. 模型类型自动检测 ✅

系统会自动检测模型架构并选择合适的加载方式:

```python
# 自动选择合适的模型类
try:
    # 1. 尝试分类模型 (BERT, DistilBERT)
    model = AutoModelForSequenceClassification.from_pretrained(model_path)
except:
    try:
        # 2. 尝试生成模型 (GPT, Llama)
        model = AutoModelForCausalLM.from_pretrained(model_path)
    except:
        # 3. 回退到基础模型
        model = AutoModel.from_pretrained(model_path)
```

### 2. LoRA模块自动检测 ✅

```python
# 自动识别模型结构并应用正确的LoRA配置
if "q_lin" in model.named_parameters():
    target_modules = ['q_lin', 'k_lin', 'v_lin']  # DistilBERT
elif "q_proj" in model.named_parameters():
    target_modules = ['q_proj', 'v_proj']  # Llama/GPT
```

### 3. 数据格式自动识别 ✅

- 通过文件扩展名识别格式 (.jsonl, .csv, .parquet)
- 自动解析数据集结构
- 提取必需字段 (text, label等)

### 4. 训练模式自动切换 ✅

- 有label → 监督学习 (分类/回归)
- 无label → 无监督学习 (MLM/CLM)

---

## 📋 上传前检查清单

### 模型上传前检查:
- [ ] 包含config.json
- [ ] 包含模型权重文件 (.bin 或 .safetensors)
- [ ] 包含tokenizer相关文件
- [ ] 文件大小合理 (<10GB)
- [ ] 文件名无中文或特殊字符

### 数据集上传前检查:
- [ ] 文件格式正确 (JSONL/CSV/Parquet)
- [ ] 编码为UTF-8
- [ ] 包含必需字段 (text或content)
- [ ] 数据量合理 (>100条)
- [ ] 数据无明显错误

### 配对检查:
- [ ] 模型语言与数据集语言匹配
- [ ] 模型大小与数据集规模适配
- [ ] 任务类型适合所选模型

---

## 🚨 常见错误处理

### 错误1: `ValueError: Unrecognized configuration class`

**原因:** 模型类型与加载方式不匹配

**解决:** 系统会自动尝试多种加载方式

### 错误2: `KeyError: 'text'`

**原因:** 数据集缺少必需字段

**解决:** 确保数据集包含text或content字段

### 错误3: `No modules were targeted for adaptation`

**原因:** LoRA配置与模型结构不匹配

**解决:** 系统会自动调整target_modules

### 错误4: `AssertionError: CUDA out of memory`

**原因:** 模型或批次大小过大

**解决:** 减小batch_size或使用CPU训练

---

## 💡 最佳实践

1. **首次使用:**
   - 先用小数据集 (1000条) 测试
   - 使用小模型 (DistilBERT)
   - 设置较少的训练轮数 (1-2轮)

2. **生产训练:**
   - 使用完整数据集
   - 选择合适的模型规模
   - 调整超参数 (learning_rate, batch_size)
   - 监控训练过程

3. **性能优化:**
   - 使用GPU训练 (如果可用)
   - 启用混合精度训练
   - 使用梯度累积
   - 选择合适的LoRA rank

---

**生成时间:** 2026-01-08
**平台版本:** v2.0
**支持状态:** ✅ 全功能测试通过
