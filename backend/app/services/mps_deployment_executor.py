"""
MPS真实部署执行器 - 支持本地部署推理服务

在M3 MacBook Pro上启动真实的推理服务器进程
"""
import os
import subprocess
import logging
import json
import time
import signal
from datetime import datetime
from typing import Dict
from sqlalchemy.orm import Session
from pathlib import Path

from app.models.deployment import ModelDeployment
from app.models.model import ModelInfo

logger = logging.getLogger(__name__)


class MPSDeploymentExecutor:
    """MPS部署执行器 - 启动本地推理服务器"""

    def __init__(self, db: Session):
        self.db = db
        self.running_processes: Dict[int, subprocess.Popen] = {}

    async def execute_deployment(self, task_id: int):
        """执行真实部署"""
        # 1. 加载任务信息
        task = self.db.query(ModelDeployment).filter(
            ModelDeployment.id == task_id
        ).first()

        if not task:
            raise ValueError(f"Deployment task {task_id} not found")

        logger.info(f"🎯 开始部署任务: {task.deployment_name}")

        # 2. 更新状态为部署中
        task.deploy_status = 2  # 部署中
        self.db.commit()

        try:
            # 3. 获取模型路径
            model_path = self._get_model_path(task.model_id)

            # 4. 检查推理服务器文件
            inference_server_path = Path(__file__).parent / "inference_server.py"
            if not inference_server_path.exists():
                raise FileNotFoundError(f"推理服务器文件不存在: {inference_server_path}")

            # 5. 配置端口
            port = 8001 + task_id  # 每个部署使用不同端口
            host = "127.0.0.1"

            # 6. 准备环境变量
            env = os.environ.copy()
            env["MODEL_PATH"] = model_path
            env["INFERENCE_PORT"] = str(port)
            env["INFERENCE_HOST"] = host

            # 7. 记录部署日志
            deployment_logs = []
            deployment_logs.append({
                "timestamp": datetime.now().isoformat(),
                "step": "准备环境",
                "message": f"模型路径: {model_path}"
            })
            task.deployment_logs = json.dumps(deployment_logs, ensure_ascii=False)
            task.deployment_progress = 20
            self.db.commit()

            # 8. 启动推理服务器进程
            logger.info(f"🚀 启动推理服务器: python {inference_server_path}")

            process = subprocess.Popen(
                ["python", str(inference_server_path)],
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            self.running_processes[task_id] = process

            deployment_logs.append({
                "timestamp": datetime.now().isoformat(),
                "step": "启动服务",
                "message": f"进程ID: {process.pid}"
            })
            task.deployment_logs = json.dumps(deployment_logs, ensure_ascii=False)
            task.deployment_progress = 50
            self.db.commit()

            # 9. 等待服务启动
            logger.info("⏳ 等待推理服务器启动...")
            await self._wait_for_service(host, port, max_wait=30)

            deployment_logs.append({
                "timestamp": datetime.now().isoformat(),
                "step": "健康检查",
                "message": f"服务已启动: http://{host}:{port}"
            })
            task.deployment_logs = json.dumps(deployment_logs, ensure_ascii=False)
            task.deployment_progress = 80
            self.db.commit()

            # 10. 更新最终状态
            task.deploy_status = 3  # 运行中
            task.endpoint_url = f"http://{host}:{port}"
            task.deployment_progress = 100
            task.deployed_at = datetime.now()

            # 更新日志
            deployment_logs.append({
                "timestamp": datetime.now().isoformat(),
                "step": "部署完成",
                "message": f"端点: {task.endpoint_url}"
            })
            task.deployment_logs = json.dumps(deployment_logs, ensure_ascii=False)

            self.db.commit()

            logger.info(f"✅ 部署完成！推理服务运行在: {task.endpoint_url}")

        except Exception as e:
            logger.error(f"❌ 部署失败: {e}", exc_info=True)
            task.deploy_status = 4  # 失败
            task.error_message = str(e)
            self.db.commit()

            # 清理进程
            if task_id in self.running_processes:
                self.stop_deployment(task_id)

            raise

    def _get_model_path(self, model_id: int) -> str:
        """获取模型路径"""
        model_record = self.db.query(ModelInfo).filter(
            ModelInfo.id == model_id
        ).first()

        if not model_record:
            logger.warning(f"Model {model_id} not found, using default path")
            return "./models/default"

        # 优先使用训练后的模型路径
        if hasattr(model_record, 'model_path') and model_record.model_path:
            model_path = model_record.model_path
        else:
            # 使用模型名称
            model_path = f"./models/{model_record.model_name}"

        # 检查路径是否存在
        if not os.path.exists(model_path):
            logger.warning(f"模型路径不存在: {model_path}，将使用Hugging Face模型")
            return model_record.model_name or "bert-base-chinese"

        logger.info(f"使用模型路径: {model_path}")
        return model_path

    async def _wait_for_service(self, host: str, port: int, max_wait: int = 30):
        """等待服务启动"""
        import asyncio

        for i in range(max_wait):
            try:
                # 尝试连接
                import socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex((host, port))
                sock.close()

                if result == 0:
                    logger.info(f"✅ 服务已就绪: {host}:{port}")
                    return

            except Exception as e:
                pass

            await asyncio.sleep(1)

        raise TimeoutError(f"服务启动超时: {host}:{port}")

    def stop_deployment(self, task_id: int):
        """停止部署"""
        if task_id not in self.running_processes:
            logger.warning(f"部署 {task_id} 没有运行中的进程")
            return

        process = self.running_processes[task_id]

        try:
            # 发送终止信号
            process.send_signal(signal.SIGTERM)

            # 等待进程结束（最多5秒）
            try:
                process.wait(timeout=5)
                logger.info(f"✅ 进程已终止: PID={process.pid}")
            except subprocess.TimeoutExpired:
                # 强制杀死
                process.kill()
                logger.warning(f"⚠️ 强制终止进程: PID={process.pid}")

            # 更新数据库状态
            task = self.db.query(ModelDeployment).filter(
                ModelDeployment.id == task_id
            ).first()

            if task:
                task.deploy_status = 5  # 已停止
                self.db.commit()

        except Exception as e:
            logger.error(f"❌ 停止部署失败: {e}")
        finally:
            del self.running_processes[task_id]

    def get_deployment_status(self, task_id: int) -> Dict:
        """获取部署状态"""
        if task_id not in self.running_processes:
            return {
                "running": False,
                "status": "not_running"
            }

        process = self.running_processes[task_id]

        # 检查进程是否还在运行
        poll_result = process.poll()

        if poll_result is None:
            return {
                "running": True,
                "pid": process.pid,
                "status": "running"
            }
        else:
            return {
                "running": False,
                "pid": process.pid,
                "exit_code": poll_result,
                "status": "terminated"
            }
