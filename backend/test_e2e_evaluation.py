"""
端到端评估流程测试脚本
测试评估任务的完整生命周期
"""
import sys
import time
import json
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.evaluation import EvaluationTask
from app.services.evaluation import EvaluationService
from app.services.mps_evaluation_executor import MPSEvaluationExecutor


def print_section(title: str):
    """打印测试章节"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def test_create_and_execute_evaluation():
    """测试1: 创建并执行评估任务"""
    print_section("测试1: 创建并执行评估任务")

    db = SessionLocal()
    executor = MPSEvaluationExecutor(db)

    try:
        # 1.1 创建评估任务
        print("\n📝 步骤1.1: 创建评估任务...")

        eval_service = EvaluationService(db)

        # 检查是否有可用的模型和数据集
        from app.models.model import ModelInfo
        from app.models.dataset import Dataset

        models = db.query(ModelInfo).all()
        datasets = db.query(Dataset).all()

        if not models:
            print("❌ 错误: 数据库中没有模型")
            print("   提示: 请先创建一个模型")
            return False

        if not datasets:
            print("❌ 错误: 数据库中没有数据集")
            print("   提示: 请先创建一个数据集")
            return False

        model = models[0]
        dataset = datasets[0]

        print(f"   使用模型: {model.model_name} (ID={model.id})")
        print(f"   使用数据集: {dataset.dataset_name} (ID={dataset.id})")

        # 创建评估任务
        from app.schemas.evaluation import EvaluationTaskCreate

        task_data = EvaluationTaskCreate(
            task_name=f"端到端测试评估_{int(time.time())}",
            model_id=model.id,
            dataset_id=dataset.id,
            evaluation_mode=1,  # 自动评估
            test_dataset_path=None,
            remark="自动化端到端测试"
        )

        eval_task = eval_service.create(task_data, user_id=1)

        print(f"   ✅ 评估任务创建成功")
        print(f"   任务ID: {eval_task.id}")
        print(f"   初始状态: {eval_task.eval_status} (0=pending)")

        # 1.2 启动评估执行
        print(f"\n🚀 步骤1.2: 启动评估执行...")

        # 使用asyncio运行异步方法
        import asyncio
        asyncio.run(executor.execute_evaluation(eval_task.id))

        print(f"   ✅ 评估任务已启动")

        # 1.3 监控执行进度
        print(f"\n⏳ 步骤1.3: 监控执行进度...")

        max_wait = 300  # 最多等待5分钟
        start_time = time.time()
        last_status = None

        while time.time() - start_time < max_wait:
            db.refresh(eval_task)

            if eval_task.eval_status != last_status:
                status_map = {
                    0: "待处理",
                    1: "运行中",
                    2: "已完成",
                    3: "失败",
                    4: "已取消"
                }
                print(f"   状态更新: {status_map.get(eval_task.eval_status, '未知')}")
                last_status = eval_task.eval_status

            if eval_task.eval_status == 2:  # completed
                print(f"\n   ✅ 评估完成!")
                break
            elif eval_task.eval_status == 3:  # failed
                print(f"\n   ❌ 评估失败!")
                print(f"   错误信息: {eval_task.error_message}")
                return False

            time.sleep(2)

        else:
            print(f"\n   ⏰ 超时: 评估任务未在{max_wait}秒内完成")
            return False

        # 1.4 验证评估结果
        print(f"\n📊 步骤1.4: 验证评估结果...")

        print(f"   准确率: {eval_task.accuracy:.4f}" if eval_task.accuracy else "   准确率: N/A")
        print(f"   精确率: {eval_task.precision:.4f}" if eval_task.precision else "   精确率: N/A")
        print(f"   召回率: {eval_task.recall:.4f}" if eval_task.recall else "   召回率: N/A")
        print(f"   F1分数: {eval_task.f1_score:.4f}" if eval_task.f1_score else "   F1分数: N/A")

        # 检查高级指标
        if eval_task.metrics_extended:
            print(f"\n   🎯 高级指标:")
            try:
                extended = json.loads(eval_task.metrics_extended)

                if 'confusion_matrix' in extended:
                    cm = extended['confusion_matrix']
                    if 'error' in cm:
                        print(f"      混淆矩阵: {cm['error']}")
                    elif 'true_positives' in cm:
                        print(f"      混淆矩阵: TP={cm['true_positives']}, TN={cm['true_negatives']}, FP={cm['false_positives']}, FN={cm['false_negatives']}")

                if 'roc_auc' in extended:
                    roc = extended['roc_auc']
                    print(f"      ROC/AUC: {roc.get('auc', 'N/A'):.4f}" if isinstance(roc.get('auc'), (int, float)) else f"      ROC/AUC: {roc.get('auc', 'N/A')}")

            except json.JSONDecodeError as e:
                print(f"      ⚠️  扩展指标解析失败: {e}")
        else:
            print(f"   ⚠️  未计算高级指标")

        # 验证必要字段
        if eval_task.accuracy is None:
            print(f"\n   ❌ 错误: 缺少准确率数据")
            return False

        if eval_task.eval_status != 2:
            print(f"\n   ❌ 错误: 任务状态不正确")
            return False

        print(f"\n   ✅ 测试1通过!")

        return True

    except Exception as e:
        print(f"\n   ❌ 测试1失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        db.close()


def test_evaluation_status_transitions():
    """测试2: 状态转换验证"""
    print_section("测试2: 状态转换验证")

    db = SessionLocal()

    try:
        print("\n📋 检查最近完成的评估任务状态历史...")

        eval_task = db.query(EvaluationTask).order_by(
            EvaluationTask.created_at.desc()
        ).first()

        if not eval_task:
            print("   ⚠️  没有找到评估任务")
            return False

        print(f"   任务ID: {eval_task.id}")
        print(f"   任务名称: {eval_task.task_name}")
        print(f"   当前状态: {eval_task.eval_status}")
        print(f"   创建时间: {eval_task.created_at}")
        print(f"   开始时间: {eval_task.start_time}")
        print(f"   结束时间: {eval_task.end_time}")

        # 验证状态流转
        if eval_task.eval_status == 2:  # completed
            if eval_task.start_time and eval_task.end_time:
                duration = (eval_task.end_time - eval_task.start_time).total_seconds()
                print(f"   执行时长: {duration:.2f}秒")

                if duration < 0:
                    print(f"   ❌ 错误: 时间戳异常")
                    return False
            else:
                print(f"   ⚠️  缺少时间戳")

        print(f"\n   ✅ 测试2通过!")
        return True

    except Exception as e:
        print(f"\n   ❌ 测试2失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        db.close()


def test_database_consistency():
    """测试3: 数据一致性检查"""
    print_section("测试3: 数据一致性检查")

    db = SessionLocal()

    try:
        print("\n🔍 检查数据库字段一致性...")

        # 检查字段命名
        eval_task = db.query(EvaluationTask).first()

        if not eval_task:
            print("   ⚠️  没有评估任务数据")
            return True  # 不是错误，只是没有数据

        # 检查新字段
        if hasattr(eval_task, 'eval_status'):
            print(f"   ✅ eval_status 字段存在: {eval_task.eval_status}")
        else:
            print(f"   ❌ eval_status 字段缺失")
            return False

        if hasattr(eval_task, 'metrics_extended'):
            print(f"   ✅ metrics_extended 字段存在")
            if eval_task.metrics_extended:
                print(f"      内容长度: {len(eval_task.metrics_extended)} 字符")
        else:
            print(f"   ❌ metrics_extended 字段缺失")
            return False

        # 检查旧字段是否已删除（或至少不再使用）
        if hasattr(eval_task, 'evaluation_status'):
            print(f"   ⚠️  旧字段 evaluation_status 仍然存在（应已删除）")

        print(f"\n   ✅ 测试3通过!")
        return True

    except Exception as e:
        print(f"\n   ❌ 测试3失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        db.close()


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("  医保AI平台 - 评估任务端到端测试")
    print("="*60)

    results = {}

    # 运行测试
    results['测试1: 创建并执行评估'] = test_create_and_execute_evaluation()
    results['测试2: 状态转换验证'] = test_evaluation_status_transitions()
    results['测试3: 数据一致性检查'] = test_database_consistency()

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
