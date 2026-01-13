"""
部署任务API路由
"""
import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user
from app.schemas.deployment import DeploymentTaskCreate, DeploymentTaskResponse
from app.services.deployment import DeploymentService
from app.services.deployment_executor import deployment_executor

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/deployment", tags=["模型部署"])


@router.post("", response_model=DeploymentTaskResponse, status_code=status.HTTP_201_CREATED)
async def create_deployment_task(
    data: DeploymentTaskCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """创建部署任务"""
    try:
        service = DeploymentService(db)
        task = service.create(data, user_id=1)
        return DeploymentTaskResponse.model_validate(task)
    except Exception as e:
        logger.error(f"创建部署任务失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="创建失败")


@router.get("")
async def list_deployment_tasks(
    status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取部署任务列表"""
    try:
        service = DeploymentService(db)
        result = service.list(status=status, page=page, page_size=page_size)
        return result
    except Exception as e:
        logger.error(f"查询部署任务列表失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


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
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="部署任务不存在")
        return task
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询部署任务详情失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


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

        # 启动后台部署任务
        background_tasks.add_task(deployment_executor.execute_deployment, task_id)

        return task
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"启动部署失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="启动失败")


@router.post("/{task_id}/stop")
async def stop_deployment(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """停止部署"""
    try:
        # 停止执行器
        deployment_executor.stop_task(task_id)

        service = DeploymentService(db)
        task = service.stop_deployment(task_id, user_id=1)
        return task
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"停止部署失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="停止失败")


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"删除部署任务失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="删除失败")
