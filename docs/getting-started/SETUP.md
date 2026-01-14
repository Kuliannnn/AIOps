# 医保 AI 平台 - 快速开始指南

## 📋 目录

- [环境要求](#环境要求)
- [快速开始](#快速开始)
- [下载模型文件](#下载模型文件)
- [运行项目](#运行项目)
- [常见问题](#常见问题)

---

## 环境要求

### 后端
- Python 3.9+
- SQLite / MySQL

### 前端
- Node.js 16+
- npm 或 yarn

---

## 快速开始

### 1. Clone 项目

```bash
git clone https://github.com/Kuliannnn/AIOps.git
cd AIOps
```

### 2. 后端设置

**方法 A：使用自动化脚本（推荐）**

```bash
# 进入后端目录
cd backend

# 运行初始化脚本（自动完成所有设置）
chmod +x scripts/init_project.sh
./scripts/init_project.sh

# 启动后端服务
source venv/bin/activate
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**方法 B：手动设置**

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 创建配置文件
cp .env.example .env

# 初始化数据库（使用 SQLite，无需额外安装）
python -m scripts.init_db

# 启动后端服务
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 📝 数据库说明

**开发环境（默认）：**
- 使用 **SQLite** 数据库
- ✅ 无需额外安装
- ✅ 自动创建 `medical_ai.db` 文件
- ✅ 开箱即用

**生产环境：**
- 使用 **MySQL** 数据库
- 需要修改 `.env` 文件：
  ```bash
  DATABASE_URL=mysql+pymysql://root:password@localhost:3306/medical_ai
  ```
- 需要手动创建数据库：
  ```sql
  CREATE DATABASE medical_ai;
  ```

### 3. 前端设置

```bash
# 新开一个终端，进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 4. 访问应用

打开浏览器访问: http://localhost:3001

默认登录账号:
- 用户名: `admin`
- 密码: `admin123`

---

## 下载模型文件

### ⚠️ 重要说明

由于模型文件较大（200-500 MB），未包含在 Git 仓库中。你需要手动下载预训练模型才能使用训练和评估功能。

### 方法 1: 使用自动下载脚本（推荐）

```bash
# 在 backend 目录下运行
cd backend
source venv/bin/activate  # 激活虚拟环境

# 运行模型下载脚本
python scripts/download_models.py
```

脚本会提供交互式菜单，你可以选择:
1. `distilbert-base-chinese` - 中文 DistilBERT (~268 MB)
2. `bert-base-chinese` - 中文 BERT base (~400 MB)
3. `hfl/chinese-bert-wwm-ext` - 哈工大讯飞中文 BERT (~400 MB)
4. `distilbert-base-multilingual-cased` - 多语言 DistilBERT (~268 MB)

### 方法 2: 手动下载

如果你不想使用脚本，可以手动下载:

```bash
# 激活虚拟环境
cd backend
source venv/bin/activate

# 使用 Python 下载
python -c "
from transformers import AutoModel, AutoTokenizer
model = AutoModel.from_pretrained('distilbert-base-chinese')
tokenizer = AutoTokenizer.from_pretrained('distilbert-base-chinese')
model.save_pretrained('uploads/models/distilbert-base-chinese')
tokenizer.save_pretrained('uploads/models/distilbert-base-chinese')
print('模型下载完成!')
"
```

### 方法 3: 使用 HuggingFace CLI

```bash
# 安装 huggingface_hub
pip install huggingface_hub

# 下载模型
huggingface-cli download distilbert-base-chinese --local-dir backend/uploads/models/distilbert-base-chinese
```

### 推荐模型

对于医保文本处理任务，我们推荐:

- **入门**: `distilbert-base-chinese` - 轻量级，适合快速测试
- **生产**: `bert-base-chinese` - 性能更好，适合正式使用
- **高级**: `hfl/chinese-bert-wwm-ext` - 全词预训练，效果最佳

---

## 运行项目

### 启动后端

```bash
cd backend
source venv/bin/activate
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

后端 API 文档: http://localhost:8000/docs

### 启动前端

```bash
cd frontend
npm run dev
```

前端地址: http://localhost:3001

---

## 常见问题

### Q: 为什么要下载模型文件？

A: 预训练模型文件体积较大（200-500 MB），不适合放在 Git 仓库中。这些模型会自动从 HuggingFace 下载到你的本地 `backend/uploads/models/` 目录。

### Q: 可以使用自己的模型吗？

A: 可以！你可以:
1. 在模型管理页面上传自己的模型文件
2. 或者将模型文件放到 `backend/uploads/models/` 目录

### Q: 模型下载失败怎么办？

A: 可能的原因:
1. **网络问题**: HuggingFace 在国内访问可能较慢，建议使用国内镜像
2. **磁盘空间**: 确保有足够的磁盘空间（至少 1 GB）
3. **权限问题**: 确保对 `backend/uploads/models/` 目录有写权限

解决方法:
```bash
# 使用国内镜像
export HF_ENDPOINT=https://hf-mirror.com
python scripts/download_models.py
```

### Q: 没有模型文件可以运行吗？

A: 可以！你仍然可以:
- 查看和管理模型列表
- 创建和编辑模型信息
- 查看训练任务列表
- 查看评估结果

但无法执行训练和评估操作。

### Q: 小模型文件（.keras）为什么在 Git 里？

A: 体积较小的模型文件（< 10 MB）会包含在 Git 仓库中，方便快速测试。这些是示例模型，用于演示功能。

### Q: 如何清理已下载的模型？

A:
```bash
# 删除特定模型
rm -rf backend/uploads/models/distilbert-base-chinese

# 删除所有模型
rm -rf backend/uploads/models/*
```

---

## 数据文件说明

### 数据集文件

数据集文件也较大，未包含在 Git 中:
- `backend/uploads/datasets/*.parquet` - 训练数据集
- `backend/uploads/datasets/*.jsonl` - JSON 格式数据

你可以:
1. 在数据集管理页面上传自己的数据
2. 或者将数据文件放到 `backend/uploads/datasets/` 目录

---

## 开发模式 vs 生产模式

### 开发模式
- 前端: `npm run dev` (支持热重载)
- 后端: `uvicorn --reload` (自动重启)
- 数据库: SQLite (默认)

### 生产模式
- 前端: `npm run build` 部署静态文件
- 后端: 使用 gunicorn + nginx
- 数据库: MySQL 或 PostgreSQL

---

## 需要帮助？

- 查看 [README.md](README.md) 了解项目概述
- 查看 [后端 API 文档](http://localhost:8000/docs) 了解接口详情
- 提交 Issue: https://github.com/Kuliannnn/AIOps/issues

---

## 下一步

1. ✅ 完成环境配置
2. ✅ 下载预训练模型
3. ✅ 上传训练数据集
4. ✅ 创建训练任务
5. ✅ 查看训练进度
6. ✅ 评估模型性能
7. ✅ 部署模型服务

祝你使用愉快！🎉
