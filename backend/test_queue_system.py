#!/usr/bin/env python3
"""
测试任务队列系统

用法:
python test_queue_system.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.core.database import SessionLocal
from app.services.task_scheduler import TaskScheduler
from app.models.task_queue import TaskQueue, TaskPriority
from app.models.resource_node import ResourceNode
import json
from datetime import datetime

def test_queue_system():
    """测试任务队列系统的完整流程"""

    print("=" * 80)
    print("🧪 测试任务队列系统")
    print("=" * 80)

    db = SessionLocal()

    try:
        # ========================================
        # 步骤 1: 检查资源节点
        # ========================================
        print("\n📋 步骤 1: 检查资源节点")
        print("-" * 80)

        nodes = db.query(ResourceNode).all()
        print(f"当前节点数量: {len(nodes)}")

        if not nodes:
            print("❌ 没有可用的资源节点！")
            print("💡 创建测试节点...")

            test_node = ResourceNode(
                name="本地测试节点",
                node_type="local",
                cpu_total=8,
                cpu_used=0,
                memory_total=16,
                memory_used=0,
                gpu_count=1,
                gpu_used=0,
                status="active"
            )
            db.add(test_node)
            db.commit()
            print("✅ 已创建测试节点")

            nodes = [test_node]

        for node in nodes:
            print(f"\n节点: {node.name}")
            print(f"  CPU: {node.cpu_used}/{node.cpu_total}")
            print(f"  内存: {node.memory_used}/{node.memory_total} GB")
            print(f"  GPU: {node.gpu_used}/{node.gpu_count}")
            print(f"  状态: {node.status}")

        # ========================================
        # 步骤 2: 清理旧的测试任务
        # ========================================
        print("\n📋 步骤 2: 清理旧的测试任务")
        print("-" * 80)

        old_tasks = db.query(TaskQueue).filter(
            TaskQueue.task_name.like("test_queue_%")
        ).all()

        if old_tasks:
            print(f"找到 {len(old_tasks)} 个旧测试任务，正在删除...")
            for task in old_tasks:
                # 释放资源
                TaskScheduler.release_task_resources(db, task.id)
                db.delete(task)
            db.commit()
            print("✅ 旧测试任务已清理")
        else:
            print("✅ 没有旧测试任务")

        # ========================================
        # 步骤 3: 提交测试任务到队列
        # ========================================
        print("\n📋 步骤 3: 提交测试任务到队列")
        print("-" * 80)

        test_tasks = [
            {
                "name": "test_queue_high_priority",
                "priority": TaskPriority.HIGH.value,
                "cpu": 2,
                "memory": 4,
                "gpu": 0,
                "duration": 10
            },
            {
                "name": "test_queue_medium_priority",
                "priority": TaskPriority.MEDIUM.value,
                "cpu": 4,
                "memory": 8,
                "gpu": 1,
                "duration": 15
            },
            {
                "name": "test_queue_low_priority",
                "priority": TaskPriority.LOW.value,
                "cpu": 1,
                "memory": 2,
                "gpu": 0,
                "duration": 5
            }
        ]

        submitted_tasks = []

        for task_config in test_tasks:
            print(f"\n提交任务: {task_config['name']}")
            print(f"  优先级: {task_config['priority']}")
            print(f"  资源: CPU={task_config['cpu']}, 内存={task_config['memory']}GB, GPU={task_config['gpu']}")

            task = TaskScheduler.submit_task(
                db=db,
                task_type="training",
                task_name=task_config["name"],
                task_config={
                    "test": True,
                    "duration_minutes": task_config["duration"]
                },
                user_id=1,
                username="test_user",
                required_cpu_cores=task_config["cpu"],
                required_memory_gb=task_config["memory"],
                required_gpu_count=task_config["gpu"],
                estimated_duration_minutes=task_config["duration"],
                priority=task_config["priority"]
            )

            submitted_tasks.append(task)
            print(f"  ✅ 任务已提交，ID: {task.id}, 状态: {task.status}")

        # ========================================
        # 步骤 4: 查看队列状态
        # ========================================
        print("\n📋 步骤 4: 查看队列状态")
        print("-" * 80)

        all_tasks = db.query(TaskQueue).filter(
            TaskQueue.task_name.like("test_queue_%")
        ).order_by(TaskQueue.created_at).all()

        print(f"\n队列中的测试任务 ({len(all_tasks)} 个):")
        print("-" * 80)
        print(f"{'ID':<5} {'名称':<30} {'状态':<12} {'优先级':<10}")
        print("-" * 80)

        for task in all_tasks:
            print(f"{task.id:<5} {task.task_name:<30} {task.status:<12} {task.priority:<10}")

        # ========================================
        # 步骤 5: 获取队列统计
        # ========================================
        print("\n📋 步骤 5: 队列统计")
        print("-" * 80)

        status_info = TaskScheduler.get_queue_status(db)
        print(f"等待中 (pending):      {status_info['pending']}")
        print(f"已调度 (scheduled):    {status_info['scheduled']}")
        print(f"运行中 (running):      {status_info['running']}")
        print(f"总等待数:              {status_info['total_waiting']}")

        # ========================================
        # 步骤 6: 手动触发调度
        # ========================================
        print("\n📋 步骤 6: 手动触发任务调度")
        print("-" * 80)

        scheduled_count = TaskScheduler.schedule_pending_tasks(db)
        print(f"✅ 调度完成，成功调度 {scheduled_count} 个任务")

        # ========================================
        # 步骤 7: 查看调度后的状态
        # ========================================
        print("\n📋 步骤 7: 调度后的任务状态")
        print("-" * 80)

        all_tasks = db.query(TaskQueue).filter(
            TaskQueue.task_name.like("test_queue_%")
        ).order_by(TaskQueue.created_at).all()

        print(f"\n任务状态更新:")
        print("-" * 80)
        print(f"{'ID':<5} {'名称':<30} {'状态':<12} {'节点':<15} {'分配时间'}")
        print("-" * 80)

        for task in all_tasks:
            assigned_time = task.assigned_at.strftime("%H:%M:%S") if task.assigned_at else "N/A"
            node_name = task.assigned_node_name or "N/A"
            print(f"{task.id:<5} {task.task_name:<30} {task.status:<12} {node_name:<15} {assigned_time}")

        # ========================================
        # 步骤 8: 查看节点负载
        # ========================================
        print("\n📋 步骤 8: 节点资源使用情况")
        print("-" * 80)

        nodes = db.query(ResourceNode).all()
        for node in nodes:
            print(f"\n节点: {node.name}")
            print(f"  CPU使用:  {node.cpu_used}/{node.cpu_total} ({node.cpu_used/node.cpu_total*100:.1f}%)")
            print(f"  内存使用:  {node.memory_used}/{node.memory_total} GB ({node.memory_used/node.memory_total*100:.1f}%)")
            print(f"  GPU使用:  {node.gpu_used}/{node.gpu_count}")

            # 获取节点的任务详情
            workload = TaskScheduler.get_node_workload(db, node.id)
            if workload and workload.get('tasks'):
                print(f"  运行中的任务:")
                for t in workload['tasks']:
                    print(f"    - 任务 {t['task_id']}: {t['task_name']}")

        # ========================================
        # 步骤 9: 总结
        # ========================================
        print("\n" + "=" * 80)
        print("✅ 测试完成")
        print("=" * 80)
        print("\n📊 测试结果总结:")
        print(f"  - 提交任务数: {len(submitted_tasks)}")
        print(f"  - 调度成功数: {scheduled_count}")
        print(f"  - 队列状态: pending={status_info['pending']}, scheduled={status_info['scheduled']}")
        print("\n💡 下一步:")
        print("  1. 如果 scheduled_count > 0，说明调度成功 ✅")
        print("  2. 如果 scheduled_count = 0，说明资源不足或没有可用节点")
        print("  3. 可以继续测试任务执行、取消等功能")
        print("\n🔍 查看数据库:")
        print("  - SELECT * FROM t_task_queue WHERE task_name LIKE 'test_queue_%';")
        print("  - SELECT * FROM t_node_allocation WHERE status='active';")
        print("  - SELECT * FROM t_resource_node;")

        # 保存任务ID供后续使用
        with open("/tmp/test_queue_task_ids.txt", "w") as f:
            for task in submitted_tasks:
                f.write(f"{task.id}\n")
        print(f"\n📝 任务ID已保存到: /tmp/test_queue_task_ids.txt")

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

    finally:
        db.close()

if __name__ == "__main__":
    test_queue_system()
