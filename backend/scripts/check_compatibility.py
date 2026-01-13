#!/usr/bin/env python3
"""
模型和数据集兼容性检查工具
使用方法: python scripts/check_compatibility.py --model <model_path> --dataset <dataset_path>
"""

import argparse
import json
import os
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, '.')

def check_model(model_path):
    """检查模型文件完整性"""
    print("\n" + "="*60)
    print("🔍 检查模型文件")
    print("="*60)
    
    model_path = Path(model_path)
    required_files = {
        'config.json': '模型配置文件',
        'tokenizer_config.json': 'Tokenizer配置',
    }
    
    optional_weight_files = [
        'pytorch_model.bin',
        'model.safetensors',
    ]
    
    optional_tokenizer_files = [
        'tokenizer.json',
        'vocab.txt',
        'merges.txt',
        'special_tokens_map.json',
    ]
    
    issues = []
    score = 0
    
    # 检查必需文件
    for file, desc in required_files.items():
        file_path = model_path / file
        if file_path.exists():
            print(f"✅ {desc}: {file}")
            score += 20
        else:
            print(f"❌ 缺少{desc}: {file}")
            issues.append(f"缺少{desc}")
    
    # 检查权重文件 (至少一个)
    weight_found = False
    for file in optional_weight_files:
        file_path = model_path / file
        if file_path.exists():
            print(f"✅ 模型权重: {file}")
            score += 30
            weight_found = True
            break
    
    if not weight_found:
        print(f"❌ 缺少模型权重文件 (需要: {', '.join(optional_weight_files)})")
        issues.append("缺少模型权重文件")
    
    # 检查tokenizer文件
    tokenizer_count = 0
    for file in optional_tokenizer_files:
        file_path = model_path / file
        if file_path.exists():
            print(f"✅ Tokenizer文件: {file}")
            tokenizer_count += 1
    
    if tokenizer_count >= 2:
        score += 20
    elif tokenizer_count == 0:
        print(f"⚠️  缺少Tokenizer文件 (推荐: tokenizer.json 和 vocab.txt)")
        issues.append("缺少Tokenizer文件")
    else:
        score += 10
        print(f"⚠️  Tokenizer文件不完整 (建议补充)")
    
    # 尝试加载配置
    try:
        with open(model_path / 'config.json', 'r') as f:
            config = json.load(f)
        
        print(f"\n📊 模型信息:")
        print(f"   架构: {config.get('architectures', ['Unknown'])[0]}")
        print(f"   模型类型: {config.get('model_type', 'Unknown')}")
        print(f"   词汇表大小: {config.get('vocab_size', 'Unknown')}")
        print(f"   最大序列长度: {config.get('max_position_embeddings', 'Unknown')}")
        
        # 推断任务类型
        architecture = config.get('architectures', [''])[0]
        if 'Classification' in architecture:
            task_type = '分类任务'
        elif 'CausalLM' in architecture or 'ForCausalLM' in architecture:
            task_type = '生成任务'
        elif 'Seq2Seq' in architecture:
            task_type = '序列到序列任务'
        else:
            task_type = '通用任务'
        
        print(f"   推荐任务: {task_type}")
        score += 10
        
    except Exception as e:
        print(f"❌ 无法读取配置文件: {e}")
        issues.append("配置文件格式错误")
    
    return score, issues

def check_dataset(dataset_path):
    """检查数据集文件"""
    print("\n" + "="*60)
    print("🔍 检查数据集文件")
    print("="*60)
    
    dataset_path = Path(dataset_path)
    file_ext = dataset_path.suffix.lower()
    
    issues = []
    score = 0
    
    print(f"文件类型: {file_ext}")
    
    if file_ext == '.jsonl':
        try:
            line_count = 0
            sample_data = []
            fields = set()
            
            with open(dataset_path, 'r', encoding='utf-8') as f:
                for i, line in enumerate(f):
                    try:
                        data = json.loads(line)
                        line_count += 1
                        fields.update(data.keys())
                        
                        if i < 3:
                            sample_data.append(data)
                        
                        if i >= 100:  # 只检查前100行
                            break
                    except json.JSONDecodeError as e:
                        print(f"❌ 第{i+1}行JSON格式错误: {e}")
                        issues.append(f"第{i+1}行格式错误")
                        return score, issues
            
            print(f"✅ JSONL格式正确")
            print(f"   数据行数: {line_count}+")
            print(f"   发现字段: {', '.join(sorted(fields))}")
            print(f"\n示例数据:")
            for i, sample in enumerate(sample_data[:2], 1):
                print(f"   [{i}] {sample}")
            
            # 检查必需字段
            if 'text' in fields or 'content' in fields:
                score += 40
                print(f"✅ 包含文本字段 (text/content)")
            else:
                print(f"⚠️  缺少文本字段 (推荐: text 或 content)")
                issues.append("缺少文本字段")
            
            if 'label' in fields:
                score += 20
                print(f"✅ 包含标签字段 (label) - 适合监督学习")
            else:
                score += 10
                print(f"ℹ️  无标签字段 - 适合无监督学习")
            
            if line_count >= 100:
                score += 20
            elif line_count >= 10:
                score += 10
                print(f"⚠️  数据量较少 (建议至少100条)")
            else:
                print(f"❌ 数据量过少 (至少需要10条)")
                issues.append("数据量过少")
            
        except Exception as e:
            print(f"❌ 读取JSONL文件失败: {e}")
            issues.append("文件读取失败")
    
    elif file_ext == '.csv':
        print(f"✅ CSV格式")
        print(f"⚠️  请确保文件使用UTF-8编码")
        score += 50
        # TODO: 添加CSV检查逻辑
    
    elif file_ext == '.parquet':
        print(f"✅ Parquet格式")
        score += 50
        # TODO: 添加Parquet检查逻辑
    
    else:
        print(f"❌ 不支持的文件格式: {file_ext}")
        print(f"   支持的格式: .jsonl, .csv, .parquet")
        issues.append("不支持的文件格式")
    
    return score, issues

def check_compatibility(model_path, dataset_path):
    """检查模型和数据集的兼容性"""
    print("\n" + "="*60)
    print("🔗 兼容性分析")
    print("="*60)
    
    # 读取模型配置
    try:
        with open(Path(model_path) / 'config.json', 'r') as f:
            model_config = json.load(f)
        architecture = model_config.get('architectures', [''])[0]
    except:
        architecture = ''
    
    # 分析数据集字段
    dataset_path = Path(dataset_path)
    file_ext = dataset_path.suffix.lower()
    
    has_label = False
    if file_ext == '.jsonl':
        with open(dataset_path, 'r') as f:
            first_line = f.readline()
            if first_line:
                data = json.loads(first_line)
                has_label = 'label' in data
    
    # 给出建议
    recommendations = []
    
    if 'Classification' in architecture:
        if has_label:
            print("✅ 模型与数据集匹配")
            print("   推荐任务: 文本分类")
            recommendations.append("可以使用AutoModelForSequenceClassification")
        else:
            print("⚠️  模型为分类模型，但数据集无标签")
            print("   建议:")
            print("   1. 添加标签字段进行监督学习")
            print("   2. 或使用MLM (Masked Language Modeling) 进行预训练")
            recommendations.append("考虑添加标签或使用MLM预训练")
    
    elif 'CausalLM' in architecture or 'ForCausalLM' in architecture:
        print("✅ 模型为生成式模型")
        print("   推荐任务: 文本生成")
        if has_label:
            print("   注意: 生成任务通常不需要label字段")
        recommendations.append("适合使用AutoModelForCausalLM")
    
    else:
        print("ℹ️  通用模型，可用于多种任务")
        recommendations.append("根据具体任务选择合适的模型类")
    
    return recommendations

def main():
    parser = argparse.ArgumentParser(description='检查模型和数据集兼容性')
    parser.add_argument('--model', type=str, help='模型路径')
    parser.add_argument('--dataset', type=str, help='数据集路径')
    
    args = parser.parse_args()
    
    if not args.model or not args.dataset:
        print("使用方法: python check_compatibility.py --model <model_path> --dataset <dataset_path>")
        print("\n示例:")
        print("  python check_compatibility.py --model uploads/models/distilbert-base-chinese --dataset uploads/datasets/22_v2.jsonl")
        return
    
    if not os.path.exists(args.model):
        print(f"❌ 模型路径不存在: {args.model}")
        return
    
    if not os.path.exists(args.dataset):
        print(f"❌ 数据集路径不存在: {args.dataset}")
        return
    
    # 检查模型
    model_score, model_issues = check_model(args.model)
    
    # 检查数据集
    dataset_score, dataset_issues = check_dataset(args.dataset)
    
    # 兼容性检查
    recommendations = check_compatibility(args.model, args.dataset)
    
    # 总分和建议
    total_score = model_score + dataset_score
    
    print("\n" + "="*60)
    print("📋 检查结果")
    print("="*60)
    print(f"\n模型得分: {model_score}/100")
    print(f"数据集得分: {dataset_score}/100")
    print(f"总分: {total_score}/200")
    
    if model_issues or dataset_issues:
        print(f"\n⚠️  发现的问题:")
        for issue in model_issues + dataset_issues:
            print(f"   - {issue}")
    
    if recommendations:
        print(f"\n💡 建议:")
        for rec in recommendations:
            print(f"   - {rec}")
    
    # 最终评估
    print("\n" + "="*60)
    if total_score >= 150:
        print("✅ 兼容性良好，可以开始训练!")
    elif total_score >= 100:
        print("⚠️  基本兼容，建议修复上述问题后开始训练")
    else:
        print("❌ 兼容性较差，请先解决上述问题")
    print("="*60)

if __name__ == "__main__":
    main()
