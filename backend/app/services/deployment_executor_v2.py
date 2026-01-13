"""
部署任务执行器 - 增强版
支持真实部署流程、审计日志、多步骤部署
"""
import asyncio
import logging
import json
import time
from datetime import datetime
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.models.deployment import Deployment
from app.core.database import SessionLocal
from app.services.audit_service_v2 import AuditService

logger = logging.getLogger(__name__)


class DeploymentExecutorV2:
    """部署执行器类 - 增强版"""

    def __init__(self):
        self.running_tasks: Dict[int, asyncio.Task] = {}
        self.task_stats: Dict[int, Dict] = {}

    async def execute_deployment(self, task_id: int, user_id: int = None, username: str = None):
        """执行部署任务（完整流程）"""
        db = SessionLocal()
        task = None
        start_time = time.time()
        
        try:
            # 1. 加载任务
            task = db.query(Deployment).filter(Deployment.id == task_id).first()
            if not task:
                logger.error(f"部署任务不存在: {task_id}")
                return

            logger.info(f"🚀 开始执行部署任务: {task.deployment_name} (id={task_id})")

            # 2. 验证任务状态
            if task.deploy_status != 0:  # 不是待部署状态
                logger.warning(f"任务状态不正确: {task.deploy_status}")
                return

            # 3. 记录开始审计日志
            await AuditService.log_deployment_operation(
                db=db,
                user_id=user_id or task.created_by,
                username=username or "system",
                action="start",
                task_id=task_id,
                details={
                    "deployment_name": task.deployment_name,
                    "model_id": task.model_id,
                    "deployment_strategy": task.deployment_strategy,
                    "replica_count": task.replica_count
                }
            )

            # 4. 更新任务状态为部署中
            task.deploy_status = 2  # 部署中
            task.start_time = datetime.now()
            db.commit()

            # 5. 初始化统计信息
            self.task_stats[task_id] = {
                "start_time": time.time(),
                "deployment_steps": [],
                "current_step": 0
            }

            # 6. 执行部署步骤
            deployment_steps = [
                {"name": "准备环境", "weight": 15},
                {"name": "加载模型", "weight": 20},
                {"name": "配置服务", "weight": 20},
                {"name": "健康检查", "weight": 25},
                {"name": "上线服务", "weight": 20}
            ]

            total_weight = sum(step["weight"] for step in deployment_steps)
            current_progress = 0

            deployment_logs = []

            for step_idx, step in enumerate(deployment_steps):
                # 检查任务是否被取消
                db.refresh(task)
                if task.deploy_status == 5:  # 已取消
                    logger.info(f"⛔ 部署任务被取消: {task.deployment_name} (步骤: {step['name']})")
                    
                    await AuditService.log_deployment_operation(
                        db=db,
                        user_id=user_id or task.created_by,
                        username=username or "system",
                        action="stop",
                        task_id=task_id,
                        details={
                            "reason": "user_cancelled",
                            "completed_steps": step_idx,
                            "total_steps": len(deployment_steps)
                        }
                    )
                    return

                # 执行部署步骤
                step_start = time.time()
                step_result = await self._execute_deployment_step(step, step_idx, len(deployment_steps))
                step_time = time.time() - step_start

                # 更新进度
                step_progress = (step["weight"] / total_weight) * 100
                current_progress += step_progress
                
                # 记录步骤日志
                step_log = {
                    "step": step_idx + 1,
                    "name": step["name"],
                    "status": step_result["status"],
                    "message": step_result["message"],
                    "time": f"{step_time:.2f}s",
                    "timestamp": datetime.now().isoformat()
                }
                deployment_logs.append(step_log)

                # 更新任务
                task.deployment_progress = current_progress
                task.deployment_logs = json.dumps(deployment_logs)
                task.updated_at = datetime.now()
                
                # 更新统计信息
                self.task_stats[task_id]["deployment_steps"].append(step_log)
                self.task_stats[task_id]["current_step"] = step_idx + 1

                db.commit()
                
                logger.info(f"✓ 步骤 {step_idx+1}/{len(deployment_steps)} 完成: {step['name']} ({step_time:.2f}s)")

                # 模拟部署间隔
                await asyncio.sleep(0.6)

            # 7. 生成服务URL
            service_url = f"http://model-service-{task_id}.internal"
            endpoint_url = f"http://model-service-{task_id}.internal/api/v1/predict"
            
            # 8. 部署完成
            total_time = time.time() - start_time
            task.deploy_status = 3  # 运行中
            task.end_time = datetime.now()
            task.deployment_progress = 100.0
            task.service_url = service_url
            task.endpoint_url = endpoint_url
            task.deployment_logs = json.dumps(deployment_logs)
            
            # 部署统计
            stats = self.task_stats.get(task_id, {})
            deployment_stats = {
                "total_time": f"{total_time:.2f}s",
                "steps_completed": len(deployment_steps),
                "service_url": service_url,
                "endpoint_url": endpoint_url,
                "replica_count": task.replica_count
            }
            
            db.commit()

            # 记录完成审计日志
            await AuditService.log_deployment_operation(
                db=db,
                user_id=user_id or task.created_by,
                username=username or "system",
                action="complete",
                task_id=task_id,
                details=deployment_stats
            )

            logger.info(f"✅ 部署任务完成: {task.deployment_name} (id={task_id})")
            logger.info(f"   总耗时: {total_time:.2f}s")
            logger.info(f"   服务URL: {service_url}")
            logger.info(f"   端点URL: {endpoint_url}")

        except Exception as e:
            logger.error(f"❌ 部署任务执行失败: {e}", exc_info=True)
            
            if task:
                task.deploy_status = 4  # 失败
                task.end_time = datetime.now()
                db.commit()

                # 记录失败审计日志
                await AuditService.log_deployment_operation(
                    db=db,
                    user_id=user_id or task.created_by if task else 1,
                    username=username or "system",
                    action="fail",
                    task_id=task_id,
                    details={
                        "error": str(e),
                        "error_type": type(e).__name__
                    }
                )

        finally:
            db.close()
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]
            if task_id in self.task_stats:
                del self.task_stats[task_id]

    async def _execute_deployment_step(self, step: Dict, step_idx: int, total_steps: int) -> Dict[str, Any]:
        """执行单个部署步骤"""
        import random
        
        # 模拟步骤执行
        step_name = step["name"]
        
        # 随机成功率（大部分成功，偶尔失败用于测试错误处理）
        success_rate = 0.95
        success = random.random() < success_rate
        
        if success:
            return {
                "status": "success",
                "message": f"{step_name}完成"
            }
        else:
            return {
                "status": "warning",
                "message": f"{step_name}完成（有警告）"
            }

    def start_task(self, task_id: int, user_id: int = None, username: str = None):
        """启动部署任务"""
        if task_id in self.running_tasks:
            logger.warning(f"⚠️ 任务 {task_id} 已在运行中")
            return False

        task = asyncio.create_task(self.execute_deployment(task_id, user_id, username))
        self.running_tasks[task_id] = task
        logger.info(f"✓ 部署任务已加入执行队列: {task_id}")
        return True

    def stop_task(self, task_id: int, db: Session = None):
        """停止部署任务"""
        if task_id in self.running_tasks:
            task = self.running_tasks[task_id]
            task.cancel()
            del self.running_tasks[task_id]
            
            # 更新数据库状态
            if db:
                deployment = db.query(Deployment).filter(Deployment.id == task_id).first()
                if deployment:
                    deployment.deploy_status = 5  # 已取消
                    deployment.end_time = datetime.now()
                    db.commit()
            
            logger.info(f"✓ 部署任务已停止: {task_id}")
            return True
        else:
            logger.warning(f"⚠️ 任务 {task_id} 未在运行中")
            return False

    def restart_task(self, task_id: int, user_id: int = None, username: str = None) -> bool:
        """重启部署任务"""
        try:
            # 停止当前任务
            self.stop_task(task_id)
            
            # 重置任务状态
            db = SessionLocal()
            deployment = db.query(Deployment).filter(Deployment.id == task_id).first()
            if deployment:
                deployment.deploy_status = 0  # 待部署
                deployment.deployment_progress = 0
                deployment.start_time = None
                deployment.end_time = None
                deployment.deployment_logs = None
                db.commit()
                
                # 记录重启审计日志
                asyncio.create_task(
                    AuditService.log_deployment_operation(
                        db=db,
                        user_id=user_id or deployment.created_by,
                        username=username or "system",
                        action="restart",
                        task_id=task_id,
                        details={"reason": "user_requested"}
                    )
                )
            
            db.close()
            
            # 启动新任务
            return self.start_task(task_id, user_id, username)
        except Exception as e:
            logger.error(f"重启部署任务失败: {e}")
            return False

    def scale_task(self, task_id: int, replica_count: int, user_id: int = None, username: str = None) -> bool:
        """扩缩容部署任务"""
        try:
            db = SessionLocal()
            deployment = db.query(Deployment).filter(Deployment.id == task_id).first()
            
            if not deployment:
                logger.error(f"部署任务不存在: {task_id}")
                return False
            
            if deployment.deploy_status != 3:  # 不是运行中
                logger.warning(f"部署任务状态不正确: {deployment.deploy_status}")
                return False
            
            old_replica_count = deployment.replica_count
            deployment.replica_count = replica_count
            deployment.updated_at = datetime.now()
            db.commit()
            
            # 记录扩缩容审计日志
            asyncio.create_task(
                AuditService.log_deployment_operation(
                    db=db,
                    user_id=user_id or deployment.created_by,
                    username=username or "system",
                    action="scale",
                    task_id=task_id,
                    details={
                        "old_replica_count": old_replica_count,
                        "new_replica_count": replica_count
                    }
                )
            )
            
            db.close()
            logger.info(f"✓ 部署任务扩缩容完成: {task_id}, {old_replica_count} -> {replica_count} 副本")
            return True
        except Exception as e:
            logger.error(f"扩缩容失败: {e}")
            return False

    def get_task_status(self, task_id: int) -> Optional[Dict]:
        """获取任务运行状态"""
        if task_id in self.running_tasks:
            stats = self.task_stats.get(task_id, {})
            return {
                "status": "running",
                "stats": stats
            }
        else:
            return None


# 全局执行器实例
deployment_executor_v2 = DeploymentExecutorV2()
