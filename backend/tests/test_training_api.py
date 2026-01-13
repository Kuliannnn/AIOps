import requests
import time
import json
import asyncio
import sys

sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.schemas.training import TrainingTaskCreate
from app.services.training import TrainingService
from app.services.training_executor import training_executor

BASE_URL = "http://localhost:8000/api/v1"

async def test_create_and_start_training():
    """测试创建并启动训练任务"""
    
    # 1. 创建训练任务
    print("=" * 60)
    print("步骤 1: 创建训练任务")
    print("=" * 60)
    
    create_data = {
        "task_name": "test_full_training_async",
        "model_id": 21,
        "dataset_id": 24,
        "algorithm": "lora",
        "framework": "pytorch",
        "device_type": "cpu",
        "hyperparameters": {
            "epochs": 1,
            "batch_size": 4,
            "learning_rate": 0.001
        },
        "estimated_duration": 120,
        "data_format": "jsonl",
        "remark": "完整流程测试(异步)"
    }
    
    db = SessionLocal()
    
    try:
        # 创建任务
        service = TrainingService(db)
        task_data = TrainingTaskCreate(**create_data)
        task = service.create(task_data, user_id=1)
        
        task_id = task.id
        print(f"✅ 任务创建成功!")
        print(f"   任务ID: {task_id}")
        print(f"   任务名称: {task.task_name}")
        print(f"   状态: {task.training_status}")
        
        # 启动训练
        print("\n" + "=" * 60)
        print("步骤 2: 启动训练")
        print("=" * 60)
        
        task = service.start_training(task_id, user_id=1)
        print(f"✅ 训练已启动!")
        print(f"   当前状态: {task.training_status}")
        
        # 使用training_executor启动实际训练(异步)
        training_executor.start_task(task_id)
        print(f"✅ 训练执行器已启动!")
        
        # 3. 监控训练进度
        print("\n" + "=" * 60)
        print("步骤 3: 监控训练进度 (每10秒检查一次)")
        print("=" * 60)
        
        max_wait = 300  # 最多等待5分钟
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            # 查询任务状态
            db.refresh(task)
            status = task.training_status
            progress = task.training_progress or 0
            
            status_map = {
                1: "待训练",
                2: "训练中",
                3: "已完成",
                4: "失败",
                5: "已取消"
            }
            
            elapsed = int(time.time() - start_time)
            print(f"[{elapsed:3d}s] 状态: {status_map.get(status, status)} | 进度: {progress:.1f}%")
            
            if status == 3:
                print("\n" + "=" * 60)
                print("✅ 训练完成!")
                print("=" * 60)
                print(f"   最终Loss: {task.final_loss}")
                print(f"   准确率: {task.accuracy}")
                print(f"   检查点路径: {task.checkpoint_path}")
                print(f"   日志路径: {task.log_path}")
                
                # 检查输出文件
                import os
                if task.log_path:
                    log_path = task.log_path.replace('notebooks/outputs/', '/Users/raochiyue/Documents/codes/internship/医保平台/backend/notebooks/outputs/')
                    if os.path.exists(log_path):
                        print(f"\n   ✅ 输出文件已生成: {log_path}")
                    else:
                        print(f"\n   ⚠️ 输出文件不存在: {log_path}")
                
                return task
            elif status == 4:
                print("\n" + "=" * 60)
                print("❌ 训练失败!")
                print("=" * 60)
                return task
            
            await asyncio.sleep(10)
        
        print("\n⏱️ 超时: 训练未在指定时间内完成")
        return None
        
    finally:
        db.close()

async def main():
    result = await test_create_and_start_training()
    
    if result and result.training_status == 3:
        print("\n🎉 测试成功! 训练流程全部通过!")
        return 0
    else:
        print("\n❌ 测试失败!")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
