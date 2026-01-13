"""
准备真实训练所需的模型和数据集
"""
import os
import json
import pandas as pd
from pathlib import Path

# 项目路径
PROJECT_ROOT = Path("/Users/raochiyue/Documents/codes/internship/医保平台/backend")
UPLOADS_DIR = PROJECT_ROOT / "uploads"
MODELS_DIR = UPLOADS_DIR / "models"
DATASETS_DIR = UPLOADS_DIR / "datasets"

def convert_parquet_to_jsonl(parquet_path: str, jsonl_path: str, text_column: str = "text"):
    """
    将Parquet文件转换为JSONL格式

    Args:
        parquet_path: Parquet文件路径
        jsonl_path: 输出的JSONL文件路径
        text_column: 文本列名
    """
    print(f"📖 读取Parquet文件: {parquet_path}")
    df = pd.read_parquet(parquet_path)

    print(f"✓ 数据行数: {len(df)}")
    print(f"✓ 列名: {list(df.columns)}")

    # 如果指定的列不存在，使用第一列
    if text_column not in df.columns:
        text_column = df.columns[0]
        print(f"⚠️ 未找到'{text_column}'列，使用第一列: {text_column}")

    # 转换为JSONL
    print(f"📝 转换为JSONL格式: {jsonl_path}")
    with open(jsonl_path, 'w', encoding='utf-8') as f:
        for idx, row in df.iterrows():
            # 提取文本内容
            text = row[text_column]
            if pd.isna(text):
                continue

            # 如果是字典类型，尝试拼接所有字段
            if isinstance(text, dict):
                text = ' '.join([str(v) for v in text.values() if pd.notna(v)])

            # 写入JSONL
            json.dump({"text": str(text)}, f, ensure_ascii=False)
            f.write('\n')

            if (idx + 1) % 1000 == 0:
                print(f"  已处理 {idx + 1} 行...")

    file_size = os.path.getsize(jsonl_path) / (1024 * 1024)
    print(f"✅ JSONL文件已生成: {jsonl_path}")
    print(f"   文件大小: {file_size:.2f} MB")


def prepare_model_info():
    """
    创建模型信息文档
    """
    info = {
        "说明": "真实训练需要HuggingFace格式的预训练模型",
        "推荐模型": [
            {
                "名称": "distilbert-base-multilingual-cased",
                "大小": "~268MB",
                "说明": "多语言DistilBERT，支持中文，适合轻量级训练",
                "下载命令": "from transformers import AutoModel; AutoModel.from_pretrained('distilbert-base-multilingual-cased')"
            },
            {
                "名称": "bert-base-chinese",
                "大小": "~400MB",
                "说明": "中文BERT base模型，适合中文文本训练",
                "下载命令": "from transformers import AutoModel; AutoModel.from_pretrained('bert-base-chinese')"
            },
            {
                "名称": "hfl/chinese-bert-wwm-ext",
                "大小": "~400MB",
                "说明": "哈工大讯飞联合实验室中文BERT，全词预训练",
                "下载命令": "from transformers import AutoModel; AutoModel.from_pretrained('hfl/chinese-bert-wwm-ext')"
            }
        ],
        "下载方法": [
            "方法1: Python脚本自动下载",
            "```python",
            "from transformers import AutoModel, AutoTokenizer",
            "model = AutoModel.from_pretrained('distilbert-base-multilingual-cased')",
            "tokenizer = AutoTokenizer.from_pretrained('distilbert-base-multilingual-cased')",
            "model.save_pretrained('uploads/models/distilbert-base-chinese')",
            "tokenizer.save_pretrained('uploads/models/distilbert-base-chinese')",
            "```",
            "",
            "方法2: 使用huggingface-cli",
            "$ pip install huggingface_hub",
            "$ huggingface-cli download distilbert-base-multilingual-cased --local-dir uploads/models/distilbert-base-chinese"
        ]
    }

    info_path = MODELS_DIR / "模型下载说明.json"
    with open(info_path, 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=2)

    print(f"✅ 模型信息已保存: {info_path}")
    print(json.dumps(info, ensure_ascii=False, indent=2))


def main():
    """主函数"""
    print("=" * 60)
    print("准备真实训练数据")
    print("=" * 60)
    print()

    # 1. 转换数据集
    parquet_file = DATASETS_DIR / "22_v2.parquet"
    jsonl_file = DATASETS_DIR / "22_v2.jsonl"

    if parquet_file.exists():
        convert_parquet_to_jsonl(str(parquet_file), str(jsonl_file))
    else:
        print(f"❌ Parquet文件不存在: {parquet_file}")

    print()
    print("=" * 60)
    print("模型准备说明")
    print("=" * 60)
    print()

    # 2. 显示模型信息
    prepare_model_info()

    print()
    print("=" * 60)
    print("下一步操作")
    print("=" * 60)
    print()
    print("1. 数据集已转换为JSONL格式，可以用于训练")
    print("2. 需要下载HuggingFace格式的预训练模型")
    print("3. 推荐使用 'distilbert-base-multilingual-cased' (轻量级，支持中文)")
    print()
    print("下载模型命令:")
    print("```bash")
    print("cd backend")
    print("source venv/bin/activate")
    print("python -c '")
    print("from transformers import AutoModel, AutoTokenizer")
    print("model = AutoModel.from_pretrained(\"distilbert-base-multilingual-cased\")")
    print("tokenizer = AutoTokenizer.from_pretrained(\"distilbert-base-multilingual-cased\")")
    print("model.save_pretrained(\"uploads/models/distilbert-base-chinese\")")
    print("tokenizer.save_pretrained(\"uploads/models/distilbert-base-chinese\")")
    print("'")
    print("```")
    print()


if __name__ == "__main__":
    main()
