#!/usr/bin/env python3
"""
测试队列执行器 - 完整流程测试

1. 提交任务到队列
2. 自动调度
3. 启动执行器
4. 监控任务状态
5. 验证资源释放
"""
import sys
import os
import asyncio
sys.path.insert(0, os.path.dirname(__file__))

from app.core.database import SessionLocal
from app.services.task_scheduler import TaskScheduler
from app.services.queue_executor import queue_executor
from app.models.task_queue import TaskQueue, TaskStatus
from app.models.resource_node import ResourceNode
import json
from datetime import datetime


async def test_queue_executor():
    """测试队列执行器的完整流程"""

    print("=" * 80)
    print("🧪 测试队列执行器")
    print("=" * 80)

    db = SessionLocal()

    try:
        # ========================================
        # 步骤 1: 准备环境
        # ========================================
        print("\n📋 步骤 1: 准备测试环境")
        print("-" * 80)

        # 释放节点资源
        node = db.query(ResourceNode).first()
        if node:
            node.cpu_used = 0
            node.memory_used = 0
            node.gpu_used = 0
            db.commit()
            print(f"✅ 节点资源已重置: {node.name}")

        # 清理旧测试任务
        old_tasks = db.query(TaskQueue).filter(
            TaskQueue.task_name.like("test_executor_%")
        ).all()
        for task in old_tasks:
            TaskScheduler.release_task_resources(db, task.id)
            db.delete(task)
        db.commit()
        print("✅ 旧测试任务已清理")

        # ========================================
        # 步骤 2: 提交测试任务
        # ========================================
        print("\n📋 步骤 2: 提交测试任务到队列")
        print("-" * 80)

        # 创建一个简单的测试任务（不需要GPU，可以快速执行）
        task = TaskScheduler.submit_task(
            db=db,
            task_type="training",
            task_name="test_executor_simple",
            task_config={
                "test": True,
                "model_id": 1,
                "dataset_id": 1,
                "epochs": 1,  # 只训练1轮，快速测试
                "batch_size": 4
            },
            user_id=1,
            username="test_user",
            required_cpu_cores=2,
            required_memory_gb=4,
            required_gpu_count=0,  # 不需要GPU
            estimated_duration_minutes=5,
            priority="high"
        )

        print(f"✅ 任务已提交")
        print(f"   任务ID: {task.id}")
        print(f"   任务名称: {task.task_name}")
        print(f"   初始状态: {task.status}")

        # ========================================
        # 步骤 3: 检查调度状态
        # ========================================
        print("\n📋 步骤 3: 检查任务调度状态")
        print("-" * 80)

        db.refresh(task)
        print(f"任务状态: {task.status}")
        print(f"分配节点: {task.assigned_node_name or 'N/A'}")

        if task.status != TaskStatus.SCHEDULED.value:
            print("⚠️  任务未调度，尝试手动调度...")
            scheduled_count = TaskScheduler.schedule_pending_tasks(db)
            print(f"调度结果: {scheduled_count} 个任务")
            db.refresh(task)

        # ========================================
        # 步骤 4: 启动队列执行器
        # ========================================
        print("\n📋 步骤 4: 启动队列执行器")
        print("-" * 80)

        print("🚀 启动执行器，开始监控任务...")
        print("   (执行器将在后台运行10秒)\n")

        # 启动执行器并运行10秒
        import time
        start_time = time.time()
        check_interval = 2  # 每2秒检查一次
        max_duration = 30   # 最多运行30秒

        last_status = task.status
        status_changes = []

        while time.time() - start_time < max_duration:
            # 刷新任务状态
            db.refresh(task)

            # 记录状态变化
            if task.status != last_status:
                status_changes.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "from": last_status,
                    "to": task.status
                })
                last_status = task.status
                print(f"📊 状态变化: {last_status} → {task.status}")

            # 检查节点资源
            node = db.query(ResourceNode).first()
            print(f"[{datetime.now().strftime('%H:%M:%S')}] "
                  f"任务状态: {task.status:<12} | "
                  f"节点资源: CPU {node.cpu_used}/{node.cpu_total}, "
                  f"内存 {node.memory_used}/{node.memory_total} GB")

            # 如果任务完成或失败，停止
            if task.status in [TaskStatus.COMPLETED.value, TaskStatus.FAILED.value, TaskStatus.CANCELLED.value]:
                print(f"\n✅ 任务已结束，最终状态: {task.status}")
                if task.error_message:
                    print(f"错误信息: {task.error_message}")
                break

            # 启动执行器（模拟）
            await queue_executor.start_scheduled_tasks(db)

            # 等待下一次检查
            await asyncio.sleep(check_interval)

        # ========================================
        # 步骤 5: 查看最终状态
        # ========================================
        print("\n📋 步骤 5: 最终状态")
        print("-" * 80)

        db.refresh(task)
        node = db.query(ResourceNode).first()

        print(f"\n任务信息:")
        print(f"  ID: {task.id}")
        print(f"  名称: {task.task_name}")
        print(f"  状态: {task.status}")
        print(f"  分配节点: {task.assigned_node_name or 'N/A'}")
        print(f"  创建时间: {task.created_at}")
        print(f"  调度时间: {task.assigned_at}")
        print(f"  开始时间: {task.started_at}")
        print(f"  完成时间: {task.completed_at}")

        print(f"\n状态变化历史:")
        for change in status_changes:
            print(f"  {change['time']}: {change['from']} → {change['to']}")

        if not status_changes:
            print("  (无状态变化)")

        print(f"\n节点资源:")
        print(f"  CPU: {node.cpu_used}/{node.cpu_total} ({node.cpu_used/node.cpu_total*100:.1f}%)")
        print(f"  内存: {node.memory_used}/{node.memory_total} GB ({node.memory_used/node.memory_total*100:.1f}%)")
        print(f"  GPU: {node.gpu_used}/{node.gpu_count}")

        # ========================================
        # 步骤 6: 验证资源释放
        # ========================================
        print("\n📋 步骤 6: 验证资源释放")
        print("-" * 80)

        if task.status in [TaskStatus.COMPLETED.value, TaskStatus.FAILED.value, TaskStatus.CANCELLED.value]:
            # 检查资源是否释放
            allocations = db.query(NodeAllocation).filter(
                NodeAllocation.task_id == task.id,
                NodeAllocation.status == 'active'
            ).count()

            if allocations == 0:
                print("✅ 资源已正确释放")
            else:
                print(f"⚠️  仍有 {allocations} 个活跃的资源分配记录")

            # 手动释放资源（如果未释放）
            TaskScheduler.release_task_resources(db, task.id)
            db.refresh(node)
            print(f"清理后节点资源: CPU {node.cpu_used}/{node.cpu_total}, 内存 {node.memory_used}/{node.memory_total}")

        # ========================================
        # 步骤 7: 总结
        # ========================================
        print("\n" + "=" * 80)
        print("✅ 测试完成")
        print("=" * 80)

        print(f"\n📊 测试结果:")
        print(f"  任务ID: {task.id}")
        print(f"  最终状态: {task.status}")
        print(f"  状态变化次数: {len(status_changes)}")

        if task.status == TaskStatus.COMPLETED.value:
            print(f"\n🎉 成功！任务队列系统正常工作！")
        elif task.status == TaskStatus.RUNNING.value:
            print(f"\n⏳ 任务仍在运行中...")
            print(f"   您可以继续监控或等待完成")
        elif task.status == TaskStatus.FAILED.value:
            print(f"\n❌ 任务失败")
            print(f"   错误: {task.error_message}")
        else:
            print(f"\n⚠️  任务状态: {task.status}")
            print(f"   可能需要手动检查")

        print(f"\n💡 下一步:")
        print(f"  1. 如果状态是 completed，说明执行器工作正常 ✅")
        print(f"  2. 如果状态是 running，可以继续等待完成 ⏳")
        print(f"  3. 如果状态是 failed，检查错误日志 🔍")

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(test_queue_executor())
