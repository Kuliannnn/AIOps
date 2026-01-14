#!/usr/bin/env python3
"""
模型下载脚本
用于从 HuggingFace 自动下载预训练模型
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def download_model(model_name: str, save_path: str = None):
    """
    下载 HuggingFace 模型

    Args:
        model_name: HuggingFace 模型名称
        save_path: 保存路径，默认为 uploads/models/{model_name}
    """
    try:
        from transformers import AutoModel, AutoTokenizer

        if save_path is None:
            save_path = project_root / "uploads" / "models" / model_name

        save_path = Path(save_path)
        save_path.mkdir(parents=True, exist_ok=True)

        print(f"📥 正在下载模型: {model_name}")
        print(f"📂 保存路径: {save_path}")

        # 下载模型和分词器
        print("⏳ 下载模型权重...")
        model = AutoModel.from_pretrained(model_name)
        print("⏳ 下载分词器...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)

        # 保存到本地
        print(f"💾 保存模型到 {save_path}")
        model.save_pretrained(save_path)
        tokenizer.save_pretrained(save_path)

        print(f"✅ 模型下载完成！")

        # 显示文件大小
        total_size = sum(f.stat().st_size for f in save_path.rglob('*') if f.is_file())
        print(f"📊 总大小: {total_size / (1024**2):.2f} MB")

        return True

    except ImportError:
        print("❌ 错误: 未安装 transformers 库")
        print("请运行: pip install transformers")
        return False
    except Exception as e:
        print(f"❌ 下载失败: {e}")
        return False


def check_model_exists(model_path: Path) -> bool:
    """检查模型是否已存在"""
    required_files = ['config.json', 'pytorch_model.bin', 'tokenizer.json']
    # 或者是 safetensors 格式
    alternative_files = ['config.json', 'model.safetensors', 'tokenizer.json']

    has_required = all((model_path / f).exists() for f in required_files)
    has_alternative = all((model_path / f).exists() for f in alternative_files)

    return has_required or has_alternative


def main():
    """主函数"""
    print("=" * 60)
    print("🤖 医保平台 - 模型下载工具")
    print("=" * 60)

    # 推荐的模型列表
    models = {
        "1": {
            "name": "distilbert-base-chinese",
            "description": "中文 DistilBERT 模型 (~268MB)",
            "size": "~268MB",
        },
        "2": {
            "name": "bert-base-chinese",
            "description": "中文 BERT base 模型 (~400MB)",
            "size": "~400MB",
        },
        "3": {
            "name": "hfl/chinese-bert-wwm-ext",
            "description": "哈工大讯飞中文 BERT (~400MB)",
            "size": "~400MB",
        },
        "4": {
            "name": "distilbert-base-multilingual-cased",
            "description": "多语言 DistilBERT (~268MB)",
            "size": "~268MB",
        },
    }

    print("\n📋 可用的预训练模型:")
    for key, model in models.items():
        print(f"  {key}. {model['name']}")
        print(f"     {model['description']}")

    print("\n" + "=" * 60)

    # 交互式选择
    choice = input("\n请选择要下载的模型 (1-4), 或输入模型名称: ").strip()

    if choice in models:
        model_info = models[choice]
        model_name = model_info['name']
    else:
        model_name = choice
        if not model_name:
            print("❌ 未选择模型，退出")
            return

    # 检查保存路径
    save_path = project_root / "uploads" / "models" / model_name.split('/')[-1]

    # 检查是否已存在
    if check_model_exists(save_path):
        print(f"\n⚠️  模型已存在: {save_path}")
        overwrite = input("是否重新下载? (y/N): ").strip().lower()
        if overwrite != 'y':
            print("取消下载")
            return

    # 下载模型
    success = download_model(model_name, save_path)

    if success:
        print("\n" + "=" * 60)
        print("✅ 下载完成！你现在可以:")
        print(f"   1. 在模型管理页面查看模型: {save_path}")
        print("   2. 创建训练任务")
        print("   3. 进行模型评估")
        print("=" * 60)
    else:
        print("\n❌ 下载失败，请检查网络连接或模型名称")
        sys.exit(1)


if __name__ == "__main__":
    main()
