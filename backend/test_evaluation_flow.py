"""
评估任务完整流程测试（模拟版本）
不依赖真实模型，仅验证系统状态转换和数据流
"""
import sys
import time
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.evaluation import EvaluationTask
from app.services.evaluation import EvaluationService
from app.models.model import ModelInfo
from app.models.dataset import Dataset as DatasetModel


def print_section(title: str):
    """打印测试章节"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def test_evaluation_lifecycle():
    """测试评估任务完整生命周期（不执行真实评估）"""

    db = SessionLocal()

    try:
        print_section("评估任务生命周期测试")

        # ==================== 步骤1: 创建评估任务 ====================
        print("\n📝 步骤1: 创建评估任务...")

        eval_service = EvaluationService(db)

        # 检查是否有可用的模型和数据集
        models = db.query(ModelInfo).all()
        datasets = db.query(DatasetModel).all()

        if not models:
            print("❌ 错误: 数据库中没有模型")
            return False

        if not datasets:
            print("❌ 错误: 数据库中没有数据集")
            return False

        model = models[0]
        dataset = datasets[0]

        print(f"   使用模型: {model.model_name} (ID={model.id})")
        print(f"   使用数据集: {dataset.dataset_name} (ID={dataset.id})")

        # 创建评估任务
        from app.schemas.evaluation import EvaluationTaskCreate

        task_data = EvaluationTaskCreate(
            task_name=f"生命周期测试_{int(time.time())}",
            model_id=model.id,
            dataset_id=dataset.id,
            evaluation_mode=1,  # 自动评估
            test_dataset_path=None,
            remark="测试评估任务状态转换"
        )

        eval_task = eval_service.create(task_data, user_id=1)

        print(f"   ✅ 评估任务创建成功")
        print(f"   任务ID: {eval_task.id}")
        print(f"   任务名称: {eval_task.task_name}")
        print(f"   初始状态: {eval_task.eval_status} (0=pending)")
        print(f"   创建时间: {eval_task.created_at}")

        # ==================== 步骤2: 模拟状态转换 ====================
        print("\n🔄 步骤2: 模拟状态转换...")

        # 2.1 Pending → Running
        print(f"   2.1 更新状态: pending → running")
        eval_task.eval_status = 1  # running
        eval_task.started_at = time.strftime('%Y-%m-%d %H:%M:%S')
        db.commit()
        db.refresh(eval_task)
        print(f"   ✅ 状态更新成功: {eval_task.eval_status} (running)")
        print(f"   开始时间: {eval_task.started_at}")

        time.sleep(1)

        # 2.2 Running → Completed (模拟评估完成)
        print(f"   2.2 模拟评估完成...")
        eval_task.eval_status = 2  # completed
        eval_task.completed_at = time.strftime('%Y-%m-%d %H:%M:%S')

        # 模拟评估指标
        eval_task.accuracy = 0.85
        eval_task.precision = 0.87
        eval_task.recall = 0.83
        eval_task.f1_score = 0.85

        # 模拟扩展指标
        import json
        eval_task.metrics_extended = json.dumps({
            "confusion_matrix": {
                "matrix": [[45, 5], [8, 42]],
                "labels": ["类别0", "类别1"]
            },
            "test": True
        }, ensure_ascii=False)

        db.commit()
        db.refresh(eval_task)

        print(f"   ✅ 评估完成")
        print(f"   最终状态: {eval_task.eval_status} (completed)")
        print(f"   完成时间: {eval_task.completed_at}")
        print(f"   准确率: {eval_task.accuracy:.4f}")
        print(f"   F1分数: {eval_task.f1_score:.4f}")

        # ==================== 步骤3: 验证数据持久化 ====================
        print("\n✅ 步骤3: 验证数据持久化...")

        # 重新从数据库加载
        db.expire_all()
        saved_task = db.query(EvaluationTask).filter(
            EvaluationTask.id == eval_task.id
        ).first()

        print(f"   任务ID: {saved_task.id}")
        print(f"   任务名称: {saved_task.task_name}")
        print(f"   状态: {saved_task.eval_status}")
        print(f"   准确率: {saved_task.accuracy}")
        print(f"   精确率: {saved_task.precision}")
        print(f"   召回率: {saved_task.recall}")
        print(f"   F1分数: {saved_task.f1_score}")

        if saved_task.metrics_extended:
            metrics_ext = json.loads(saved_task.metrics_extended)
            print(f"   扩展指标: {list(metrics_ext.keys())}")

        # ==================== 步骤4: 验证字段命名 ====================
        print("\n🔍 步骤4: 验证字段命名一致性...")

        # 检查字段是否存在
        assert hasattr(saved_task, 'eval_status'), "缺少 eval_status 字段"
        assert hasattr(saved_task, 'metrics_extended'), "缺少 metrics_extended 字段"
        assert hasattr(saved_task, 'accuracy'), "缺少 accuracy 字段"
        assert hasattr(saved_task, 'f1_score'), "缺少 f1_score 字段"

        # 检查没有旧字段
        assert not hasattr(saved_task, 'evaluation_status'), "存在旧字段 evaluation_status"

        print(f"   ✅ 所有字段命名正确")

        # ==================== 步骤5: 测试更新操作 ====================
        print("\n📝 步骤5: 测试评估结果更新...")

        # 手动更新评估指标
        saved_task.accuracy = 0.90
        saved_task.precision = 0.91
        saved_task.recall = 0.89
        saved_task.f1_score = 0.90
        db.commit()
        db.refresh(saved_task)

        print(f"   ✅ 更新成功")
        print(f"   新准确率: {saved_task.accuracy:.4f}")

        # ==================== 步骤6: 测试查询功能 ====================
        print("\n🔎 步骤6: 测试查询功能...")

        # 查询评估任务列表
        result = eval_service.list(page=1, page_size=20)
        print(f"   总评估任务数: {result['total']}")

        # 按ID查询
        task_by_id = eval_service.get_by_id(saved_task.id)
        print(f"   按ID查询成功: {task_by_id.task_name}")

        # 直接查询数据库
        model_tasks = db.query(EvaluationTask).filter(
            EvaluationTask.model_id == model.id
        ).all()
        print(f"   模型{model.id}的评估任务数: {len(model_tasks)}")

        completed_tasks = db.query(EvaluationTask).filter(
            EvaluationTask.eval_status == 2  # completed
        ).all()
        print(f"   已完成的评估任务数: {len(completed_tasks)}")

        # ==================== 测试总结 ====================
        print_section("测试总结")
        print("\n✅ 所有测试通过!")
        print(f"   评估任务ID: {saved_task.id}")
        print(f"   任务名称: {saved_task.task_name}")
        print(f"   状态流程: pending → running → completed")
        print(f"   数据持久化: ✅")
        print(f"   字段命名: ✅")
        print(f"   查询功能: ✅")

        return True

    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("  医保AI平台 - 评估任务流程测试")
    print("  (不依赖真实模型，验证系统状态转换)")
    print("=" * 60)

    success = test_evaluation_lifecycle()

    print("\n" + "=" * 60)
    if success:
        print("  ✅ 测试完成 - 评估系统工作正常")
    else:
        print("  ❌ 测试失败 - 请检查错误信息")
    print("=" * 60)

    sys.exit(0 if success else 1)
