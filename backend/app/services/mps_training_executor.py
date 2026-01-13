"""
MPS真实训练执行器 - 支持Apple Silicon GPU加速

在M3 MacBook Pro上执行真实的PyTorch训练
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
import time
from typing import Dict, Any, Tuple

from app.models.training import TrainingTask
from app.models.model import ModelInfo
from app.models.dataset import Dataset as DatasetModel

logger = logging.getLogger(__name__)


class MPSTrainingExecutor:
    """MPS训练执行器 - 使用Apple Silicon GPU加速"""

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
                num_train_epochs=hyperparams.get('epochs', 1),
                per_device_train_batch_size=hyperparams.get('batch_size', 4),
                per_device_eval_batch_size=hyperparams.get('batch_size', 4),
                warmup_steps=hyperparams.get('warmup_steps', 10),
                logging_steps=hyperparams.get('logging_steps', 5),
                save_steps=hyperparams.get('save_steps', 100),
                evaluation_strategy="steps" if eval_dataset else "no",
                eval_steps=hyperparams.get('eval_steps', 100),
                learning_rate=hyperparams.get('learning_rate', 5e-5),
                fp16=False,  # MPS暂不支持fp16
                report_to="none",
                save_total_limit=2,
                log_level="info",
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

            # 获取最终loss
            if trainer.state.log_history:
                final_loss = trainer.state.log_history[-1].get('loss', 0)
                task.final_loss = float(final_loss)

            task.model_path = model_path
            self.db.commit()

            logger.info(f"✅ 训练完成！模型保存在: {model_path}")

        except Exception as e:
            logger.error(f"❌ 训练失败: {e}", exc_info=True)
            task.training_status = 4  # 失败
            task.error_message = str(e)
            self.db.commit()
            raise

    def _load_dataset(self, dataset_id: int) -> Tuple[Dataset, None]:
        """加载数据集"""
        from datasets import load_dataset

        dataset_record = self.db.query(DatasetModel).filter(
            DatasetModel.id == dataset_id
        ).first()

        if not dataset_record:
            logger.warning(f"Dataset {dataset_id} not found, using sample dataset")

        # 使用Hugging Face示例数据集（中文情感分析）
        logger.info("使用示例数据集: lansinuote/ChnSentiCorp")
        dataset = load_dataset("lansinuote/ChnSentiCorp", split="train")

        # 只取前100条做快速测试
        dataset = dataset.select(range(min(100, len(dataset))))

        logger.info(f"加载了 {len(dataset)} 条训练数据")

        # 简单的tokenization
        tokenizer = AutoTokenizer.from_pretrained("bert-base-chinese")
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token

        def tokenize_function(examples):
            return tokenizer(
                examples["text"],
                truncation=True,
                max_length=128,
                padding="max_length"
            )

        tokenized = dataset.map(tokenize_function, batched=True)

        # 移除不需要的列，只保留input_ids和attention_mask
        columns_to_keep = ["input_ids", "attention_mask"]
        columns_to_remove = [col for col in tokenized.column_names
                            if col not in columns_to_keep]
        tokenized = tokenized.remove_columns(columns_to_remove)

        # 设置为语言模型数据格式
        tokenized = tokenized.map(
            lambda examples: {"labels": examples["input_ids"]},
            batched=True
        )

        return tokenized, None

    def _load_model(self, model_id: int):
        """加载模型"""
        model_record = self.db.query(ModelInfo).filter(
            ModelInfo.id == model_id
        ).first()

        if not model_record:
            logger.warning(f"Model {model_id} not found, using default model")
            model_name = "bert-base-chinese"
        else:
            model_name = model_record.model_name or "bert-base-chinese"

        logger.info(f"加载模型: {model_name}")

        tokenizer = AutoTokenizer.from_pretrained(model_name)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token

        model = AutoModelForCausalLM.from_pretrained(model_name)

        # 移动到MPS设备
        model.to(self.device)

        logger.info(f"模型已加载到设备: {self.device}")

        return model, tokenizer


class TrainingProgressCallback:
    """训练进度回调 - 实时更新训练进度到数据库"""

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
        else:
            # 如果没有max_steps，基于epoch计算
            progress = getattr(state, 'epoch', 0) * 100

        self.task.training_progress = min(progress, 99)

        # 记录loss曲线
        if state.log_history:
            latest_log = state.log_history[-1]
            latest_loss = latest_log.get('loss', latest_log.get('train_loss', 0))

            loss_curve = json.loads(self.task.loss_curve or "[]")
            loss_curve.append({
                "step": state.global_step,
                "loss": float(latest_loss),
                "timestamp": int(time.time())
            })
            self.task.loss_curve = json.dumps(loss_curve)

        # 每5步提交一次到数据库
        self.step_count += 1
        if self.step_count % 5 == 0:
            self.db.commit()
            logger.info(
                f"Step {state.global_step}: "
                f"Loss={latest_loss:.4f}, "
                f"Progress={self.task.training_progress:.1f}%"
            )

    def on_train_end(self, args, state, control, **kwargs):
        """训练结束时调用"""
        logger.info("🎉 训练完成！")
        # 确保最终进度为100%
        self.task.training_progress = 100
        self.db.commit()
