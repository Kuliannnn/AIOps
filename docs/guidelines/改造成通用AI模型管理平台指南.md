# 医保AI平台 → 通用AI模型管理平台 改造指南

**改造时间**: 2026-01-06
**当前版本**: V1.9.1
**改造难度**: ⭐⭐ (简单-中等)
**预计工作量**: 1-2周

---

## 📋 改造清单总览

| 改造项 | 优先级 | 工作量 | 文件数 | 说明 |
|--------|--------|--------|--------|------|
| **UI文案改造** | 🔴 高 | 1天 | ~10个 | 改标题、描述、Logo |
| **配置文件调整** | 🔴 高 | 0.5天 | 2个 | 改项目名称、数据库 |
| **示例数据清理** | 🟡 中 | 0.5天 | 1个 | 清空医保相关数据 |
| **模型训练扩展** | 🟡 中 | 2-3天 | 3个 | 添加新模型类型 |
| **API接口定制** | 🟢 低 | 1-2天 | 2个 | 定制预测接口 |
| **文档更新** | 🟢 低 | 1天 | 全部 | 更新所有文档 |

**总工作量**: 1-2周 (最小改造只需1-2天)

---

## 🎯 Phase 1: 最小改造 (1-2天) - 快速变成通用平台

### 1.1 前端UI文案改造

**文件列表**: 10个前端文件

#### 1. 修改项目标题和描述

**文件**: `frontend/public/index.html`

```html
<!-- 修改前 -->
<title>医保AI平台</title>
<meta name="description" content="医保AI平台 - 大模型训练、评估和部署管理">

<!-- 修改后 -->
<title>通用AI模型管理平台</title>
<meta name="description" content="通用AI模型管理平台 - 大模型训练、评估和部署一站式解决方案">
```

---

#### 2. 修改网站配置

**文件**: `frontend/vite.config.ts`

```typescript
// 修改前
export default defineConfig({
  plugins: [react()],
  define: {
    'process.env.API_BASE_URL': JSON.stringify('http://localhost:8000')
  }
})

// 修改后
export default defineConfig({
  plugins: [react()],
  define: {
    'process.env.API_BASE_URL': JSON.stringify('http://localhost:8000')
  },
  // 添加项目元信息
  base: '/',
  build: {
    outDir: 'dist',
    sourcemap: true
  }
})
```

---

#### 3. 修改应用标题

**文件**: `frontend/src/App.tsx`

```typescript
// 修改前
const App: React.FC = () => {
  return (
    <ConfigProvider locale={zhCN}>
      <Router>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/" element={<MainLayout />}>
            <Route index element={<DashboardPage />} />
            {/* ...其他路由 */}
          </Route>
        </Routes>
      </Router>
    </ConfigProvider>
  );
};

// 修改后 - 添加document.title动态更新
const App: React.FC = () => {
  useEffect(() => {
    document.title = '通用AI模型管理平台';
  }, []);

  return (
    <ConfigProvider locale={zhCN}>
      <Router>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/" element={<MainLayout />}>
            <Route index element={<DashboardPage />} />
            {/* ...其他路由 */}
          </Route>
        </Routes>
      </Router>
    </ConfigProvider>
  );
};
```

---

#### 4. 修改主布局标题

**文件**: `frontend/src/components/Layout/MainLayout.tsx`

```typescript
// 修改前
<Title level={3} style={{ margin: 0 }}>
  医保AI平台
</Title>

// 修改后
<Title level={3} style={{ margin: 0 }}>
  通用AI模型管理平台
</Title>
```

---

#### 5. 修改各页面标题

**需要修改的文件**:
- `frontend/src/pages/Dashboard/index.tsx`
- `frontend/src/pages/TrainingTasks/index.tsx`
- `frontend/src/pages/EvaluationTasks/index.tsx`
- `frontend/src/pages/ModelDeployment/index.tsx`
- `frontend/src/pages/Resources/index.tsx`

**示例**: Dashboard页面

```typescript
// frontend/src/pages/Dashboard/index.tsx
// 修改前
<div>
  <Title level={2}>📊 概览</Title>
  <Text type="secondary">欢迎使用医保AI平台</Text>
</div>

// 修改后
<div>
  <Title level={2}>📊 概览</Title>
  <Text type="secondary">欢迎使用通用AI模型管理平台</Text>
</div>
```

---

#### 6. 修改登录/注册页面

**文件**: `frontend/src/pages/Login/index.tsx`

```typescript
// 修改前
<Title level={2}>登录到医保AI平台</Title>
<div>医保AI平台 - 专业的AI模型管理工具</div>

// 修改后
<Title level={2}>登录到AI模型管理平台</Title>
<div>通用AI模型管理平台 - 一站式AI模型开发工具</div>
```

---

### 1.2 后端配置调整

#### 1. 修改应用名称

**文件**: `backend/main.py`

```python
# 修改前
app = FastAPI(
    title="医保AI平台 API",
    description="医保AI平台后端服务",
    version="1.9.1"
)

# 修改后
app = FastAPI(
    title="通用AI模型管理平台 API",
    description="通用AI模型管理平台后端服务 - 提供模型训练、评估、部署功能",
    version="1.9.1"
)
```

---

#### 2. 修改数据库配置 (可选)

**文件**: `backend/.env`

```bash
# 如果想换个数据库名称
# 修改前
DATABASE_URL=mysql+pymysql://root:@localhost:3306/medical_ai

# 修改后
DATABASE_URL=mysql+pymysql://root:@localhost:3306/ai_platform
```

然后需要创建新数据库:
```sql
CREATE DATABASE ai_platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

---

### 1.3 清空示例数据 (可选)

**SQL脚本**: `database/migrations/cleanup_sample_data.sql`

```sql
-- 清空医保相关的示例数据
DELETE FROM t_training_task;
DELETE FROM t_evaluation_task;
DELETE FROM t_model_deployment;
DELETE FROM t_dataset;
DELETE FROM t_model_info;

-- 重置自增ID
ALTER TABLE t_training_task AUTO_INCREMENT = 1;
ALTER TABLE t_evaluation_task AUTO_INCREMENT = 1;
ALTER TABLE t_model_deployment AUTO_INCREMENT = 1;
ALTER TABLE t_dataset AUTO_INCREMENT = 1;
ALTER TABLE t_model_info AUTO_INCREMENT = 1;

-- 保留admin用户,删除其他测试用户
DELETE FROM t_user WHERE username IN ('testuser', 'frontend_test_user', 'haha');
```

---

### 1.4 更新README

**文件**: `README.md`

```markdown
<!-- 修改前 -->
# 医保AI平台

医保AI平台是一个大模型训练、评估和部署管理平台...

<!-- 修改后 -->
# 通用AI模型管理平台

通用AI模型管理平台是一个一站式AI模型开发平台，提供模型训练、评估、部署、监控的全流程管理能力...

## 功能特性

- 🚀 **模型训练**: 支持GPT-2、BERT等主流模型的自定义训练
- 📊 **模型评估**: 提供准确率、F1等评估指标，支持可视化分析
- 🚀 **模型部署**: 一键部署模型为HTTP API服务
- 📈 **资源监控**: 实时监控CPU、内存、GPU使用情况
- 🔐 **权限管理**: 基于RBAC的多角色权限控制
- 📝 **审计日志**: 完整记录所有操作，满足合规要求

## 技术栈

### 后端
- Python 3.13
- FastAPI 0.128
- SQLAlchemy 2.0
- PyTorch / Transformers
- MySQL 8.0

### 前端
- React 18
- TypeScript
- Ant Design 5
- Recharts (图表)
- WebSocket (实时通信)

## 快速开始

### 后端启动
\`\`\`bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
\`\`\`

### 前端启动
\`\`\`bash
cd frontend
npm install
npm run dev
\`\`\`

访问: http://localhost:5173
默认账号: admin / admin123
```

---

## 🚀 Phase 2: 功能扩展 (1周) - 添加新模型类型

### 2.1 扩展训练引擎支持新模型

**文件**: `backend/app/services/training_executor.py`

```python
"""
通用训练执行引擎 - 支持多种模型类型
"""
from transformers import (
    AutoModelForCausalLM,
    AutoModelForSequenceClassification,
    AutoTokenizer,
    Trainer,
    TrainingArguments
)
import torch

class UniversalTrainingExecutor:
    """通用训练执行器"""

    # 支持的模型类型配置
    MODEL_CONFIGS = {
        # 文本生成
        "gpt2": {
            "model_class": AutoModelForCausalLM,
            "task": "text-generation",
            "default_params": {
                "max_length": 512,
                "temperature": 0.9
            }
        },
        "llama": {
            "model_class": AutoModelForCausalLM,
            "task": "text-generation",
            "default_params": {
                "max_length": 2048,
                "temperature": 0.8
            }
        },
        "qwen": {
            "model_class": AutoModelForCausalLM,
            "task": "text-generation",
            "default_params": {
                "max_length": 2048,
                "temperature": 0.7
            }
        },

        # 文本分类
        "bert": {
            "model_class": AutoModelForSequenceClassification,
            "task": "text-classification",
            "default_params": {
                "num_labels": 2
            }
        },
        "roberta": {
            "model_class": AutoModelForSequenceClassification,
            "task": "text-classification",
            "default_params": {
                "num_labels": 2
            }
        },

        # 新增: 图像分类
        "vit": {
            "model_class": AutoModelForImageClassification,
            "task": "image-classification",
            "default_params": {
                "num_labels": 1000
            }
        },

        # 新增: 序列标注
        "bert-ner": {
            "model_class": AutoModelForTokenClassification,
            "task": "token-classification",
            "default_params": {
                "num_labels": 10
            }
        },

        # 新增: 问答系统
        "bert-qa": {
            "model_class": AutoModelForQuestionAnswering,
            "task": "question-answering",
            "default_params": {
                "max_answer_length": 30
            }
        }
    }

    @staticmethod
    def get_model_config(model_type: str) -> dict:
        """获取模型配置"""
        return UniversalTrainingExecutor.MODEL_CONFIGS.get(model_type)

    @staticmethod
    def execute_training(
        task_id: int,
        model_type: str,
        model_name: str,
        dataset_path: str,
        output_dir: str,
        **training_params
    ) -> dict:
        """
        执行训练

        Args:
            task_id: 任务ID
            model_type: 模型类型 (gpt2/llama/qwen/bert/roberta/vit/bert-ner/bert-qa)
            model_name: 预训练模型名称
            dataset_path: 数据集路径
            output_dir: 输出目录
            **training_params: 训练参数

        Returns:
            训练结果
        """
        config = UniversalTrainingExecutor.get_model_config(model_type)

        if not config:
            raise ValueError(f"不支持的模型类型: {model_type}")

        # 加载模型和tokenizer
        model_class = config["model_class"]
        model = model_class.from_pretrained(model_name)
        tokenizer = AutoTokenizer.from_pretrained(model_name)

        # 加载数据集
        # TODO: 根据task类型加载不同格式的数据集

        # 设置训练参数
        training_args = TrainingArguments(
            output_dir=output_dir,
            num_train_epochs=training_params.get("epochs", 3),
            per_device_train_batch_size=training_params.get("batch_size", 4),
            learning_rate=training_params.get("learning_rate", 5e-5),
            logging_dir=f"{output_dir}/logs",
            save_strategy="epoch",
            evaluation_strategy="epoch"
        )

        # 创建Trainer
        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=dataset,  # 需要根据任务类型准备数据集
            eval_dataset=eval_dataset
        )

        # 开始训练
        trainer.train()

        # 保存模型
        trainer.save_model(output_dir)
        tokenizer.save_pretrained(output_dir)

        return {
            "status": "success",
            "model_path": output_dir,
            "task_id": task_id
        }
```

---

### 2.2 更新前端模型选择

**文件**: `frontend/src/pages/TrainingTasks/CreateModal.tsx`

```typescript
// 模型类型配置
const MODEL_TYPES = [
  // 文本生成
  { value: 'gpt2', label: 'GPT-2', category: '文本生成', description: '通用文本生成模型' },
  { value: 'llama', label: 'LLaMA', category: '文本生成', description: 'Meta开源大语言模型' },
  { value: 'qwen', label: 'Qwen', category: '文本生成', description: '通义千问开源模型' },

  // 文本分类
  { value: 'bert', label: 'BERT', category: '文本分类', description: '谷歌预训练模型' },
  { value: 'roberta', label: 'RoBERTa', category: '文本分类', description: '优化的BERT模型' },

  // 序列标注
  { value: 'bert-ner', label: 'BERT-NER', category: '序列标注', description: '命名实体识别' },

  // 问答系统
  { value: 'bert-qa', label: 'BERT-QA', category: '问答系统', description: '抽取式问答' },

  // 图像分类
  { value: 'vit', label: 'ViT', category: '图像分类', description: 'Vision Transformer' }
];

// 使用分类展示
<ModelTypeSelect>
  <Category title="文本生成">
    {MODEL_TYPES.filter(m => m.category === '文本生成').map(model => (
      <Option key={model.value} value={model.value}>
        {model.label} - {model.description}
      </Option>
    ))}
  </Category>

  <Category title="文本分类">
    {MODEL_TYPES.filter(m => m.category === '文本分类').map(model => (
      <Option key={model.value} value={model.value}>
        {model.label} - {model.description}
      </Option>
    ))}
  </Category>
</ModelTypeSelect>
```

---

### 2.3 添加数据集类型支持

**文件**: `backend/app/models/dataset.py`

```python
"""
数据集模型 - 通用化改造
"""
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class Dataset(Base):
    """数据集表 - 通用化"""
    __tablename__ = 't_dataset'

    id = Column(Integer, primary_key=True, autoincrement=True)
    dataset_name = Column(String(100), nullable=False, unique=True, comment='数据集名称')

    # 通用数据集类型
    dataset_type = Column(Integer, nullable=False, comment='数据集类型: 1-文本 2-图像 3-音频 4-视频 5-表格')

    # 新增: 任务类型标签
    task_type = Column(String(50), comment='任务类型: text-generation/text-classification/image-classification等')

    data_size = Column(Integer, comment='数据量')
    file_path = Column(String(500), comment='文件路径')
    description = Column(Text, comment='数据集描述')

    # 新增: 数据格式
    data_format = Column(String(50), comment='数据格式: csv/json/txt/jpeg/png等')

    tags = Column(String(500), comment='标签 (逗号分隔)')
    is_public = Column(Integer, default=0, comment='是否公开')
    is_active = Column(Integer, default=1, comment='是否启用')

    created_by = Column(Integer, comment='创建者')
    updated_by = Column(Integer, comment='更新者')
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(Integer, default=0, comment='是否删除')

    version = Column(Integer, default=1, comment='版本号')
    file_hash = Column(String(64), comment='文件哈希')
    file_size = Column(Integer, comment='文件大小(字节)')

    # 新增: 元数据 (JSON格式存储)
    metadata = Column(Text, comment='元数据(JSON格式)')

    def to_dict(self):
        return {
            'id': self.id,
            'dataset_name': self.dataset_name,
            'dataset_type': self.dataset_type,
            'task_type': self.task_type,
            'data_size': self.data_size,
            'file_path': self.file_path,
            'description': self.description,
            'data_format': self.data_format,
            'tags': self.tags.split(',') if self.tags else [],
            'is_public': bool(self.is_public),
            'is_active': bool(self.is_active),
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'version': self.version,
            'file_size': self.file_size,
            'metadata': json.loads(self.metadata) if self.metadata else {}
        }
```

---

## 🔧 Phase 3: API定制 (1-2天) - 定制预测接口

### 3.1 通用预测接口

**文件**: `backend/app/api/v1/deployment.py`

```python
"""
模型部署API - 通用化改造
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, Union, List, Dict, Any
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

router = APIRouter()

class TextGenerationRequest(BaseModel):
    """文本生成请求"""
    text: str
    max_length: int = 512
    temperature: float = 0.7
    top_p: float = 0.9

class TextClassificationRequest(BaseModel):
    """文本分类请求"""
    text: str
    return_probs: bool = False

class ImageClassificationRequest(BaseModel):
    """图像分类请求"""
    image_url: str
    top_k: int = 5

@router.post("/predict/text-generation")
async def predict_text_generation(
    request: TextGenerationRequest,
    deployment_id: int
):
    """文本生成预测"""
    # 加载模型
    model = load_deployment_model(deployment_id)

    # 生成文本
    inputs = model.tokenizer(request.text, return_tensors="pt")
    outputs = model.model.generate(
        **inputs,
        max_length=request.max_length,
        temperature=request.temperature,
        top_p=request.top_p
    )

    result = model.tokenizer.decode(outputs[0], skip_special_tokens=True)

    return {
        "input": request.text,
        "output": result,
        "deployment_id": deployment_id
    }

@router.post("/predict/text-classification")
async def predict_text_classification(
    request: TextClassificationRequest,
    deployment_id: int
):
    """文本分类预测"""
    model = load_deployment_model(deployment_id)

    # 预测
    inputs = model.tokenizer(request.text, return_tensors="pt")
    outputs = model.model(**inputs)

    predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)

    result = {
        "input": request.text,
        "predictions": [
            {
                "label": label,
                "score": float(score)
            }
            for label, score in zip(model.config.labels, predictions[0])
        ],
        "deployment_id": deployment_id
    }

    return result

@router.post("/predict/image-classification")
async def predict_image_classification(
    request: ImageClassificationRequest,
    deployment_id: int
):
    """图像分类预测"""
    model = load_deployment_model(deployment_id)

    # 加载并处理图像
    image = load_image_from_url(request.image_url)
    inputs = model.processor(images=image, return_tensors="pt")

    # 预测
    outputs = model.model(**inputs)
    predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)

    # Top-K预测
    top_k_probs, top_k_indices = torch.topk(predictions[0], request.top_k)

    result = {
        "image_url": request.image_url,
        "predictions": [
            {
                "label": model.config.labels[idx],
                "score": float(prob)
            }
            for prob, idx in zip(top_k_probs, top_k_indices)
        ],
        "deployment_id": deployment_id
    }

    return result
```

---

## 📝 Phase 4: 文档更新 (1天)

### 4.1 更新所有文档

需要更新的文档列表:
1. README.md
2. docs/README.md
3. docs/用户手册.md
4. docs/部署指南.md
5. docs/开发指南.md
6. product/产品符合度检查报告.md
7. 其他所有提到"医保"的文档

**全局替换命令**:
```bash
# 在所有Markdown文件中替换
cd 医保平台
find . -name "*.md" -type f -exec sed -i '' 's/医保AI平台/通用AI模型管理平台/g' {} \;
find . -name "*.md" -type f -exec sed -i '' 's/医保/AI/g' {} \;
```

---

## 🎯 改造后的效果

### 可以支持的场景

✅ **文本生成**
- GPT-2微调
- LLaMA微调
- Qwen微调
- 对话系统训练
- 代码生成模型

✅ **文本分类**
- 情感分析
- 垃圾邮件检测
- 新闻分类
- 评论审核

✅ **序列标注**
- 命名实体识别(NER)
- 词性标注
- 分词

✅ **问答系统**
- 抽取式问答
- 阅读理解

✅ **图像分类**
- 图像识别
- 场景分类

✅ **推荐系统**
- 商品推荐
- 内容推荐

---

## 📊 改造对比

| 项目 | 改造前 (医保专用) | 改造后 (通用平台) |
|------|------------------|------------------|
| **标题** | 医保AI平台 | 通用AI模型管理平台 |
| **支持模型** | GPT-2, BERT | GPT-2, BERT, LLaMA, Qwen, ViT等 |
| **数据集类型** | 医疗文本数据 | 文本/图像/音频/视频 |
| **任务类型** | 问答/分类 | 生成/分类/标注/问答/推荐等 |
| **API接口** | 固定格式 | 可定制化 |
| **适用场景** | 医保领域 | 通用AI开发 |

---

## ✅ 改造检查清单

### 最小改造 (必需)
- [ ] 修改所有"医保AI平台"为"通用AI模型管理平台"
- [ ] 更新前端Logo和标题
- [ ] 更新后端API标题和描述
- [ ] 更新README.md
- [ ] 清空示例数据 (可选)

### 功能扩展 (推荐)
- [ ] 添加新模型类型支持
- [ ] 扩展数据集类型
- [ ] 定制API接口
- [ ] 更新用户手册

### 深度定制 (可选)
- [ ] 重新设计UI
- [ ] 添加新功能
- [ ] 性能优化
- [ ] 多语言支持

---

## 🚀 快速开始改造

### Step 1: 一键替换文案
```bash
cd 医保平台
# 替换所有Markdown文件
find . -name "*.md" -type f -exec sed -i '' 's/医保AI平台/通用AI模型管理平台/g' {} \;
```

### Step 2: 修改前端配置
```bash
cd frontend
# 修改 index.html 和 App.tsx
# 修改所有页面的标题
```

### Step 3: 修改后端配置
```bash
cd backend
# 修改 main.py 的FastAPI配置
```

### Step 4: 测试运行
```bash
# 后端
cd backend
uvicorn app.main:app --reload

# 前端
cd frontend
npm run dev

# 访问 http://localhost:5173
```

---

## 💡 改造建议

1. **渐进式改造**: 先做最小改造,能跑起来,再逐步添加新功能
2. **保持兼容**: 不要破坏现有功能,只是扩展
3. **充分测试**: 每次改造后都要测试原有功能
4. **文档同步**: 代码和文档同步更新
5. **保留医保版本**: 可以另开一个分支,保留医保专用版本

---

## 📞 改造支持

如果遇到问题:
1. 检查配置文件是否正确
2. 查看后端日志: `backend/logs/app.log`
3. 查看前端控制台错误
4. 参考现有代码示例

---

**改造完成后,你就拥有了一个通用的AI模型管理平台!** 🎉

可以用于:
- 公司内部的AI模型开发
- 学术研究项目
- 教学演示平台
- 个人AI项目托管

**改造时间**: 2026-01-06
**文档版本**: v1.0
**维护者**: Claude Code AI
