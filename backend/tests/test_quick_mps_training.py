"""
快速测试MPS训练功能

在M3上运行一次简单的真实训练来验证功能
"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import torch
import torch.nn as nn
from transformers import AutoTokenizer, AutoModelForCausalLM, TrainingArguments, Trainer
from datasets import load_dataset
from transformers import DataCollatorForLanguageModeling
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def quick_test_training():
    """快速测试训练功能"""

    print("\n" + "="*60)
    print("🚀 M3 MPS 快速训练测试")
    print("="*60 + "\n")

    # 1. 检查设备
    if torch.backends.mps.is_available():
        device = torch.device("mps")
        print(f"✅ 使用设备: {device} (Apple Silicon GPU)")
    else:
        device = torch.device("cpu")
        print(f"⚠️ 使用设备: {device} (CPU)")

    # 2. 加载小模型和数据集
    print("\n📦 加载模型和数据集...")
    tokenizer = AutoTokenizer.from_pretrained("bert-base-chinese")
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained("bert-base-chinese")
    model.to(device)

    # 加载小数据集
    print("📊 加载数据集...")
    dataset = load_dataset("lansinuote/ChnSentiCorp", split="train")
    dataset = dataset.select(range(min(20, len(dataset))))  # 只取20条

    def tokenize_function(examples):
        return tokenizer(
            examples["text"],
            truncation=True,
            max_length=64,
            padding="max_length"
        )

    tokenized = dataset.map(tokenize_function, batched=True)

    # 只保留需要的列
    tokenized = tokenized.remove_columns(
        [col for col in tokenized.column_names
         if col not in ["input_ids", "attention_mask"]]
    )

    # 添加labels
    tokenized = tokenized.map(
        lambda examples: {"labels": examples["input_ids"]},
        batched=True
    )

    print(f"✅ 加载了 {len(tokenized)} 条数据")

    # 3. 配置训练
    training_args = TrainingArguments(
        output_dir="./test_checkpoints",
        num_train_epochs=1,
        per_device_train_batch_size=4,
        logging_steps=5,
        save_steps=100,
        max_steps=10,  # 只训练10步
        fp16=False,
        report_to="none",
        log_level="info",
    )

    data_collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer,
        mlm=False,
    )

    # 4. 创建训练器
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized,
        data_collator=data_collator,
    )

    # 5. 开始训练
    print("\n🏋️ 开始训练（10步）...")
    print("-" * 60)

    result = trainer.train()

    print("-" * 60)
    print("\n✅ 训练完成！")

    # 6. 显示结果
    if trainer.state.log_history:
        final_loss = trainer.state.log_history[-1].get('loss', 0)
        print(f"📉 最终Loss: {final_loss:.4f}")

    # 7. 保存模型
    model_path = "./test_model"
    trainer.save_model(model_path)
    tokenizer.save_pretrained(model_path)
    print(f"💾 模型已保存到: {model_path}")

    print("\n" + "="*60)
    print("🎉 测试成功！MPS训练功能正常！")
    print("="*60 + "\n")

    return True


if __name__ == "__main__":
    try:
        quick_test_training()
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
