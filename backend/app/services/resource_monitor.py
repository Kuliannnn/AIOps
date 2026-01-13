"""
资源监控服务
"""
import psutil
import platform
from datetime import datetime
from typing import Dict, List
from sqlalchemy.orm import Session

from app.models.resource_node import ResourceNode, ResourceUsageHistory
from app.core.database import get_db


class ResourceMonitorService:
    """资源监控服务"""

    @staticmethod
    def get_system_info() -> Dict:
        """
        获取系统信息

        Returns:
            系统信息字典
        """
        try:
            cpu_count = psutil.cpu_count()
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')

            # 获取CPU使用率（需要采样间隔）
            cpu_percent = psutil.cpu_percent(interval=0.1)

            # 获取系统负载
            load1, load5, load15 = psutil.getloadavg() if hasattr(psutil, 'getloadavg') else (0, 0, 0)

            return {
                "hostname": platform.node(),
                "platform": platform.platform(),
                "cpu_count": cpu_count,
                "cpu_percent": cpu_percent,
                "memory_total": memory.total,
                "memory_used": memory.used,
                "memory_percent": memory.percent,
                "disk_total": disk.total,
                "disk_used": disk.used,
                "disk_percent": disk.percent,
                "load_average_1min": load1,
                "load_average_5min": load5,
                "load_average_15min": load15,
                "boot_time": datetime.fromtimestamp(psutil.boot_time()),
                "timestamp": datetime.now()
            }
        except Exception as e:
            print(f"获取系统信息失败: {e}")
            return {}

    @staticmethod
    def get_process_info() -> List[Dict]:
        """
        获取进程信息

        Returns:
            进程信息列表
        """
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
                try:
                    processes.append({
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'cpu_percent': proc.info['cpu_percent'],
                        'memory_percent': proc.info['memory_percent'],
                        'status': proc.info['status']
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            # 按CPU使用率排序，取前10
            processes.sort(key=lambda x: x['cpu_percent'] or 0, reverse=True)
            return processes[:10]
        except Exception as e:
            print(f"获取进程信息失败: {e}")
            return []

    @staticmethod
    def update_node_status(node_id: int, db: Session) -> bool:
        """
        更新节点状态

        Args:
            node_id: 节点ID
            db: 数据库会话

        Returns:
            是否更新成功
        """
        try:
            # 获取节点
            node = db.query(ResourceNode).filter(ResourceNode.id == node_id).first()
            if not node:
                return False

            # 获取系统信息
            system_info = ResourceMonitorService.get_system_info()

            # 更新节点状态
            node.cpu_used = system_info.get('cpu_count', 0)
            node.cpu_usage_percent = system_info.get('cpu_percent', 0)
            node.memory_used = round(system_info.get('memory_used', 0) / (1024**3), 2)
            node.memory_usage_percent = system_info.get('memory_percent', 0)
            node.disk_used = round(system_info.get('disk_used', 0) / (1024**3), 2)
            node.disk_usage_percent = system_info.get('disk_percent', 0)
            node.load_average = system_info.get('load_average_1min', 0)
            node.last_heartbeat_at = datetime.now()

            db.commit()

            # 触发告警检测
            try:
                from app.services.alert_service import AlertService

                metrics = {
                    'cpu_usage_percent': node.cpu_usage_percent or 0,
                    'memory_usage_percent': node.memory_usage_percent or 0,
                    'disk_usage_percent': node.disk_usage_percent or 0
                }

                AlertService.check_and_trigger_alerts(db, node_id, metrics)
            except Exception as alert_error:
                print(f"告警检测失败: {alert_error}")

            return True

        except Exception as e:
            print(f"更新节点状态失败: {e}")
            db.rollback()
            return False

    @staticmethod
    def record_usage_history(node_id: int, db: Session, task_stats: Dict = None) -> bool:
        """
        记录资源使用历史

        Args:
            node_id: 节点ID
            db: 数据库会话
            task_stats: 任务统计信息

        Returns:
            是否记录成功
        """
        try:
            # 获取系统信息
            system_info = ResourceMonitorService.get_system_info()

            # 创建历史记录
            history = ResourceUsageHistory(
                node_id=node_id,
                cpu_usage_percent=system_info.get('cpu_percent', 0),
                memory_usage_percent=system_info.get('memory_percent', 0),
                disk_usage_percent=system_info.get('disk_percent', 0),
                load_average=system_info.get('load_average_1min', 0),
                running_tasks=task_stats.get('running', 0) if task_stats else 0,
                pending_tasks=task_stats.get('pending', 0) if task_stats else 0,
                completed_tasks=task_stats.get('completed', 0) if task_stats else 0
            )

            db.add(history)
            db.commit()
            return True

        except Exception as e:
            print(f"记录使用历史失败: {e}")
            db.rollback()
            return False

    @staticmethod
    def get_node_summary(node_id: int, db: Session) -> Dict:
        """
        获取节点摘要信息

        Args:
            node_id: 节点ID
            db: 数据库会话

        Returns:
            节点摘要
        """
        try:
            node = db.query(ResourceNode).filter(ResourceNode.id == node_id).first()
            if not node:
                return {}

            # 获取最近的24小时使用历史
            from datetime import timedelta
            since = datetime.now() - timedelta(hours=24)

            history = db.query(ResourceUsageHistory).filter(
                ResourceUsageHistory.node_id == node_id,
                ResourceUsageHistory.recorded_at >= since
            ).order_by(ResourceUsageHistory.recorded_at.desc()).limit(100).all()

            # 计算平均值
            if history:
                avg_cpu = sum(h.cpu_usage_percent or 0 for h in history) / len(history)
                avg_memory = sum(h.memory_usage_percent or 0 for h in history) / len(history)
                avg_load = sum(h.load_average or 0 for h in history) / len(history)
            else:
                avg_cpu = avg_memory = avg_load = 0

            return {
                "node": node.to_dict(),
                "statistics": {
                    "avg_cpu_usage_24h": round(avg_cpu, 2),
                    "avg_memory_usage_24h": round(avg_memory, 2),
                    "avg_load_average_24h": round(avg_load, 2),
                    "history_points": len(history)
                }
            }

        except Exception as e:
            print(f"获取节点摘要失败: {e}")
            return {}

    @staticmethod
    def check_quota_exceeded(user_id: int, db: Session) -> Dict:
        """
        检查用户配额是否超限

        Args:
            user_id: 用户ID
            db: 数据库会话

        Returns:
            配额检查结果
        """
        from app.models.resource_node import ResourceQuota

        quota = db.query(ResourceQuota).filter(ResourceQuota.user_id == user_id).first()
        if not quota:
            return {"exceeded": False, "warnings": [], "quota": None}

        exceeded = False
        warnings = []

        # 检查CPU配额
        if quota.used_cpu_hours >= quota.max_cpu_hours:
            exceeded = True
            warnings.append("CPU配额已用尽")
        elif quota.used_cpu_hours / quota.max_cpu_hours > 0.9:
            warnings.append("CPU配额使用超过90%")

        # 检查内存配额
        if quota.used_memory_gb >= quota.max_memory_gb:
            exceeded = True
            warnings.append("内存配额已用尽")
        elif quota.used_memory_gb / quota.max_memory_gb > 0.9:
            warnings.append("内存配额使用超过90%")

        # 检查GPU配额
        if quota.used_gpu_hours >= quota.max_gpu_hours:
            exceeded = True
            warnings.append("GPU配额已用尽")
        elif quota.used_gpu_hours / quota.max_gpu_hours > 0.9:
            warnings.append("GPU配额使用超过90%")

        # 检查并发任务数
        if quota.running_tasks_count >= quota.max_concurrent_tasks:
            exceeded = True
            warnings.append(f"并发任务数已达上限（{quota.max_concurrent_tasks}）")

        # 检查存储配额
        if quota.used_storage_gb >= quota.max_storage_gb:
            exceeded = True
            warnings.append("存储配额已用尽")
        elif quota.used_storage_gb / quota.max_storage_gb > 0.9:
            warnings.append("存储配额使用超过90%")

        # 更新超限标志
        if exceeded != bool(quota.quota_exceeded):
            quota.quota_exceeded = 1 if exceeded else 0
            db.commit()

        return {
            "exceeded": exceeded,
            "warnings": warnings,
            "quota": quota.to_dict()
        }
