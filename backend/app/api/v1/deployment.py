"""
部署任务API路由
"""
import logging
import os
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status as http_status, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user
from app.schemas.deployment import DeploymentCreate, DeploymentResponse
from app.services.deployment import DeploymentService
from app.services.deployment_executor import deployment_executor

logger = logging.getLogger(__name__)

# MPS真实部署执行器（可选）
USE_MPS_TRAINING = os.getenv("USE_MPS_TRAINING", "false").lower() == "true"
if USE_MPS_TRAINING:
    try:
        from app.services.mps_deployment_executor import MPSDeploymentExecutor
        mps_executor = MPSDeploymentExecutor
        logger.info("✅ MPS真实部署已启用")
    except ImportError as e:
        logger.warning(f"⚠️ MPS部署器导入失败，使用模拟部署: {e}")
        mps_executor = None
else:
    mps_executor = None
    logger.info("ℹ️ 使用模拟部署模式")

router = APIRouter(prefix="/deployment", tags=["模型部署"])


@router.post("", response_model=DeploymentResponse, status_code=http_status.HTTP_201_CREATED)
async def create_deployment_task(
    data: DeploymentCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """创建部署任务"""
    try:
        service = DeploymentService(db)
        task = service.create(data, user_id=1)
        return DeploymentResponse.model_validate(task)
    except Exception as e:
        logger.error(f"创建部署任务失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="创建失败")


@router.get("")
async def list_deployment_tasks(
    deploy_status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取部署任务列表"""
    try:
        service = DeploymentService(db)
        result = service.list(status=deploy_status, page=page, page_size=page_size)
        return result
    except Exception as e:
        logger.error(f"查询部署任务列表失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


@router.get("/{task_id}")
async def get_deployment_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取部署任务详情"""
    try:
        service = DeploymentService(db)
        task = service.get_by_id(task_id)
        if not task:
            raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="部署任务不存在")
        return task
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询部署任务详情失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


@router.post("/{task_id}/start")
async def start_deployment(
    task_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """启动部署"""
    try:
        service = DeploymentService(db)
        task = service.start_deployment(task_id, user_id=1)

        # 选择执行器
        if USE_MPS_TRAINING and mps_executor:
            # 使用MPS真实部署
            executor = mps_executor(db)
            background_tasks.add_task(executor.execute_deployment, task_id)
            logger.info(f"🚀 启动MPS真实部署: {task.deployment_name}")
        else:
            # 使用模拟部署
            background_tasks.add_task(deployment_executor.execute_deployment, task_id)
            logger.info(f"ℹ️ 启动模拟部署: {task.deployment_name}")

        return task
    except ValueError as e:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"启动部署失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="启动失败")


@router.post("/{task_id}/stop")
async def stop_deployment(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """停止部署"""
    try:
        # 选择执行器
        if USE_MPS_TRAINING and mps_executor:
            # 使用MPS部署器停止
            executor = mps_executor(db)
            executor.stop_deployment(task_id)
            logger.info(f"🛑 停止MPS部署: {task_id}")
        else:
            # 使用模拟部署器停止
            deployment_executor.stop_task(task_id)

        service = DeploymentService(db)
        task = service.stop_deployment(task_id, user_id=1)
        return task
    except ValueError as e:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"停止部署失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="停止失败")


@router.delete("/{task_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def delete_deployment_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """删除部署任务"""
    try:
        service = DeploymentService(db)
        service.delete(task_id, user_id=1)
        return None
    except ValueError as e:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"删除部署任务失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="删除失败")


@router.post("/{task_id}/restart")
async def restart_deployment(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """重启部署"""
    try:
        from app.services.deployment_engine import DeploymentEngine

        result = DeploymentEngine.restart_deployment(task_id, db)

        if not result["success"]:
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail=result["message"]
            )

        logger.info(f"🔄 重启部署: {task_id}")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"重启部署失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="重启失败")


@router.post("/{task_id}/scale")
async def scale_deployment(
    task_id: int,
    replica_count: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """扩缩容"""
    try:
        from app.services.deployment_engine import DeploymentEngine

        if replica_count < 0 or replica_count > 10:
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail="副本数必须在0-10之间"
            )

        result = DeploymentEngine.scale_deployment(task_id, replica_count, db)

        if not result["success"]:
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail=result["message"]
            )

        logger.info(f"📊 扩缩容: {task_id} -> {replica_count}副本")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"扩缩容失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="扩缩容失败")


@router.get("/{task_id}/logs")
async def get_deployment_logs(
    task_id: int,
    lines: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取部署日志"""
    try:
        from app.services.deployment_engine import DeploymentEngine

        result = DeploymentEngine.get_deployment_logs(task_id, db, lines)

        if not result["success"]:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail=result["message"]
            )

        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取日志失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="获取日志失败")


@router.post("/{task_id}/generate-token")
async def generate_access_token(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """生成访问凭证"""
    try:
        from app.services.deployment_engine import DeploymentEngine

        result = DeploymentEngine.generate_access_token(task_id, db)

        if not result["success"]:
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail=result["message"]
            )

        logger.info(f"🔑 生成访问凭证: {task_id}")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"生成凭证失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="生成凭证失败")


@router.get("/{task_id}/status")
async def get_deployment_status(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取部署状态"""
    try:
        from app.services.deployment_engine import DeploymentEngine

        status = DeploymentEngine.get_deployment_status(task_id, db)

        if not status:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="部署不存在"
            )

        return status
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取部署状态失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="获取状态失败")
