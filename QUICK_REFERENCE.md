# 🚀 模型和数据集格式快速参考

## ✅ 支持的模型格式

### HuggingFace格式 (标准)
```
my-model/
├── config.json              ✅ 必需
├── model.safetensors        ✅ 必需 (或pytorch_model.bin)
├── tokenizer.json           ✅ 必需
├── tokenizer_config.json    ✅ 必需
├── vocab.txt                🟡 推荐 (BERT系)
└── merges.txt               🟡 推荐 (GPT系)
```

### 推荐模型
| 任务 | 推荐模型 | 下载命令 |
|------|---------|---------|
| 中文分类 | bert-base-chinese | `huggingface-cli download bert-base-chinese --local-dir models/bert-chinese` |
| 多语言 | distilbert-base-multilingual-cased | `huggingface-cli download distilbert-base-multilingual-cased --local-dir models/distilbert` |
| 文本生成 | gpt2-chinese | `huggingface-cli download gpt2-chinese --local-dir models/gpt2` |
| 对话模型 | chatglm3-6b | `huggingface-cli download THUDM/chatglm3-6b --local-dir models/chatglm3` |

---

## ✅ 支持的数据集格式

### JSONL格式 (最推荐 ⭐)
```jsonl
{"text": "第一条数据"}
{"text": "第二条数据"}
```

**带标签:**
```jsonl
{"text": "正面评论", "label": 1}
{"text": "负面评论", "label": 0}
```

### CSV格式
```csv
text,label
"示例文本",1
"另一条文本",0
```

### Parquet格式
- 自动识别
- 高压缩比
- 适合大数据集

---

## 🔗 常见组合

### ✅ 完美匹配

1. **中文文本分类**
   - 模型: `bert-base-chinese`
   - 数据: JSONL with text + label
   - 算法: LoRA

2. **多语言预训练**
   - 模型: `distilbert-base-multilingual-cased`
   - 数据: JSONL with text only
   - 算法: LoRA (无监督)

3. **中文对话生成**
   - 模型: `chatglm3-6b`
   - 数据: JSONL with text
   - 算法: QLoRA

### ⚠️ 需要注意

1. **英文模型 + 中文数据**
   - ❌ 问题: 效果差
   - ✅ 解决: 使用多语言或中文模型

2. **分类模型 + 无标签数据**
   - ⚠️ 问题: 无法做分类
   - ✅ 解决: 使用MLM预训练或添加标签

3. **生成模型 + 分类任务**
   - ⚠️ 问题: 效率低
   - ✅ 解决: 改用BERT等Encoder模型

---

## 🛠️ 上传前检查清单

### 模型检查
- [ ] 文件夹包含config.json
- [ ] 包含模型权重 (.safetensors 或 .bin)
- [ ] 包含tokenizer文件
- [ ] 总大小 < 10GB

### 数据集检查
- [ ] JSONL格式: 每行一个JSON对象
- [ ] 包含text字段
- [ ] UTF-8编码
- [ ] 至少100条数据
- [ ] 如需分类,包含label字段

---

## 🔍 兼容性检查工具

### 使用方法
```bash
cd backend

# 检查模型和数据集兼容性
python scripts/check_compatibility.py \
  --model uploads/models/my-model \
  --dataset uploads/datasets/my-data.jsonl
```

### 输出示例
```
============================================================
📋 检查结果
============================================================

模型得分: 100/100
数据集得分: 70/100
总分: 170/200

💡 建议:
   - 可以开始训练!

============================================================
✅ 兼容性良好，可以开始训练!
============================================================
```

---

## 🚨 常见问题快速解决

### Q1: 模型文件太大 (>10GB)
**A:** 使用量化版本或选择更小的模型
```bash
# 使用量化版本
huggingface-cli download bloom-560m --local-dir models/bloom-small
```

### Q2: 数据集格式不对
**A:** 转换为JSONL格式
```bash
# CSV转JSONL
python -c "
import csv, json
with open('data.csv') as f, open('data.jsonl', 'w') as out:
    reader = csv.DictReader(f)
    for row in reader:
        out.write(json.dumps(row, ensure_ascii=False) + '\n')
"
```

### Q3: 中文乱码
**A:** 确保文件是UTF-8编码
```bash
# 转换编码
iconv -f GBK -t UTF-8 input.txt > output.jsonl
```

### Q4: 模型加载失败
**A:** 检查文件完整性
```bash
# 使用检查工具
python scripts/check_compatibility.py --model <模型路径> --dataset <任意数据集>
```

### Q5: 训练显存不足
**A:** 减小batch_size或使用CPU
```python
# 在创建任务时设置
batch_size = 4  # 从8减小到4
device_type = 'cpu'  # 或使用CPU
```

---

## 📖 详细文档

- [完整格式支持说明](./SUPPORTED_FORMATS.md)
- [真实训练准备指南](./真实训练准备指南.md)
- [系统架构文档](./docs/README.md)

---

## 🎯 快速开始

1. **检查兼容性**
   ```bash
   python scripts/check_compatibility.py --model <模型路径> --dataset <数据集路径>
   ```

2. **注册到数据库**
   ```bash
   python scripts/register_training_model.py  # 注册模型
   # 数据集通过前端上传时自动注册
   ```

3. **创建训练任务**
   - 打开前端页面
   - 选择模型和数据集
   - 点击"开始训练"

---

**最后更新:** 2026-01-08
**平台版本:** v2.0
**状态:** ✅ 全功能可用
