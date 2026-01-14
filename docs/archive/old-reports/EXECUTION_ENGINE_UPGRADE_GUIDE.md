# 执行引擎升级指南

**目标**: 将模拟执行引擎升级为真实的训练/评估/部署执行引擎

---

## 📋 目录

1. [训练执行引擎升级](#1-训练执行引擎升级)
2. [评估执行引擎升级](#2-评估执行引擎升级)
3. [部署执行引擎升级](#3-部署执行引擎升级)
4. [资源管理升级](#4-资源管理升级)
5. [实施路线图](#5-实施路线图)

---

## 1. 训练执行引擎升级

### 当前实现（模拟）

**文件**: `backend/app/services/training_executor.py`

```python
async def execute_training(self, task_id: int):
    """模拟训练执行"""
    total_steps = 100
    for step in range(total_steps):
        progress = (step + 1) / total_steps * 100
        loss = 1.0 - (step / total_steps) * 0.8
        task.training_progress = progress
        await asyncio.sleep(0.1)  # 模拟耗时
    task.training_status = 3  # 已完成
```

### 方案A: 本地真实训练（推荐入门）

#### 1.1 安装依赖

```bash
cd backend
source venv/bin/activate
pip install torch torchvision transformers datasets
```

**新增依赖** (`backend/requirements.txt`):
```
torch==2.1.0
torchvision==0.16.0
transformers==4.35.0
datasets==2.14.0
accelerate==0.24.0
```

#### 1.2 创建真实训练执行器

**新建文件**: `backend/app/services/real_training_executor.py`

```python
"""
真实训练执行引擎 - 支持本地GPU/CPU训练
"""
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from datasets import Dataset
import logging
import json

logger = logging.getLogger(__name__)

class RealTrainingExecutor:
    """真实训练执行器"""

    def __init__(self, db: Session):
        self.db = db

    async def execute_training(self, task_id: int):
        """执行真实训练"""
        # 1. 加载任务信息
        task = self.db.query(TrainingTask).filter(TrainingTask.id == task_id).first()
        if not task:
            raise ValueError(f"Task {task_id} not found")

        # 2. 更新状态为训练中
        task.training_status = 2  # 训练中
        self.db.commit()

        try:
            # 3. 加载数据集
            dataset = self._load_dataset(task.dataset_id)

            # 4. 加载模型
            model, tokenizer = self._load_model(task.model_id)

            # 5. 配置训练参数
            training_args = TrainingArguments(
                output_dir=f"./checkpoints/training_{task_id}",
                num_train_epochs=task.hyperparameters.get('epochs', 3),
                per_device_train_batch_size=task.hyperparameters.get('batch_size', 8),
                per_device_eval_batch_size=task.hyperparameters.get('batch_size', 8),
                warmup_steps=500,
                logging_steps=100,
                save_steps=1000,
                evaluation_strategy="steps",
                eval_steps=500,
                learning_rate=task.hyperparameters.get('learning_rate', 5e-5),
                fp16=torch.cuda.is_available(),  # 使用混合精度训练
                report_to="none",  # 不上传到wandb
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
                train_dataset=dataset['train'],
                eval_dataset=dataset.get('validation'),
                data_collator=data_collator,
            )

            # 8. 定义回调函数更新进度
            class ProgressCallback(TrainerCallback):
                def __init__(self, task, db):
                    self.task = task
                    self.db = db

                def on_step_end(self, args, state, control, **kwargs):
                    # 更新训练进度
                    progress = (state.global_step / state.max_steps) * 100
                    self.task.training_progress = min(progress, 100)

                    # 记录loss曲线
                    if state.log_history:
                        latest_loss = state.log_history[-1].get('loss', 0)
                        loss_curve = json.loads(task.loss_curve or "[]")
                        loss_curve.append({
                            "step": state.global_step,
                            "loss": latest_loss
                        })
                        task.loss_curve = json.dumps(loss_curve)

                    self.db.commit()

            trainer.add_callback(ProgressCallback(task, self.db))

            # 9. 开始训练
            logger.info(f"Starting training for task {task_id}")
            trainer.train()

            # 10. 保存模型
            trainer.save_model(f"./models/training_{task_id}")
            tokenizer.save_pretrained(f"./models/training_{task_id}")

            # 11. 更新最终状态
            task.training_status = 3  # 已完成
            task.training_progress = 100
            task.final_loss = trainer.state.log_history[-1].get('train_loss', 0)
            task.model_path = f"./models/training_{task_id}"
            self.db.commit()

            logger.info(f"Training {task_id} completed successfully")

        except Exception as e:
            logger.error(f"Training {task_id} failed: {e}")
            task.training_status = 4  # 失败
            task.error_message = str(e)
            self.db.commit()
            raise

    def _load_dataset(self, dataset_id: int):
        """加载数据集"""
        from app.models.dataset import Dataset

        dataset_record = self.db.query(Dataset).filter(Dataset.id == dataset_id).first()
        if not dataset_record:
            raise ValueError(f"Dataset {dataset_id} not found")

        # 从数据库加载数据
        # 这里需要根据你的数据格式调整
        data = []
        # 示例：从数据集表读取文本数据
        # texts = load_texts_from_db(dataset_record)
        # dataset = Dataset.from_dict({"text": texts})

        # 简化示例：使用Hugging Face数据集
        from datasets import load_dataset
        dataset = load_dataset("wikitext", "wikitext-2-raw-v1")

        # Tokenize
        tokenizer = AutoTokenizer.from_pretrained("gpt2")
        tokenizer.pad_token = tokenizer.eos_token

        def tokenize_function(examples):
            return tokenizer(examples["text"], truncation=True, max_length=512)

        tokenized_datasets = dataset.map(tokenize_function, batched=True)
        return tokenized_datasets

    def _load_model(self, model_id: int):
        """加载模型"""
        from app.models.model import ModelInfo

        model_record = self.db.query(ModelInfo).filter(ModelInfo.id == model_id).first()
        if not model_record:
            raise ValueError(f"Model {model_id} not found")

        # 加载预训练模型
        model_name = model_record.model_name or "gpt2"
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForCausalLM.from_pretrained(model_name)

        return model, tokenizer
```

#### 1.3 修改API路由

**文件**: `backend/app/api/v1/training.py`

```python
from app.services.real_training_executor import RealTrainingExecutor

# 替换执行器
# 从: training_executor.execute_training(task_id)
# 到:
executor = RealTrainingExecutor(db)
executor.execute_training(task_id)
```

---

### 方案B: 分布式训练（生产级）

#### 1.1 使用 Kubernetes + Kubeflow

```python
"""
Kubernetes 训练执行器 - 提交训练任务到K8s集群
"""
from kubernetes import client, config
import yaml

class K8sTrainingExecutor:
    """Kubernetes训练执行器"""

    def __init__(self):
        config.load_kube_config()
        self.batch_api = client.BatchV1Api()
        self.core_api = client.CoreV1Api()

    async def execute_training(self, task_id: int):
        """提交Kubernetes Job"""
        job_name = f"training-{task_id}"

        # 定义Job清单
        job = client.V1Job(
            api_version="batch/v1",
            kind="Job",
            metadata=client.V1ObjectMeta(name=job_name),
            spec=client.V1JobSpec(
                template=client.V1PodTemplateSpec(
                    metadata=client.V1ObjectMeta(labels={"app": "training"}),
                    spec=client.V1PodSpec(
                        containers=[
                            client.V1Container(
                                name="trainer",
                                image="your-registry/training:latest",
                                command=["python", "train.py", f"--task-id={task_id}"],
                                resources=client.V1ResourceRequirements(
                                    limits={"nvidia.com/gpu": "1"},
                                    requests={"memory": "8Gi"}
                                )
                            )
                        ],
                        restart_policy="Never"
                    )
                )
            )
        )

        # 创建Job
        self.batch_api.create_namespaced_job(
            namespace="ml-training",
            body=job
        )

        # 监控Job状态（需要轮询或使用watch）
        self._monitor_job(job_name, task_id)

    def _monitor_job(self, job_name: str, task_id: int):
        """监控Job执行状态"""
        # 实现状态监控逻辑
        pass
```

#### 1.2 使用云服务 API

```python
"""
云服务训练执行器 - 调用AWS SageMaker/Azure ML/Google Vertex AI
"""
import boto3

class SageMakerTrainingExecutor:
    """AWS SageMaker训练执行器"""

    def __init__(self):
        self.sagemaker = boto3.client('sagemaker')

    async def execute_training(self, task_id: int):
        """提交SageMaker训练任务"""
        response = self.sagemaker.create_training_job(
            TrainingJobName=f"training-{task_id}",
            AlgorithmSpecification={
                'TrainingImage': 'your-ecr-image',
                'TrainingInputMode': 'File'
            },
            RoleArn='your-sagemaker-role',
            InputDataConfig=[
                {
                    'ChannelName': 'training',
                    'DataSource': {
                        'S3DataSource': {
                            'S3DataType': 'S3Prefix',
                            'S3Uri': f's3://your-bucket/datasets/{dataset_id}/'
                        }
                    }
                }
            ],
            OutputDataConfig={
                'S3OutputPath': f's3://your-bucket/models/{task_id}/'
            },
            ResourceConfig={
                'InstanceType': 'ml.p3.2xlarge',
                'InstanceCount': 1,
                'VolumeSizeInGB': 10
            },
            StoppingCondition={
                'MaxRuntimeInSeconds': 86400
            },
            HyperParameters={
                'epochs': '3',
                'batch-size': '32',
                'learning-rate': '0.001'
            }
        )

        # 监控训练状态
        self._monitor_training_job(response['TrainingJobArn'], task_id)

    def _monitor_training_job(self, job_arn: str, task_id: int):
        """监控SageMaker训练任务"""
        pass
```

---

## 2. 评估执行引擎升级

### 当前实现（模拟）

**文件**: `backend/app/services/evaluation_executor.py`

```python
def run_evaluation(self, task_id: int):
    """模拟评估执行"""
    metrics = {
        "accuracy": 0.85 + random.random() * 0.1,
        "precision": 0.83 + random.random() * 0.1,
    }
```

### 升级为真实评估

**新建文件**: `backend/app/services/real_evaluation_executor.py`

```python
"""
真实评估执行引擎
"""
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import logging

logger = logging.getLogger(__name__)

class RealEvaluationExecutor:
    """真实评估执行器"""

    def __init__(self, db: Session):
        self.db = db

    async def execute_evaluation(self, task_id: int):
        """执行真实评估"""
        # 1. 加载任务
        task = self.db.query(EvaluationTask).filter(EvaluationTask.id == task_id).first()
        task.evaluation_status = 2  # 评估中
        self.db.commit()

        try:
            # 2. 加载模型
            model_path = self._get_model_path(task.model_id)
            model = AutoModelForSequenceClassification.from_pretrained(model_path)
            tokenizer = AutoTokenizer.from_pretrained(model_path)
            device = "cuda" if torch.cuda.is_available() else "cpu"
            model.to(device)

            # 3. 加载数据集
            test_dataset = self._load_test_data(task.dataset_id, tokenizer)

            # 4. 执行推理
            predictions, true_labels = self._inference(model, test_dataset, device)

            # 5. 计算指标
            metrics = self._calculate_metrics(predictions, true_labels)

            # 6. 保存结果
            task.evaluation_status = 3  # 已完成
            task.evaluation_result = json.dumps({
                "accuracy": metrics['accuracy'],
                "precision": metrics['precision'],
                "recall": metrics['recall'],
                "f1_score": metrics['f1'],
                "confusion_matrix": metrics['confusion_matrix'].tolist()
            })
            task.overall_score = metrics['accuracy'] * 100
            self.db.commit()

            logger.info(f"Evaluation {task_id} completed: {metrics}")

        except Exception as e:
            logger.error(f"Evaluation {task_id} failed: {e}")
            task.evaluation_status = 4  # 失败
            self.db.commit()
            raise

    def _inference(self, model, dataset, device):
        """执行推理"""
        model.eval()
        predictions = []
        true_labels = []

        with torch.no_grad():
            for batch in dataset:
                inputs = {k: v.to(device) for k, v in batch.items()}
                outputs = model(**inputs)
                preds = torch.argmax(outputs.logits, dim=-1)

                predictions.extend(preds.cpu().numpy())
                true_labels.extend(batch['labels'].cpu().numpy())

        return predictions, true_labels

    def _calculate_metrics(self, predictions, true_labels):
        """计算评估指标"""
        accuracy = accuracy_score(true_labels, predictions)
        precision, recall, f1, _ = precision_recall_fscore_support(
            true_labels, predictions, average='weighted'
        )

        return {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "confusion_matrix": confusion_matrix(true_labels, predictions)
        }
```

---

## 3. 部署执行引擎升级

### 当前实现（模拟）

**文件**: `backend/app/services/deployment_service.py`

```python
def deploy_model(self, deployment_id: int, user_id: int):
    """模拟部署"""
    deployment.deploy_status = 2  # 运行中
    deployment.endpoint_url = f"/api/v1/models/{deployment.model_id}/infer"
```

### 升级为真实部署

**新建文件**: `backend/app/services/real_deployment_executor.py`

```python
"""
真实部署执行引擎 - 启动推理服务
"""
import subprocess
import requests
import time
import logging

logger = logging.getLogger(__name__)

class RealDeploymentExecutor:
    """真实部署执行器"""

    def __init__(self, db: Session):
        self.db = db
        self.active_processes = {}  # 追踪运行的进程

    async def execute_deployment(self, deployment_id: int):
        """启动真实推理服务"""
        deployment = self.db.query(ModelDeployment).filter(
            ModelDeployment.id == deployment_id
        ).first()

        deployment.deploy_status = 2  # 启动中
        self.db.commit()

        try:
            # 1. 获取模型路径
            model_path = self._get_model_path(deployment.model_id)

            # 2. 选择空闲端口
            port = self._get_available_port()

            # 3. 启动推理服务
            process = self._start_inference_server(model_path, port)

            # 4. 等待服务就绪
            self._wait_for_service_ready(port, timeout=60)

            # 5. 注册端点
            endpoint_url = f"http://localhost:{port}/predict"
            deployment.endpoint_url = endpoint_url
            deployment.deploy_status = 3  # 运行中
            deployment.port = port
            self.db.commit()

            # 6. 追踪进程
            self.active_processes[deployment_id] = process

            logger.info(f"Deployment {deployment_id} started on port {port}")

        except Exception as e:
            logger.error(f"Deployment {deployment_id} failed: {e}")
            deployment.deploy_status = 5  # 失败
            self.db.commit()
            raise

    def _start_inference_server(self, model_path: str, port: int):
        """启动推理服务进程"""
        # 使用 uvicorn 启动独立的推理服务
        cmd = [
            "python", "-m", "uvicorn",
            "inference_server:app",  # 推理服务应用
            f"--port={port}",
            "--model-path=" + model_path
        ]

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd="backend"
        )

        return process

    def _wait_for_service_ready(self, port: int, timeout: int = 60):
        """等待服务就绪"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                response = requests.get(f"http://localhost:{port}/health")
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
            process.wait(timeout=10)
            del self.active_processes[deployment_id]

        # 更新数据库状态
        deployment = self.db.query(ModelDeployment).filter(
            ModelDeployment.id == deployment_id
        ).first()
        deployment.deploy_status = 4  # 已停止
        self.db.commit()
```

**推理服务示例**: `backend/inference_server.py`

```python
"""
独立推理服务 - FastAPI
"""
from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

app = FastAPI()

# 全局模型实例
model = None
tokenizer = None

class PredictRequest(BaseModel):
    text: str
    max_length: int = 100

class PredictResponse(BaseModel):
    generated_text: str

@app.on_event("startup")
async def load_model():
    """启动时加载模型"""
    global model, tokenizer
    model_path = os.getenv("MODEL_PATH")
    model = AutoModelForCausalLM.from_pretrained(model_path)
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device)

@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "healthy"}

@app.post("/predict", response_model=PredictResponse)
async def predict(request: PredictRequest):
    """推理接口"""
    inputs = tokenizer(request.text, return_tensors="pt")
    inputs = {k: v.to(model.device) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_length=request.max_length,
            do_sample=True,
            top_p=0.95,
            top_k=50
        )

    generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return PredictResponse(generated_text=generated_text)
```

---

## 4. 资源管理升级

### GPU 资源管理

```python
"""
GPU 资源管理器
"""
import pynvml

class GPUResourceManager:
    """GPU资源管理器"""

    def __init__(self):
        pynvml.nvmlInit()
        self.num_gpus = pynvml.nvmlDeviceGetCount()

    def get_available_gpus(self):
        """获取可用GPU列表"""
        available = []
        for i in range(self.num_gpus):
            handle = pynvml.nvmlDeviceGetHandleByIndex(i)
            info = pynvml.nvmlDeviceGetMemoryInfo(handle)
            utilization = pynvml.nvmlDeviceGetUtilizationRates(handle)

            # GPU使用率 < 80% 且显存使用率 < 80% 视为可用
            if utilization.gpu < 80 and info.used / info.total < 0.8:
                available.append({
                    "id": i,
                    "name": pynvml.nvmlDeviceGetName(handle),
                    "memory_free": info.free,
                    "memory_total": info.total,
                    "utilization": utilization.gpu
                })

        return available

    def allocate_gpu(self, task_id: int):
        """为任务分配GPU"""
        available = self.get_available_gpus()
        if not available:
            raise RuntimeError("No available GPU")

        # 选择最空闲的GPU
        gpu = min(available, key=lambda x: x['utilization'])
        return gpu['id']
```

### 任务队列管理

```python
"""
任务队列管理 - Celery + Redis
"""
from celery import Celery
from celery.result import AsyncResult

celery_app = Celery(
    'medical_ai_tasks',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/1'
)

@celery_app.task
def execute_training_task(task_id: int):
    """异步执行训练任务"""
    executor = RealTrainingExecutor(db)
    return executor.execute_training(task_id)

# 提交任务
def submit_training(task_id: int):
    """提交训练任务到队列"""
    result = execute_training_task.delay(task_id)
    return result.id

# 查询状态
def get_task_status(celery_task_id: str):
    """查询任务状态"""
    result = AsyncResult(celery_task_id, app=celery_app)
    return {
        "status": result.state,
        "result": result.result
    }
```

---

## 5. 实施路线图

### 阶段1: 本地GPU训练（1-2周）

- [ ] 安装 PyTorch 和 Transformers
- [ ] 实现真实训练执行器
- [ ] 测试小规模训练任务
- [ ] 集成进度回调

**验证标准**:
- 能在本地GPU上训练小模型
- 进度实时更新到数据库
- Loss曲线正确记录

### 阶段2: 评估服务（1周）

- [ ] 实现真实评估执行器
- [ ] 支持常见评估指标
- [ ] 生成评估报告

**验证标准**:
- 能加载模型并执行推理
- 评估指标计算正确
- 结果保存到数据库

### 阶段3: 推理服务（1周）

- [ ] 实现独立推理服务
- [ ] 支持动态端口分配
- [ ] 实现服务健康检查
- [ ] 支持多模型并发部署

**验证标准**:
- 能独立启动推理服务
- 支持HTTP推理请求
- 能正常启动/停止服务

### 阶段4: 资源管理（1-2周）

- [ ] 实现GPU资源管理
- [ ] 实现任务队列（Celery）
- [ ] 实现任务调度器

**验证标准**:
- 能检测GPU使用情况
- 支持多任务排队
- 支持任务优先级

### 阶段5: 分布式扩展（可选，2-4周）

- [ ] 集成 Kubernetes
- [ ] 或使用云服务 API
- [ ] 实现分布式训练

**验证标准**:
- 能提交分布式训练任务
- 支持多节点训练
- 支持弹性扩缩容

---

## 💡 建议

### 入门路径（推荐）

1. **先在本地实现真实训练**（阶段1）
   - 硬件需求：一块RTX 3060或更好
   - 时间：1-2周
   - 价值：验证技术栈

2. **实现推理服务**（阶段3）
   - 可以独立于训练进行
   - 更容易看到效果
   - 实用价值高

3. **根据需求决定是否继续**
   - 如果只是演示：阶段1+3足够
   - 如果需要生产：继续阶段2+4

### 生产级路径

建议直接使用成熟平台：
- **Kubeflow**: 开源MLOps平台
- **AWS SageMaker**: 云端训练服务
- **Azure ML**: 微软机器学习服务
- **Google Vertex AI**: Google AI平台

你的管理平台可以作为这些平台的**上层管理系统**！

---

**最后更新**: 2026-01-04
**文档版本**: v1.0
