"""
快速验证测试 - 验证评估系统核心功能
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.evaluation import EvaluationTask
from app.services.evaluation import EvaluationService
from app.schemas.evaluation import EvaluationTaskCreate


def print_section(title: str):
    """打印测试章节"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def test_create_evaluation_task():
    """测试1: 创建评估任务"""
    print_section("测试1: 创建评估任务")

    db = SessionLocal()

    try:
        eval_service = EvaluationService(db)

        # 检查模型和数据集
        from app.models.model import ModelInfo
        from app.models.dataset import Dataset

        models = db.query(ModelInfo).all()
        datasets = db.query(Dataset).all()

        if not models:
            print("❌ 数据库中没有模型")
            return False

        if not datasets:
            print("❌ 数据库中没有数据集")
            return False

        model = models[0]
        dataset = datasets[0]

        print(f"\n使用模型: {model.model_name} (ID={model.id})")
        print(f"使用数据集: {dataset.dataset_name} (ID={dataset.id})")

        # 创建评估任务
        import time
        task_data = EvaluationTaskCreate(
            task_name=f"快速验证测试_{int(time.time())}",
            model_id=model.id,
            dataset_id=dataset.id,
            evaluation_mode=1,
            test_dataset_path=None,
            remark="快速验证测试"
        )

        eval_task = eval_service.create(task_data, user_id=1)

        print(f"\n✅ 评估任务创建成功!")
        print(f"   任务ID: {eval_task.id}")
        print(f"   任务名称: {eval_task.task_name}")
        print(f"   初始状态: {eval_task.eval_status} (0=pending)")
        print(f"   模型ID: {eval_task.model_id}")
        print(f"   数据集ID: {eval_task.dataset_id}")

        # 验证字段
        if eval_task.eval_status != 0:
            print(f"\n❌ 初始状态错误: 预期0，实际{eval_task.eval_status}")
            return False

        print(f"\n✅ 测试1通过!")
        return True

    except Exception as e:
        print(f"\n❌ 测试1失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        db.close()


def test_existing_task_metrics():
    """测试2: 验证现有任务的高级指标"""
    print_section("测试2: 验证现有任务的高级指标")

    db = SessionLocal()

    try:
        import json

        # 获取最新完成的任务
        eval_task = db.query(EvaluationTask).filter(
            EvaluationTask.eval_status == 2
        ).order_by(EvaluationTask.created_at.desc()).first()

        if not eval_task:
            print("⚠️  没有找到已完成的评估任务")
            return True  # 不是错误

        print(f"\n任务ID: {eval_task.id}")
        print(f"任务名称: {eval_task.task_name}")
        print(f"状态: {eval_task.eval_status} (2=completed)")

        # 基础指标
        print(f"\n📊 基础指标:")
        if eval_task.accuracy:
            print(f"   准确率: {eval_task.accuracy:.4f}")
        if eval_task.precision:
            print(f"   精确率: {eval_task.precision:.4f}")
        if eval_task.recall:
            print(f"   召回率: {eval_task.recall:.4f}")
        if eval_task.f1_score:
            print(f"   F1分数: {eval_task.f1_score:.4f}")

        # 高级指标
        if eval_task.metrics_extended:
            print(f"\n🎯 高级指标:")
            try:
                extended = json.loads(eval_task.metrics_extended)

                # 混淆矩阵
                if 'confusion_matrix' in extended:
                    cm = extended['confusion_matrix']
                    if 'error' in cm:
                        print(f"   混淆矩阵: {cm['error']}")
                    elif 'true_positives' in cm:
                        print(f"   混淆矩阵:")
                        print(f"     TP={cm['true_positives']}, TN={cm['true_negatives']}")
                        print(f"     FP={cm['false_positives']}, FN={cm['false_negatives']}")

                # ROC/AUC
                if 'roc_auc' in extended:
                    roc = extended['roc_auc']
                    auc_val = roc.get('auc', 'N/A')
                    if isinstance(auc_val, (int, float)):
                        print(f"   ROC/AUC: {auc_val:.4f}")
                    else:
                        print(f"   ROC/AUC: {auc_val}")

            except json.JSONDecodeError as e:
                print(f"   ⚠️  扩展指标解析失败: {e}")
        else:
            print(f"   ⚠️  未计算高级指标")

        print(f"\n✅ 测试2通过!")
        return True

    except Exception as e:
        print(f"\n❌ 测试2失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        db.close()


def test_database_schema():
    """测试3: 数据库Schema验证"""
    print_section("测试3: 数据库Schema验证")

    db = SessionLocal()

    try:
        # 检查字段
        eval_task = db.query(EvaluationTask).first()

        if not eval_task:
            print("⚠️  数据库中没有评估任务")
            return True

        print(f"\n检查字段存在性:")

        # 必需字段
        required_fields = ['id', 'task_name', 'model_id', 'dataset_id', 'eval_status']
        optional_fields = ['metrics_extended', 'accuracy', 'precision', 'recall', 'f1_score']

        for field in required_fields:
            if hasattr(eval_task, field):
                print(f"   ✅ {field}")
            else:
                print(f"   ❌ {field} 缺失")
                return False

        for field in optional_fields:
            if hasattr(eval_task, field):
                value = getattr(eval_task, field)
                if value is not None:
                    print(f"   ✅ {field} = {value}")
                else:
                    print(f"   ⚠️  {field} = None")
            else:
                print(f"   ⚠️  {field} 不存在")

        # 检查旧字段是否已删除
        if hasattr(eval_task, 'evaluation_status'):
            print(f"\n   ⚠️  旧字段 'evaluation_status' 仍然存在（应已删除）")

        print(f"\n✅ 测试3通过!")
        return True

    except Exception as e:
        print(f"\n❌ 测试3失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        db.close()


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("  医保AI平台 - 评估系统快速验证")
    print("="*60)

    results = {}

    # 运行测试
    results['测试1: 创建评估任务'] = test_create_evaluation_task()
    results['测试2: 验证高级指标'] = test_existing_task_metrics()
    results['测试3: 数据库Schema'] = test_database_schema()

    # 汇总结果
    print_section("测试结果汇总")

    for test_name, passed in results.items():
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{test_name}: {status}")

    total = len(results)
    passed = sum(results.values())

    print(f"\n总计: {passed}/{total} 测试通过")

    if passed == total:
        print("\n🎉 所有测试通过!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} 个测试失败")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
