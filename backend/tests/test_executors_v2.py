"""测试增强版执行器"""

import asyncio
import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.services.training_executor_v2 import training_executor_v2
from app.services.evaluation_executor_v2 import evaluation_executor_v2
from app.services.deployment_executor_v2 import deployment_executor_v2


async def test_training_executor():
    """测试训练执行器"""
    print("\n" + "="*60)
    print("🧪 测试1: 训练执行器")
    print("="*60)
    
    db = SessionLocal()
    
    try:
        # 创建测试任务
        from app.models.training import TrainingTask
        task = TrainingTask(
            task_name="测试训练任务",
            model_id=1,
            dataset_id=1,
            algorithm="lora",
            epochs=5,  # 减少epoch用于快速测试
            batch_size=32,
            learning_rate=0.001,
            training_status=0,
            created_by=1
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        
        task_id = task.id
        print(f"✓ 创建训练任务: task_id={task_id}")
        
        # 启动训练
        print(f"\n🚀 启动训练...")
        training_executor_v2.start_task(task_id, user_id=1, username="test_user")
        
        # 等待训练完成
        await asyncio.sleep(15)  # 等待训练完成
        
        # 检查结果
        db.refresh(task)
        print(f"\n✅ 训练状态: {task.training_status}")
        print(f"   进度: {task.training_progress:.1f}%")
        print(f"   最终loss: {task.final_loss:.4f}")
        print(f"   开始时间: {task.start_time}")
        print(f"   结束时间: {task.end_time}")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


async def test_evaluation_executor():
    """测试评估执行器"""
    print("\n" + "="*60)
    print("🧪 测试2: 评估执行器")
    print("="*60)
    
    db = SessionLocal()
    
    try:
        # 创建测试任务
        from app.models.evaluation import EvaluationTask
        task = EvaluationTask(
            task_name="测试评估任务",
            model_id=1,
            dataset_id=1,
            eval_mode="auto",
            eval_status=0,
            created_by=1
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        
        task_id = task.id
        print(f"✓ 创建评估任务: task_id={task_id}")
        
        # 启动评估
        print(f"\n🚀 启动评估...")
        evaluation_executor_v2.start_task(task_id, user_id=1, username="test_user")
        
        # 等待评估完成
        await asyncio.sleep(12)  # 等待评估完成
        
        # 检查结果
        db.refresh(task)
        print(f"\n✅ 评估状态: {task.eval_status}")
        print(f"   进度: {task.evaluation_progress:.1f}%")
        print(f"   Accuracy: {task.accuracy:.2%}")
        print(f"   Precision: {task.precision:.2%}")
        print(f"   Recall: {task.recall:.2%}")
        print(f"   F1 Score: {task.f1_score:.2%}")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


async def test_deployment_executor():
    """测试部署执行器"""
    print("\n" + "="*60)
    print("🧪 测试3: 部署执行器")
    print("="*60)
    
    db = SessionLocal()
    
    try:
        # 创建测试任务
        from app.models.deployment import Deployment
        task = Deployment(
            deployment_name="测试部署任务",
            model_id=1,
            deployment_strategy="rolling",
            replica_count=2,
            deploy_status=0,
            created_by=1
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        
        task_id = task.id
        print(f"✓ 创建部署任务: task_id={task_id}")
        
        # 启动部署
        print(f"\n🚀 启动部署...")
        deployment_executor_v2.start_task(task_id, user_id=1, username="test_user")
        
        # 等待部署完成
        await asyncio.sleep(10)  # 等待部署完成
        
        # 检查结果
        db.refresh(task)
        print(f"\n✅ 部署状态: {task.deploy_status}")
        print(f"   进度: {task.deployment_progress:.1f}%")
        print(f"   服务URL: {task.service_url}")
        print(f"   端点URL: {task.endpoint_url}")
        print(f"   副本数: {task.replica_count}")
        
        if task.deployment_logs:
            import json
            logs = json.loads(task.deployment_logs)
            print(f"\n📋 部署日志:")
            for log in logs:
                print(f"   步骤{log['step']}: {log['name']} - {log['status']}")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


async def main():
    """主测试函数"""
    print("\n" + "="*60)
    print("🚀 开始测试增强版执行器")
    print("="*60)
    
    # 测试训练执行器
    await test_training_executor()
    
    # 等待一下
    await asyncio.sleep(2)
    
    # 测试评估执行器
    await test_evaluation_executor()
    
    # 等待一下
    await asyncio.sleep(2)
    
    # 测试部署执行器
    await test_deployment_executor()
    
    print("\n" + "="*60)
    print("✅ 所有测试完成")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())
