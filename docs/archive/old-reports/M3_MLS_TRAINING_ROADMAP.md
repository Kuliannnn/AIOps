# M3 MacBook Pro 本地真实训练实施路线图

**目标**: 在 M3 MacBook Pro 上使用 PyTorch + MPS 实现完整的模型训练、评估和部署

**实施时间**: 预计 3-5 天

---

## 📋 实施流程

### 阶段1: 环境准备 (Day 1 - 2小时)

#### 1.1 安装PyTorch MPS支持

**文件**: `backend/requirements-m3.txt`

```txt
# PyTorch with MPS support
torch>=2.0.0
torchvision>=0.15.0
torchaudio>=2.0.0

# Transformers
transformers>=4.35.0
datasets>=2.14.0
accelerate>=0.24.0
tokenizers>=0.14.0

# Evaluation
scikit-learn>=1.3.0
numpy>=1.24.0

# Utilities
tqdm>=4.66.0
tensorboard>=2.14.0
```

**命令**:
```bash
cd backend
source venv/bin/activate
pip install -r requirements-m3.txt
```

#### 1.2 验证MPS可用性

**新建文件**: `backend/tests/test_mps_setup.py`

```python
"""
MPS设备验证测试
"""
import torch

def test_mps_available():
    """测试MPS是否可用"""
    assert torch.backends.mps.is_available(), "MPS不可用"
    print("✅ MPS可用")

def test_mps_built():
    """测试MPS是否已构建"""
    assert torch.backends.mps.is_built(), "MPS未构建"
    print("✅ MPS已构建")

def test_mps_device():
    """测试MPS设备创建"""
    device = torch.device("mps")
    print(f"✅ MPS设备创建成功: {device}")

def test_simple_tensor_operation():
    """测试简单张量运算"""
    device = torch.device("mps")
    x = torch.randn(10, 10).to(device)
    y = torch.randn(10, 10).to(device)
    z = x + y
    assert z.shape == (10, 10), "张量运算失败"
    print("✅ MPS张量运算正常")

if __name__ == "__main__":
    test_mps_available()
    test_mps_built()
    test_mps_device()
    test_simple_tensor_operation()
    print("\n🎉 所有MPS测试通过！")
```

**执行测试**:
```bash
cd backend
python tests/test_mps_setup.py
```

---

### 阶段2: 真实训练执行器 (Day 1 - 3小时)

#### 2.1 创建MPS训练执行器

**新建文件**: `backend/app/services/mps_training_executor.py`

```python
"""
MPS真实训练执行器 - 支持Apple Silicon GPU加速
"""
import torch
import torch.nn as nn
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from datasets import Dataset
from sqlalchemy.orm import Session
import logging
import json
from typing import Dict, Any
from tqdm import tqdm

from app.models.training import TrainingTask
from app.models.model import ModelInfo
from app.models.dataset import Dataset

logger = logging.getLogger(__name__)


class MPSTrainingExecutor:
    """MPS训练执行器"""

    def __init__(self, db: Session):
        self.db = db
        self.device = self._get_device()
        logger.info(f"🚀 使用设备: {self.device}")

    def _get_device(self) -> torch.device:
        """获取最佳可用设备"""
        if torch.backends.mps.is_available():
            device = torch.device("mps")
            logger.info("✅ 使用Apple Silicon GPU加速")
            return device
        elif torch.cuda.is_available():
            device = torch.device("cuda")
            logger.info("✅ 使用NVIDIA CUDA加速")
            return device
        else:
            device = torch.device("cpu")
            logger.warning("⚠️ 使用CPU训练（速度较慢）")
            return device

    async def execute_training(self, task_id: int):
        """执行真实训练"""
        # 1. 加载任务信息
        task = self.db.query(TrainingTask).filter(
            TrainingTask.id == task_id
        ).first()

        if not task:
            raise ValueError(f"Task {task_id} not found")

        logger.info(f"🎯 开始训练任务: {task.task_name}")

        # 2. 更新状态为训练中
        task.training_status = 2  # 训练中
        self.db.commit()

        try:
            # 3. 加载数据集
            logger.info(f"📊 加载数据集 ID={task.dataset_id}")
            train_dataset, eval_dataset = self._load_dataset(task.dataset_id)

            # 4. 加载模型
            logger.info(f"🤖 加载模型 ID={task.model_id}")
            model, tokenizer = self._load_model(task.model_id)

            # 5. 配置训练参数
            hyperparams = task.hyperparameters or {}
            training_args = TrainingArguments(
                output_dir=f"./checkpoints/training_{task_id}",
                num_train_epochs=hyperparams.get('epochs', 3),
                per_device_train_batch_size=hyperparams.get('batch_size', 4),
                per_device_eval_batch_size=hyperparams.get('batch_size', 4),
                warmup_steps=hyperparams.get('warmup_steps', 100),
                logging_steps=hyperparams.get('logging_steps', 10),
                save_steps=hyperparams.get('save_steps', 500),
                evaluation_strategy="steps" if eval_dataset else "no",
                eval_steps=hyperparams.get('eval_steps', 500),
                learning_rate=hyperparams.get('learning_rate', 5e-5),
                fp16=False,  # MPS暂不支持fp16
                use_mps_device=True,  # 启用MPS
                report_to="none",
                save_total_limit=2,
                load_best_model_at_end=True if eval_dataset else False,
            )

            # 6. 创建数据整理器
            data_collator = DataCollatorForLanguageModeling(
                tokenizer=tokenizer,
                mlm=False,
            )

            # 7. 创建训练器
            trainer = Trainer(
                model=model,
                args=training_args,
                train_dataset=train_dataset,
                eval_dataset=eval_dataset,
                data_collator=data_collator,
            )

            # 8. 添加进度回调
            trainer.add_callback(
                TrainingProgressCallback(task, self.db, self.device)
            )

            # 9. 开始训练
            logger.info(f"🏋️ 开始训练...")
            trainer.train()

            # 10. 保存模型
            model_path = f"./models/training_{task_id}"
            trainer.save_model(model_path)
            tokenizer.save_pretrained(model_path)

            # 11. 更新最终状态
            task.training_status = 3  # 已完成
            task.training_progress = 100
            task.final_loss = trainer.state.log_history[-1].get('loss', 0)
            task.model_path = model_path
            self.db.commit()

            logger.info(f"✅ 训练完成！模型保存在: {model_path}")

        except Exception as e:
            logger.error(f"❌ 训练失败: {e}", exc_info=True)
            task.training_status = 4  # 失败
            task.error_message = str(e)
            self.db.commit()
            raise

    def _load_dataset(self, dataset_id: int):
        """加载数据集"""
        dataset_record = self.db.query(Dataset).filter(
            Dataset.id == dataset_id
        ).first()

        if not dataset_record:
            raise ValueError(f"Dataset {dataset_id} not found")

        # 使用Hugging Face数据集作为示例
        # 实际应该从数据库加载你的医保数据
        from datasets import load_dataset

        # 加载中文数据集示例
        dataset = load_dataset("lansinuote/ChnSentiCorp", split="train")

        # 只取前1000条做示例
        dataset = dataset.select(range(min(1000, len(dataset))))

        # 简单的tokenization
        tokenizer = AutoTokenizer.from_pretrained("bert-base-chinese")
        tokenizer.pad_token = tokenizer.eos_token

        def tokenize_function(examples):
            return tokenizer(
                examples["text"],
                truncation=True,
                max_length=128,
                padding="max_length"
            )

        tokenized = dataset.map(tokenize_function, batched=True)
        tokenized = tokenized.remove_columns(["text"])

        # 简单分割训练集和验证集
        split = tokenized.train_test_split(test_size=0.1)
        train_dataset = split["train"]
        eval_dataset = split["test"]

        return train_dataset, eval_dataset

    def _load_model(self, model_id: int):
        """加载模型"""
        model_record = self.db.query(ModelInfo).filter(
            ModelInfo.id == model_id
        ).first()

        if not model_record:
            raise ValueError(f"Model {model_id} not found")

        # 使用中文BERT作为基础模型
        model_name = "bert-base-chinese"

        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForCausalLM.from_pretrained(model_name)

        # 移动到MPS设备
        model.to(self.device)

        return model, tokenizer


class TrainingProgressCallback:
    """训练进度回调"""

    def __init__(self, task, db, device):
        self.task = task
        self.db = db
        self.device = device
        self.step_count = 0

    def on_step_end(self, args, state, control, **kwargs):
        """每个step结束时调用"""
        # 更新训练进度
        if state.max_steps > 0:
            progress = (state.global_step / state.max_steps) * 100
            self.task.training_progress = min(progress, 99)
        else:
            self.task.training_progress = min(state.global_step, 99)

        # 记录loss曲线
        if state.log_history:
            latest_loss = state.log_history[-1].get('loss', 0)
            loss_curve = json.loads(self.task.loss_curve or "[]")
            loss_curve.append({
                "step": state.global_step,
                "loss": float(latest_loss),
                "timestamp": int(time.time())
            })
            self.task.loss_curve = json.dumps(loss_curve)

        # 每10步提交一次
        self.step_count += 1
        if self.step_count % 10 == 0:
            self.db.commit()
            logger.info(
                f"Step {state.global_step}: "
                f"Loss={latest_loss:.4f}, "
                f"Progress={self.task.training_progress:.1f}%"
            )

    def on_train_end(self, args, state, control, **kwargs):
        """训练结束时调用"""
        logger.info("🎉 训练完成！")
```

#### 2.2 修改API路由使用真实训练器

**修改文件**: `backend/app/api/v1/training.py`

```python
# 修改前
from app.services.training_executor import training_executor

# 修改后
from app.services.mps_training_executor import MPSTrainingExecutor

# 在start_training函数中
@router.post("/{task_id}/start")
async def start_training(
    task_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """启动训练"""
    try:
        service = TrainingService(db)
        task = service.start_training(task_id, user_id=1)

        # 使用MPS训练执行器
        executor = MPSTrainingExecutor(db)
        background_tasks.add_task(executor.execute_training, task_id)

        return task
    except Exception as e:
        logger.error(f"启动训练失败: {e}")
        raise HTTPException(status_code=500, detail="启动失败")
```

---

### 阶段3: 真实评估执行器 (Day 2 - 2小时)

#### 3.1 创建MPS评估执行器

**新建文件**: `backend/app/services/mps_evaluation_executor.py`

```python
"""
MPS真实评估执行器
"""
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
from sqlalchemy.orm import Session
import logging
import json
import numpy as np

from app.models.evaluation import EvaluationTask
from app.models.model import ModelInfo
from app.models.dataset import Dataset

logger = logging.getLogger(__name__)


class MPSEvaluationExecutor:
    """MPS评估执行器"""

    def __init__(self, db: Session):
        self.db = db
        self.device = self._get_device()

    def _get_device(self) -> torch.device:
        """获取最佳可用设备"""
        if torch.backends.mps.is_available():
            return torch.device("mps")
        elif torch.cuda.is_available():
            return torch.device("cuda")
        else:
            return torch.device("cpu")

    async def execute_evaluation(self, task_id: int):
        """执行真实评估"""
        # 1. 加载任务
        task = self.db.query(EvaluationTask).filter(
            EvaluationTask.id == task_id
        ).first()

        if not task:
            raise ValueError(f"Task {task_id} not found")

        logger.info(f"🎯 开始评估任务: {task.task_name}")

        # 2. 更新状态
        task.evaluation_status = 2  # 评估中
        self.db.commit()

        try:
            # 3. 加载模型
            logger.info(f"🤖 加载模型 ID={task.model_id}")
            model_path = self._get_model_path(task.model_id)
            model, tokenizer = self._load_model(model_path)

            # 4. 加载数据集
            logger.info(f"📊 加载数据集 ID={task.dataset_id}")
            test_dataset = self._load_test_data(task.dataset_id, tokenizer)

            # 5. 执行推理
            logger.info("🔍 开始推理...")
            predictions, true_labels = self._inference(model, test_dataset)

            # 6. 计算指标
            logger.info("📈 计算评估指标...")
            metrics = self._calculate_metrics(predictions, true_labels)

            # 7. 保存结果
            task.evaluation_status = 3  # 已完成
            task.evaluation_result = json.dumps(metrics, ensure_ascii=False, indent=2)
            task.overall_score = metrics['accuracy'] * 100
            self.db.commit()

            logger.info(f"✅ 评估完成: Accuracy={metrics['accuracy']:.4f}")

        except Exception as e:
            logger.error(f"❌ 评估失败: {e}", exc_info=True)
            task.evaluation_status = 4  # 失败
            self.db.commit()
            raise

    def _get_model_path(self, model_id: int) -> str:
        """获取模型路径"""
        model_record = self.db.query(ModelInfo).filter(
            ModelInfo.id == model_id
        ).first()

        if model_record and model_record.model_path:
            return model_record.model_path
        else:
            # 使用默认模型
            return "bert-base-chinese"

    def _load_model(self, model_path: str):
        """加载模型"""
        tokenizer = AutoTokenizer.from_pretrained(model_path)
        model = AutoModelForSequenceClassification.from_pretrained(model_path)
        model.to(self.device)
        model.eval()
        return model, tokenizer

    def _load_test_data(self, dataset_id: int, tokenizer):
        """加载测试数据"""
        # 简化示例：使用合成数据
        from datasets import load_dataset

        dataset = load_dataset("lansinuote/ChnSentiCorp", split="test")
        dataset = dataset.select(range(min(500, len(dataset))))

        def tokenize_function(examples):
            return tokenizer(
                examples["text"],
                truncation=True,
                max_length=128,
                padding="max_length"
            )

        tokenized = dataset.map(tokenize_function, batched=True)
        return tokenized

    def _inference(self, model, dataset):
        """执行推理"""
        predictions = []
        true_labels = []

        with torch.no_grad():
            for item in dataset:
                inputs = {
                    k: torch.tensor(v).unsqueeze(0).to(self.device)
                    for k, v in item.items()
                    if k in ['input_ids', 'attention_mask']
                }

                outputs = model(**inputs)
                preds = torch.argmax(outputs.logits, dim=-1)

                predictions.extend(preds.cpu().numpy())
                if 'label' in item:
                    true_labels.append(item['label'])

        return predictions, true_labels

    def _calculate_metrics(self, predictions, true_labels):
        """计算评估指标"""
        accuracy = accuracy_score(true_labels, predictions)
        precision, recall, f1, _ = precision_recall_fscore_support(
            true_labels, predictions, average='weighted', zero_division=0
        )
        cm = confusion_matrix(true_labels, predictions)

        return {
            "accuracy": float(accuracy),
            "precision": float(precision),
            "recall": float(recall),
            "f1_score": float(f1),
            "confusion_matrix": cm.tolist(),
            "total_samples": len(predictions)
        }
```

---

### 阶段4: 真实部署服务 (Day 2 - 3小时)

#### 4.1 创建推理服务器

**新建文件**: `backend/inference_server.py`

```python
"""
独立推理服务 - FastAPI
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
import os
import logging

logger = logging.getLogger(__name__)

app = FastAPI(title="模型推理服务")

# 全局模型实例
model = None
tokenizer = None
device = None


class PredictRequest(BaseModel):
    text: str
    max_length: int = 100


class PredictResponse(BaseModel):
    generated_text: str
    model_info: dict


class HealthResponse(BaseModel):
    status: str
    device: str
    model_loaded: bool


@app.on_event("startup")
async def load_model():
    """启动时加载模型"""
    global model, tokenizer, device

    model_path = os.getenv("MODEL_PATH", "bert-base-chinese")

    # 选择设备
    if torch.backends.mps.is_available():
        device = torch.device("mps")
        logger.info("✅ 使用MPS设备")
    elif torch.cuda.is_available():
        device = torch.device("cuda")
        logger.info("✅ 使用CUDA设备")
    else:
        device = torch.device("cpu")
        logger.info("⚠️ 使用CPU设备")

    try:
        logger.info(f"🤖 加载模型: {model_path}")
        tokenizer = AutoTokenizer.from_pretrained(model_path)
        model = AutoModelForCausalLM.from_pretrained(model_path)
        model.to(device)
        model.eval()
        logger.info("✅ 模型加载成功")
    except Exception as e:
        logger.error(f"❌ 模型加载失败: {e}")
        model = None


@app.get("/health", response_model=HealthResponse)
async def health():
    """健康检查"""
    return HealthResponse(
        status="healthy" if model is not None else "unhealthy",
        device=str(device) if device else "unknown",
        model_loaded=model is not None
    )


@app.post("/predict", response_model=PredictResponse)
async def predict(request: PredictRequest):
    """推理接口"""
    if model is None or tokenizer is None:
        raise HTTPException(status_code=503, detail="模型未加载")

    try:
        # Tokenize
        inputs = tokenizer(
            request.text,
            return_tensors="pt",
            truncation=True,
            max_length=512
        )
        inputs = {k: v.to(device) for k, v in inputs.items()}

        # Generate
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_length=request.max_length,
                do_sample=True,
                top_p=0.95,
                top_k=50,
                temperature=0.7
            )

        # Decode
        generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)

        return PredictResponse(
            generated_text=generated_text,
            model_info={
                "device": str(device),
                "model_path": os.getenv("MODEL_PATH", "bert-base-chinese")
            }
        )

    except Exception as e:
        logger.error(f"推理失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
```

#### 4.2 创建部署执行器

**新建文件**: `backend/app/services/mps_deployment_executor.py`

```python
"""
MPS部署执行器
"""
import subprocess
import requests
import time
import logging
from sqlalchemy.orm import Session

from app.models.deployment import ModelDeployment

logger = logging.getLogger(__name__)


class MPSDeploymentExecutor:
    """MPS部署执行器"""

    def __init__(self, db: Session):
        self.db = db
        self.active_processes = {}
        self.used_ports = set()

    async def execute_deployment(self, deployment_id: int):
        """启动推理服务"""
        deployment = self.db.query(ModelDeployment).filter(
            ModelDeployment.id == deployment_id
        ).first()

        if not deployment:
            raise ValueError(f"Deployment {deployment_id} not found")

        logger.info(f"🚀 开始部署: {deployment.deployment_name}")

        # 更新状态
        deployment.deploy_status = 2  # 启动中
        self.db.commit()

        try:
            # 1. 获取模型路径
            model_path = self._get_model_path(deployment.model_id)

            # 2. 选择端口
            port = self._get_available_port()
            logger.info(f"📡 分配端口: {port}")

            # 3. 启动推理服务
            process = self._start_inference_server(model_path, port)
            self.active_processes[deployment_id] = process

            # 4. 等待服务就绪
            self._wait_for_service_ready(port, timeout=60)

            # 5. 更新状态
            deployment.endpoint_url = f"http://localhost:{port}"
            deployment.deploy_status = 3  # 运行中
            deployment.port = port
            self.db.commit()

            logger.info(f"✅ 部署成功: {deployment.endpoint_url}")

        except Exception as e:
            logger.error(f"❌ 部署失败: {e}")
            deployment.deploy_status = 5  # 失败
            self.db.commit()
            raise

    def _get_model_path(self, model_id: int) -> str:
        """获取模型路径"""
        from app.models.model import ModelInfo
        model_record = self.db.query(ModelInfo).filter(
            ModelInfo.id == model_id
        ).first()

        if model_record and model_record.model_path:
            return model_record.model_path
        else:
            return "bert-base-chinese"

    def _get_available_port(self) -> int:
        """获取可用端口"""
        import socket
        for port in range(8001, 9000):
            if port in self.used_ports:
                continue
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.bind(('localhost', port))
                    self.used_ports.add(port)
                    return port
            except OSError:
                continue
        raise RuntimeError("No available port")

    def _start_inference_server(self, model_path: str, port: int):
        """启动推理服务进程"""
        import os
        env = os.environ.copy()
        env["MODEL_PATH"] = model_path

        cmd = [
            "python", "-m", "uvicorn",
            "inference_server:app",
            f"--port={port}",
            "--host=0.0.0.0"
        ]

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            cwd="backend"
        )

        logger.info(f"📦 启动进程 PID={process.pid}")
        return process

    def _wait_for_service_ready(self, port: int, timeout: int = 60):
        """等待服务就绪"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                response = requests.get(f"http://localhost:{port}/health", timeout=2)
                if response.status_code == 200:
                    return True
            except:
                pass
            time.sleep(2)

        raise TimeoutError(f"Service not ready after {timeout} seconds")

    def stop_deployment(self, deployment_id: int):
        """停止部署"""
        if deployment_id in self.active_processes:
            process = self.active_processes[deployment_id]
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
            del self.active_processes[deployment_id]

        # 更新数据库
        deployment = self.db.query(ModelDeployment).filter(
            ModelDeployment.id == deployment_id
        ).first()
        deployment.deploy_status = 4  # 已停止
        self.db.commit()
```

---

### 阶段5: 集成测试 (Day 3 - 4小时)

#### 5.1 创建训练测试

**新建文件**: `backend/tests/test_real_training.py`

```python
"""
真实训练集成测试
"""
import pytest
import asyncio
from sqlalchemy.orm import Session

from app.services.mps_training_executor import MPSTrainingExecutor
from app.services.training import TrainingService


@pytest.mark.integration
def test_create_and_start_training(db: Session):
    """测试创建并启动训练任务"""
    # 1. 创建训练任务
    service = TrainingService(db)
    task_data = {
        "task_name": "MPS测试训练",
        "model_id": 1,
        "dataset_id": 1,
        "hyperparameters": {
            "epochs": 1,
            "batch_size": 4,
            "learning_rate": 5e-5,
            "max_steps": 20  # 只训练20步
        }
    }

    task = service.create(task_data, user_id=1)
    assert task.id is not None
    assert task.training_status == 1  # 待训练

    # 2. 启动训练
    executor = MPSTrainingExecutor(db)
    asyncio.run(executor.execute_training(task.id))

    # 3. 验证结果
    db.refresh(task)
    assert task.training_status == 3  # 已完成
    assert task.training_progress == 100
    assert task.final_loss > 0
    assert task.model_path is not None

    print(f"✅ 训练完成！最终Loss: {task.final_loss:.4f}")


@pytest.mark.integration
def test_training_with_invalid_dataset(db: Session):
    """测试使用无效数据集"""
    service = TrainingService(db)
    task_data = {
        "task_name": "无效数据集测试",
        "model_id": 1,
        "dataset_id": 99999,  # 不存在的数据集
    }

    with pytest.raises(ValueError):
        task = service.create(task_data, user_id=1)
        executor = MPSTrainingExecutor(db)
        asyncio.run(executor.execute_training(task.id))
```

#### 5.2 创建评估测试

**新建文件**: `backend/tests/test_real_evaluation.py`

```python
"""
真实评估集成测试
"""
import pytest
import asyncio
from sqlalchemy.orm import Session

from app.services.mps_evaluation_executor import MPSEvaluationExecutor
from app.services.evaluation import EvaluationService


@pytest.mark.integration
def test_create_and_start_evaluation(db: Session):
    """测试创建并启动评估任务"""
    # 1. 创建评估任务
    service = EvaluationService(db)
    task_data = {
        "task_name": "MPS测试评估",
        "model_id": 1,
        "dataset_id": 1,
        "evaluation_mode": 1
    }

    task = service.create(task_data, user_id=1)
    assert task.id is not None
    assert task.evaluation_status == 1  # 待评估

    # 2. 启动评估
    executor = MPSEvaluationExecutor(db)
    asyncio.run(executor.execute_evaluation(task.id))

    # 3. 验证结果
    db.refresh(task)
    assert task.evaluation_status == 3  # 已完成
    assert task.overall_score > 0
    assert task.evaluation_result is not None

    import json
    result = json.loads(task.evaluation_result)
    assert "accuracy" in result
    assert "precision" in result
    assert "f1_score" in result

    print(f"✅ 评估完成！Accuracy: {result['accuracy']:.4f}")
```

#### 5.3 创建部署测试

**新建文件**: `backend/tests/test_real_deployment.py`

```python
"""
真实部署集成测试
"""
import pytest
import asyncio
import requests
from sqlalchemy.orm import Session

from app.services.mps_deployment_executor import MPSDeploymentExecutor
from app.services.deployment import DeploymentService


@pytest.mark.integration
def test_create_and_start_deployment(db: Session):
    """测试创建并启动部署"""
    # 1. 创建部署任务
    service = DeploymentService(db)
    deployment_data = {
        "deployment_name": "MPS测试部署",
        "model_id": 1,
        "instance_count": 1,
        "deployment_strategy": 1
    }

    deployment = service.create(deployment_data, user_id=1)
    assert deployment.id is not None
    assert deployment.deploy_status == 1  # 待部署

    # 2. 启动部署
    executor = MPSDeploymentExecutor(db)
    asyncio.run(executor.execute_deployment(deployment.id))

    # 3. 验证结果
    db.refresh(deployment)
    assert deployment.deploy_status == 3  # 运行中
    assert deployment.endpoint_url is not None

    # 4. 测试推理接口
    response = requests.get(f"{deployment.endpoint_url}/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["model_loaded"] is True

    print(f"✅ 部署成功！端点: {deployment.endpoint_url}")

    # 5. 清理：停止部署
    executor.stop_deployment(deployment.id)
    db.refresh(deployment)
    assert deployment.deploy_status == 4  # 已停止
```

---

### 阶段6: 代码质量检查 (Day 4 - 2小时)

#### 6.1 运行Lint检查

```bash
# Python代码检查
cd backend
flake8 app/services/mps_*.py --max-line-length=100
black app/services/mps_*.py --check
isort app/services/mps_*.py --check-only

# 如果有错误，自动修复
black app/services/mps_*.py
isort app/services/mps_*.py
```

#### 6.2 运行类型检查

```bash
# 类型检查
mypy app/services/mps_training_executor.py --ignore-missing-imports
```

---

### 阶段7: 完整端到端测试 (Day 4 - 3小时)

#### 7.1 创建E2E测试

**新建文件**: `backend/tests/test_e2e_mls_pipeline.py`

```python
"""
端到端ML流水线测试
"""
import pytest
import asyncio
from sqlalchemy.orm import Session


@pytest.mark.integration
@pytest.mark.e2e
def test_full_ml_pipeline(db: Session):
    """测试完整的机器学习流水线"""
    # 1. 训练
    print("\n" + "="*50)
    print("📦 步骤1: 训练模型")
    print("="*50)
    from app.services.mps_training_executor import MPSTrainingExecutor
    from app.services.training import TrainingService

    training_service = TrainingService(db)
    task = training_service.create({
        "task_name": "E2E测试训练",
        "model_id": 1,
        "dataset_id": 1,
        "hyperparameters": {"epochs": 1, "batch_size": 4, "max_steps": 20}
    }, user_id=1)

    training_executor = MPSTrainingExecutor(db)
    asyncio.run(training_executor.execute_training(task.id))
    assert task.training_status == 3

    # 2. 评估
    print("\n" + "="*50)
    print("🔍 步骤2: 评估模型")
    print("="*50)
    from app.services.mps_evaluation_executor import MPSEvaluationExecutor
    from app.services.evaluation import EvaluationService

    eval_service = EvaluationService(db)
    eval_task = eval_service.create({
        "task_name": "E2E测试评估",
        "model_id": 1,
        "dataset_id": 1,
        "evaluation_mode": 1
    }, user_id=1)

    eval_executor = MPSEvaluationExecutor(db)
    asyncio.run(eval_executor.execute_evaluation(eval_task.id))
    assert eval_task.evaluation_status == 3

    # 3. 部署
    print("\n" + "="*50)
    print("🚀 步骤3: 部署模型")
    print("="*50)
    from app.services.mps_deployment_executor import MPSDeploymentExecutor
    from app.services.deployment import DeploymentService

    deployment_service = DeploymentService(db)
    deployment = deployment_service.create({
        "deployment_name": "E2E测试部署",
        "model_id": 1,
        "instance_count": 1
    }, user_id=1)

    deployment_executor = MPSDeploymentExecutor(db)
    asyncio.run(deployment_executor.execute_deployment(deployment.id))
    assert deployment.deploy_status == 3

    # 4. 推理测试
    print("\n" + "="*50)
    print("🎯 步骤4: 测试推理")
    print("="*50)
    import requests
    response = requests.post(f"{deployment.endpoint_url}/predict", json={
        "text": "这是一个测试文本",
        "max_length": 50
    })
    assert response.status_code == 200

    # 5. 清理
    deployment_executor.stop_deployment(deployment.id)

    print("\n" + "="*50)
    print("🎉 E2E测试全部通过！")
    print("="*50)
```

#### 7.2 运行所有测试

```bash
# 运行所有集成测试
cd backend
pytest tests/test_real_training.py -v -s
pytest tests/test_real_evaluation.py -v -s
pytest tests/test_real_deployment.py -v -s
pytest tests/test_e2e_mls_pipeline.py -v -s

# 生成测试报告
pytest tests/ --cov=app/services/mps_* --html=test-report.html
```

---

### 阶段8: Debug与修复 (Day 5 - 按需)

#### 8.1 常见问题排查

**问题1: MPS设备错误**
```python
# 解决方案：确保使用最新的PyTorch
pip install --upgrade torch
```

**问题2: 内存溢出**
```python
# 解决方案：减小batch size
hyperparameters = {
    "batch_size": 2,  # 从4减小到2
}
```

**问题3: 训练不收敛**
```python
# 解决方案：调整学习率
hyperparameters = {
    "learning_rate": 3e-5,  # 降低学习率
}
```

#### 8.2 日志调试

```python
# 启用详细日志
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 📋 实施检查清单

### Day 1: 环境和训练
- [ ] 安装PyTorch MPS依赖
- [ ] 通过MPS设备测试
- [ ] 创建真实训练执行器
- [ ] 修改API路由
- [ ] 完成训练功能测试

### Day 2: 评估和部署
- [ ] 创建真实评估执行器
- [ ] 创建推理服务
- [ ] 创建部署执行器
- [ ] 完成评估测试
- [ ] 完成部署测试

### Day 3: 集成测试
- [ ] 编写训练测试用例
- [ ] 编写评估测试用例
- [ ] 编写部署测试用例
- [ ] 所有测试通过

### Day 4: 代码质量和E2E
- [ ] 通过flake8检查
- [ ] 通过black格式化
- [ ] 通过类型检查
- [ ] 完成E2E测试
- [ ] 生成测试报告

### Day 5: Debug和优化
- [ ] 修复所有测试失败
- [ ] 性能优化
- [ ] 文档更新
- [ ] 最终验证

---

## 🎯 成功标准

### 功能要求
- ✅ 能在M3 GPU上训练模型
- ✅ 能评估模型性能
- ✅ 能部署推理服务
- ✅ 所有测试通过

### 性能要求
- ✅ 训练速度 > 10 samples/sec
- ✅ 推理延迟 < 1s
- ✅ 内存占用 < 8GB

### 代码质量要求
- ✅ 通过flake8检查
- ✅ 通过black格式化
- ✅ 测试覆盖率 > 80%
- ✅ 符合项目规范

---

**文档版本**: v1.0
**创建时间**: 2026-01-04
**预计完成**: 2026-01-09
