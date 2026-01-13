"""
注册HuggingFace格式模型到数据库
"""
import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.model import ModelInfo
from datetime import datetime

def register_huggingface_model():
    """注册HuggingFace格式模型"""
    db = SessionLocal()

    try:
        # 检查模型是否已存在
        existing = db.query(ModelInfo).filter(ModelInfo.model_name == 'distilbert-base-chinese').first()
        if existing:
            print(f"⚠️ 模型已存在: {existing.model_name} (ID: {existing.id})")
            return existing.id

        # 创建新模型记录
        model = ModelInfo(
            model_name='distilbert-base-chinese',
            model_type=1,  # 预训练模型
            model_version='1.0',
            file_path='uploads/models/distilbert-base-chinese',
            framework='transformers',
            description='DistilBERT多语言模型（支持中文），用于真实训练',
            parameters={
                'architecture': 'DistilBERT',
                'vocab_size': 119547,
                'max_position_embeddings': 512,
                'hidden_size': 768,
                'num_attention_heads': 12,
                'num_hidden_layers': 6
            },
            is_deleted=0,
            created_by=1,
            updated_by=1,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )

        db.add(model)
        db.commit()
        db.refresh(model)

        print(f"✅ 模型已注册到数据库")
        print(f"   ID: {model.id}")
        print(f"   名称: {model.model_name}")
        print(f"   路径: {model.file_path}")
        print(f"   说明: {model.description}")

        return model.id

    except Exception as e:
        print(f"❌ 注册模型失败: {e}")
        db.rollback()
        return None
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("注册 HuggingFace 模型到数据库")
    print("=" * 60)
    print()

    model_id = register_huggingface_model()

    if model_id:
        print()
        print("=" * 60)
        print("下一步操作")
        print("=" * 60)
        print()
        print("1. 在前端创建新的训练任务，选择此模型（ID: {model_id}）")
        print("2. 数据集选择: amazon_temp (ID: 23, 使用JSONL格式)")
        print("3. 算法选择: LoRA 或其他PEFT方法")
        print("4. 开始训练")
        print()
