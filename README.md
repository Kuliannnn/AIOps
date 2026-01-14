# 医保AI平台

<div align="center">

**医保大模型管理与服务平台**

支持模型训练、评估、部署和监控的完整工作流

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-blue.svg)](https://react.dev/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## 📋 项目概述

医保AI平台是一个**全栈式大模型管理与服务平台**，提供从模型上传、数据管理、训练微调到部署监控的完整解决方案。

### ✨ 核心特性

- 🤖 **多框架支持** - PyTorch, TensorFlow, Keras, Transformers
- 📊 **多格式兼容** - HuggingFace, SafeTensors, Keras, 自定义格式
- 🎯 **智能训练** - LoRA, QLoRA, Full fine-tuning
- 📈 **实时监控** - 训练进度、资源使用、性能指标
- 🔐 **企业级** - 权限管理、审计日志、高可用架构

---

## 🏗️ 项目结构

```
医保平台/
├── backend/                 # 后端服务
│   ├── app/
│   │   ├── api/            # API路由
│   │   ├── core/           # 核心功能（认证、数据库等）
│   │   ├── models/         # 数据模型
│   │   ├── services/       # 业务逻辑
│   │   └── utils/          # 工具函数
│   ├── uploads/            # 上传文件目录
│   ├── requirements.txt    # Python依赖
│   └── main.py             # 应用入口
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── components/     # React组件
│   │   ├── pages/          # 页面组件
│   │   ├── services/       # API服务
│   │   ├── types/          # TypeScript类型
│   │   └── utils/          # 工具函数
│   ├── package.json        # Node依赖
│   └── vite.config.ts      # Vite配置
└── docs/                   # 项目文档
    ├── 训练功能使用指南.md
    ├── Keras和Parquet支持更新.md
    └── ...                 # 其他文档
```

## 技术栈

### 后端
- **框架**: FastAPI 0.104+
- **数据库**: SQLite/MySQL
- **ORM**: SQLAlchemy
- **认证**: JWT
- **文档**: Swagger/OpenAPI

### 前端
- **框架**: React 18 + TypeScript
- **构建**: Vite 5
- **UI**: Ant Design 5
- **路由**: React Router v6
- **HTTP**: Axios

### AI/ML
- **框架**: PyTorch, TensorFlow, Keras, Transformers
- **格式**: 支持多种模型和数据格式

## 快速开始

### 📦 完整安装指南

**详细的安装和配置说明请查看:** [docs/getting-started/SETUP.md](docs/getting-started/SETUP.md)

### 快速启动（5分钟）

**方法 A：使用自动化脚本（推荐）**

```bash
# 1. Clone 项目
git clone https://github.com/Kuliannnn/AIOps.git
cd AIOps/backend

# 2. 运行初始化脚本（自动完成所有设置）
chmod +x scripts/init_project.sh
./scripts/init_project.sh

# 3. 启动后端
source venv/bin/activate
python -m uvicorn app.main:app --reload

# 4. 启动前端（新终端）
cd ../frontend
npm install
npm run dev
```

**方法 B：手动启动**

```bash
# 1. Clone 项目
git clone https://github.com/Kuliannnn/AIOps.git
cd AIOps

# 2. 后端启动
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # 创建配置文件
python -m scripts.init_db  # 初始化 SQLite 数据库
python -m uvicorn app.main:app --reload

# 3. 前端启动（新终端）
cd frontend
npm install
npm run dev
```

### 📝 数据库说明

**开发环境（默认）：**
- ✅ 使用 **SQLite** 数据库
- ✅ 无需额外安装，开箱即用
- ✅ 数据存储在 `backend/medical_ai.db`

**生产环境：**
- 修改 `backend/.env` 切换到 MySQL：
  ```bash
  DATABASE_URL=mysql+pymysql://root:password@localhost:3306/medical_ai
  ```

**访问地址:**
- 前端应用: http://localhost:3001
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

**默认登录:**
- 用户名: `admin`
- 密码: `admin123`

### ⚠️ 重要提示：模型文件下载

由于模型文件较大（200-500 MB），未包含在 Git 仓库中。**下载预训练模型后才能使用训练和评估功能。**

**下载方法:**

```bash
# 方法 1: 使用自动下载脚本（推荐）
cd backend
source venv/bin/activate
python scripts/download_models.py

# 方法 2: 手动下载
python -c "
from transformers import AutoModel, AutoTokenizer
model = AutoModel.from_pretrained('distilbert-base-chinese')
tokenizer = AutoTokenizer.from_pretrained('distilbert-base-chinese')
model.save_pretrained('uploads/models/distilbert-base-chinese')
tokenizer.save_pretrained('uploads/models/distilbert-base-chinese')
"
```

**详细说明:** [SETUP.md - 下载模型文件章节](SETUP.md#下载模型文件)

## 主要功能

### 1. 模型管理
- 上传和管理模型文件
- 支持 PyTorch (.pt, .pth)、Transformers (.bin)、SafeTensors、Keras (.keras, .h5)
- 模型版本管理

### 2. 数据集管理
- 支持多种格式：CSV, JSON, JSONL, TXT, Parquet
- 文件上传和预览
- 数据版本管理

### 3. 模型训练
- 多框架支持：PyTorch, TensorFlow, Keras
- 训练算法：Full, LoRA, QLoRA
- 多设备支持：GPU, CPU, MPS
- 实时进度监控

### 4. 模型评估
- **自动评估**: 支持模型推理和指标计算
- **手动评估**: 人工标注和审核系统
  - 任务创建和管理
  - 样本标注界面
  - 多种采样方法（随机、分层、不确定性）
  - 进度跟踪和指标计算
- 评估结果记录和对比

### 5. 模型部署
- 模型服务部署
- 端点管理

### 6. 训练脚本管理
- 上传自定义训练脚本 (.ipynb)
- 脚本预览和管理
- 模板库支持

### 7. 资源监控
- 系统资源监控
- 告警管理
- 任务队列监控

## 🔧 手动评估系统

### 功能概述

手动评估系统支持对模型预测结果进行人工标注和审核，提供：

- **任务管理**: 创建、查看、跟踪手动评估任务
- **样本标注**: 对预测结果进行人工标注
- **采样方法**:
  - **随机采样**: 从数据集中随机选择样本
  - **分层采样**: 确保各类别样本均衡分布
  - **不确定性采样**: 优先选择模型置信度低的样本
- **进度跟踪**: 实时显示标注进度和完成率
- **指标计算**: 计算人工评估准确率、标注一致性等

### 使用方法

1. **创建手动评估任务**:
   - 访问 "评估管理 → 手动评估"
   - 点击"创建任务"
   - 选择关联的自动评估任务ID
   - 设置样本数量（默认100）
   - 选择采样方法（推荐使用分层采样）

2. **开始标注**:
   - 在任务列表中点击"标注"按钮
   - 左侧显示待标注样本列表
   - 点击样本进行标注
   - 填写真实标签、是否正确、置信度
   - 点击"提交标注"

3. **查看详情**:
   - 在任务列表中点击"详情"按钮
   - 查看任务基本信息、评估指标、标注指南

### API接口

```bash
# 创建手动评估任务
POST /api/v1/manual-evaluation/tasks
{
  "evaluation_task_id": 1,
  "sample_size": 100,
  "sampling_method": "stratified"
}

# 获取待标注样本
GET /api/v1/manual-evaluation/tasks/{task_id}/samples?n=20

# 提交标注
POST /api/v1/manual-evaluation/annotations
{
  "task_id": 1,
  "text": "医保政策越来越好",
  "pred_label": "正面",
  "true_label": "正面",
  "is_correct": 1,
  "confidence_score": 3,
  "notes": "标注正确"
}

# 获取任务详情
GET /api/v1/manual-evaluation/tasks/{task_id}
```

### 采样方法说明

| 方法 | 说明 | 适用场景 |
|------|------|----------|
| **随机采样** | 完全随机选择样本 | 初步评估，快速验证 |
| **分层采样** | 按类别均衡选择 | 确保各类别都有覆盖，推荐使用 |
| **不确定性采样** | 优先选择低置信度样本 | 深度分析模型边界情况 |

## 📚 文档

### 📖 文档中心
- **[文档索引](docs/README.md)** - 📚 **完整的文档导航**
- **[快速开始指南](docs/getting-started/SETUP.md)** - 📘 **安装和配置（推荐首先阅读）**

### 用户指南
- [真实训练准备指南](docs/user-guides/真实训练准备指南.md) - 训练前准备和配置
- [训练功能使用指南](docs/user-guides/训练功能使用指南.md) - 如何创建训练任务
- [真实评估指南](docs/user-guides/REAL_EVALUATION_GUIDE.md) - 评估系统使用
- [支持的格式](docs/getting-started/SUPPORTED_FORMATS.md) - 模型和数据格式说明
- [快速参考](docs/getting-started/QUICK_REFERENCE.md) - 常用命令和问题

### 开发文档
- [Keras和Parquet支持](docs/development/Keras和Parquet支持更新.md) - 多格式支持
- [训练脚本上传](docs/user-guides/训练脚本上传指南.md) - 自定义训练脚本
- [文件组织规范](docs/FILE_ORGANIZATION.md) - 项目结构说明

---

## 📦 关于大文件说明

### 未包含在 Git 中的文件

为了保持仓库轻量，以下文件未提交到 Git（在 .gitignore 中）:

1. **模型文件** (> 10 MB)
   - `backend/uploads/models/**/*.safetensors`
   - `backend/uploads/models/**/*.bin`
   - `backend/uploads/models/**/*.pth`
   - `backend/uploads/models/**/*.pt`
   - `backend/uploads/models/**/*.h5`
   - `backend/uploads/models/**/*.keras`

2. **数据集文件** (> 10 MB)
   - `backend/uploads/datasets/*.parquet`
   - 大型 CSV/JSONL 文件

3. **备份文件**
   - `backups/` 目录

### 如何获取这些文件

**模型文件:**
- 使用自动下载脚本: `python backend/scripts/download_models.py`
- 或从 HuggingFace 手动下载
- 详细步骤见 [docs/getting-started/SETUP.md - 下载模型文件](docs/getting-started/SETUP.md#下载模型文件)

**数据集文件:**
- 上传你自己的数据集
- 或使用公开数据集

**为什么这样做？**
- GitHub 单文件限制: 100 MB
- 保持仓库克隆速度快
- 模型文件可从 HuggingFace 等源自动获取
- 用户可根据需求选择需要的模型

---

## 🛠️ 开发指南

### API规范

- 基础路径: `/api/v1`
- 认证方式: JWT Bearer Token
- 响应格式: JSON
- API文档: http://localhost:8000/docs

### 数据格式支持

#### 模型格式

| 格式 | 扩展名 | 推荐度 | 说明 |
|------|--------|--------|------|
| **HuggingFace** | `.bin`, `.safetensors` | ⭐⭐⭐⭐⭐ | 最推荐，自动识别 |
| **PyTorch** | `.pt`, `.pth` | ⭐⭐⭐⭐ | 标准PyTorch格式 |
| **Keras** | `.keras`, `.h5` | ⭐⭐⭐ | TensorFlow/Keras模型 |

**支持的模型架构:**
- Encoder类: BERT, DistilBERT, RoBERTa, ALBERT
- Decoder类: GPT-2, Llama, ChatGLM, Qwen
- Encoder-Decoder: T5, BART

#### 数据集格式

| 格式 | 扩展名 | 推荐度 | 适用场景 |
|------|--------|--------|----------|
| **JSONL** | `.jsonl` | ⭐⭐⭐⭐⭐ | 最推荐，每行一个JSON对象 |
| **CSV** | `.csv` | ⭐⭐⭐⭐ | 结构化数据，分类任务 |
| **Parquet** | `.parquet` | ⭐⭐⭐⭐ | 大数据集，高压缩比 |
| **JSON** | `.json` | ⭐⭐⭐ | 标准JSON数组 |

**JSONL示例:**
```jsonl
{"text": "这是第一条数据"}
{"text": "这是第二条数据", "label": 1}
```

### 兼容性检查工具

```bash
cd backend

# 检查模型和数据集兼容性
python scripts/check_compatibility.py \
  --model uploads/models/my-model \
  --dataset uploads/datasets/my-data.jsonl
```

### 环境变量

```bash
# 后端
ENCRYPTION_KEY=your-secret-key
DATABASE_URL=sqlite:///./medical_insurance.db

# 前端
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

## 🔑 默认账户

```
用户名: admin
密码: admin123
```

⚠️ **生产环境请务必修改默认密码!**

---

## 📝 快速开始训练

### 1. 准备模型和数据集

**方式A: 使用HuggingFace下载**
```bash
cd backend/uploads/models
huggingface-cli download distilbert-base-multilingual-cased --local-dir distilbert-base-chinese
cd ../..
python scripts/register_training_model.py
```

**方式B: 上传自定义模型**
- 通过前端界面上传模型文件
- 确保包含: config.json, model.safetensors, tokenizer.json

### 2. 上传数据集

支持的格式: JSONL, CSV, Parquet

示例(JSONL):
```jsonl
{"text": "这是训练数据"}
{"text": "这是另一条数据"}
```

### 3. 创建训练任务

1. 访问: http://localhost:3000/training
2. 点击"新建训练任务"
3. 选择模型和数据集
4. 配置参数:
   - 算法: LoRA (推荐)
   - Epochs: 3
   - Batch Size: 8
   - Learning Rate: 0.001
5. 点击"开始训练"

### 4. 监控训练

- 实时进度: 每3秒自动刷新
- 损失曲线: 可视化训练过程
- 完成后自动保存模型

**详细指南请查看:** [真实训练准备指南.md](真实训练准备指南.md)

---

## 🐛 常见问题

<details>
<summary><b>Q: 训练立即失败怎么办?</b></summary>

检查日志:
```bash
tail -f backend/logs/backend.log
```

常见原因:
- 模型文件损坏或不完整
- 数据集格式错误
- 内存不足

使用兼容性检查工具:
```bash
python scripts/check_compatibility.py --model <模型路径> --dataset <数据集路径>
```
</details>

<details>
<summary><b>Q: 没有GPU可以训练吗?</b></summary>

可以! 系统会自动使用CPU训练,但会很慢。

建议:
- 减少Epochs: 1-2轮
- 减小Batch Size: 4
- 使用小模型: DistilBERT而不是完整BERT
</details>

<details>
<summary><b>Q: 支持哪些模型?</b></summary>

支持所有HuggingFace格式的模型:
- BERT系列: bert-base-chinese, distilbert-base-multilingual-cased
- GPT系列: gpt2, gpt2-chinese
- Llama系列: Llama-2-7b, Llama-3-8b
- ChatGLM: chatglm3-6b
- Qwen: Qwen-7B

以及任何包含config.json的HuggingFace兼容模型
</details>

<details>
<summary><b>Q: 模型和数据集不匹配怎么办?</b></summary>

系统会自动适配:
- 自动检测模型类型
- 自动选择正确的加载方式
- 自动调整LoRA配置

但仍建议:
- 中文模型 + 中文数据 = ✅ 最佳效果
- 英文模型 + 中文数据 = ⚠️ 效果差
- 分类模型 + 无标签数据 = ⚠️ 无法分类,建议使用MLM预训练

</details>

---

## 🤝 贡献

欢迎提交Issue和Pull Request!

---

## 📄 许可证

[您的许可证信息]

---

<div align="center">

**[⬆ 返回顶部](#医保ai平台)**

Made with ❤️ by Medical AI Team

</div>