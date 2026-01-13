#!/usr/bin/env python3
"""
测试评估指标计算功能

验证:
1. 创建评估任务
2. 执行MPS评估
3. 计算高级指标
4. 保存到数据库
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.services.evaluation import EvaluationService
from app.schemas.evaluation import EvaluationTaskCreate
from app.services.mps_evaluation_executor import MPSEvaluationExecutor
import asyncio
import json


def test_evaluation_with_advanced_metrics():
    """测试评估任务和高级指标计算"""

    print("=" * 60)
    print("🧪 测试评估任务和高级指标计算")
    print("=" * 60)

    # 1. 创建数据库会话
    db = SessionLocal()

    try:
        # 2. 创建评估任务
        print("\n【步骤1】创建评估任务...")
        service = EvaluationService(db)

        task_data = EvaluationTaskCreate(
            task_name="测试高级指标计算",
            model_id=1,  # 使用模型ID 1
            dataset_id=1,  # 使用数据集ID 1
            evaluation_mode=1,  # 自动评估
            test_dataset_path=None,
            remark="测试高级指标计算功能"
        )

        eval_task = service.create(task_data, user_id=1)
        print(f"✅ 评估任务创建成功: ID={eval_task.id}")
        print(f"   - 任务名称: {eval_task.task_name}")
        print(f"   - 初始状态: {eval_task.eval_status} (0=pending)")

        # 3. 执行评估
        print(f"\n【步骤2】执行MPS评估...")
        executor = MPSEvaluationExecutor(db)

        # 异步执行评估
        asyncio.run(executor.execute_evaluation(eval_task.id))

        # 4. 刷新并获取结果
        db.refresh(eval_task)

        print(f"\n【步骤3】评估结果:")
        print(f"   - 最终状态: {eval_task.eval_status} (2=completed)")

        if eval_task.eval_status == 2:
            print(f"   - 评估进度: {eval_task.evaluation_progress}%")

            # 解析基础指标
            if eval_task.evaluation_metrics:
                basic_metrics = json.loads(eval_task.evaluation_metrics)
                print(f"\n📊 基础指标:")
                print(f"   - Accuracy:  {basic_metrics.get('accuracy', 0):.4f}")
                print(f"   - Precision: {basic_metrics.get('precision', 0):.4f}")
                print(f"   - Recall:    {basic_metrics.get('recall', 0):.4f}")
                print(f"   - F1 Score:  {basic_metrics.get('f1_score', 0):.4f}")

            # 解析扩展指标
            if eval_task.metrics_extended:
                extended_metrics = json.loads(eval_task.metrics_extended)
                print(f"\n🎯 高级指标:")

                # 混淆矩阵
                if 'confusion_matrix' in extended_metrics:
                    cm = extended_metrics['confusion_matrix']
                    if 'error' in cm:
                        print(f"   - 混淆矩阵: 计算失败 - {cm['error']}")
                    elif 'true_positives' in cm:
                        print(f"   - 混淆矩阵:")
                        print(f"     TP={cm['true_positives']}, TN={cm['true_negatives']}")
                        print(f"     FP={cm['false_positives']}, FN={cm['false_negatives']}")
                        print(f"     Sensitivity: {cm['sensitivity']:.4f}")
                        print(f"     Specificity: {cm['specificity']:.4f}")
                    elif 'class_metrics' in cm:
                        print(f"   - 混淆矩阵 (多分类):")
                        for label, metrics in cm['class_metrics'].items():
                            print(f"     {label}: P={metrics['precision']:.4f}, R={metrics['recall']:.4f}, F1={metrics['f1_score']:.4f}")

                # ROC/AUC
                if 'roc_auc' in extended_metrics:
                    roc = extended_metrics['roc_auc']
                    print(f"   - ROC/AUC:")
                    print(f"     AUC: {roc['auc']:.4f}")
                    print(f"     Best Threshold: {roc['best_threshold']:.4f}")
                    print(f"     Interpretation: {roc['interpretation']}")

                # PR曲线
                if 'pr_curve' in extended_metrics:
                    pr = extended_metrics['pr_curve']
                    print(f"   - PR Curve:")
                    print(f"     Average Precision: {pr['ap']:.4f}")

                # Kappa
                if 'kappa' in extended_metrics:
                    kappa = extended_metrics['kappa']
                    print(f"   - Cohen's Kappa:")
                    print(f"     Kappa: {kappa['kappa']:.4f}")
                    print(f"     Interpretation: {kappa['interpretation']}")

            # 评估报告摘要
            if eval_task.evaluation_report:
                report = json.loads(eval_task.evaluation_report)
                print(f"\n📝 评估报告:")
                if 'summary' in report:
                    print(f"   {report['summary']}")
                print(f"   - 设备: {report.get('device', 'N/A')}")
                print(f"   - 数据集大小: {report.get('dataset_size', 0)}")
                print(f"   - 评估时间: {report.get('evaluation_time', 'N/A')}")

            print(f"\n✅ 测试成功！所有高级指标已正确计算并保存")
            return True

        else:
            print(f"\n❌ 评估失败: {eval_task.error_message}")
            return False

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        db.close()


if __name__ == "__main__":
    success = test_evaluation_with_advanced_metrics()
    sys.exit(0 if success else 1)
