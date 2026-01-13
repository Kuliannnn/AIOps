"""
手动评估API路由
提供手动标注和审核的RESTful API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

from app.core.database import get_db
from app.services.manual_evaluation_service import ManualEvaluationService
from app.core.auth import get_current_user
from app.models.user import User

router = APIRouter()


# ==================== Pydantic 模型 ====================

class ManualTaskCreate(BaseModel):
    """创建手动评估任务请求"""
    evaluation_task_id: int
    sample_size: int = 100
    sampling_method: str = "random"  # random, stratified, uncertain
    assignee_id: Optional[int] = None
    due_date: Optional[datetime] = None
    notes: Optional[str] = None


class ManualTaskUpdate(BaseModel):
    """更新手动评估任务请求"""
    status: int  # 0-pending, 1-in_progress, 2-completed, 3-cancelled


class AnnotationSubmit(BaseModel):
    """提交标注请求"""
    task_id: int
    text: str
    pred_label: str
    true_label: str
    model_confidence: Optional[float] = None
    is_correct: Optional[int] = None  # 1-正确, 0-错误, -1-未标注
    confidence_score: Optional[int] = None  # 1-低, 2-中, 3-高
    notes: Optional[str] = None


class GuidelineCreate(BaseModel):
    """创建标注指南请求"""
    name: str
    description: str
    labels: List[dict]
    guidelines: Optional[str] = None
    examples: Optional[List[dict]] = None


# ==================== 手动评估任务API ====================

@router.post("/tasks")
async def create_manual_task(
    data: ManualTaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    创建手动评估任务

    - **evaluation_task_id**: 关联的评估任务ID
    - **sample_size**: 需要标注的样本数量
    - **sampling_method**: 采样方法 (random/stratified/uncertain)
    - **assignee_id**: 分配给的用户ID
    - **due_date**: 截止日期
    - **notes**: 备注说明
    """
    service = ManualEvaluationService(db)

    try:
        task = service.create_task(
            evaluation_task_id=data.evaluation_task_id,
            sample_size=data.sample_size,
            sampling_method=data.sampling_method,
            assignee_id=data.assignee_id,
            due_date=data.due_date,
            notes=data.notes
        )

        return {
            "code": 200,
            "message": "手动评估任务创建成功",
            "data": {
                "id": task.id,
                "evaluation_task_id": task.evaluation_task_id,
                "sample_size": task.sample_size,
                "status": task.status,
                "created_at": task.created_at
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/tasks/{task_id}")
async def get_manual_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取手动评估任务详情"""
    service = ManualEvaluationService(db)
    task = service.get_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="手动评估任务不存在")

    # 计算进度
    progress = {
        "annotated": task.annotated_count,
        "total": task.sample_size,
        "percentage": task.annotated_count / task.sample_size * 100 if task.sample_size > 0 else 0
    }

    # 计算指标
    metrics = service.compute_manual_metrics(task_id)

    return {
        "code": 200,
        "data": {
            "id": task.id,
            "evaluation_task_id": task.evaluation_task_id,
            "status": task.status,
            "sample_size": task.sample_size,
            "annotated_count": task.annotated_count,
            "sampling_method": task.sampling_method,
            "assignee_id": task.assignee_id,
            "due_date": task.due_date,
            "created_at": task.created_at,
            "started_at": task.started_at,
            "completed_at": task.completed_at,
            "notes": task.notes,
            "progress": progress,
            "metrics": metrics
        }
    }


@router.get("/tasks")
async def list_manual_tasks(
    status: Optional[int] = None,
    assignee_id: Optional[int] = None,
    evaluation_task_id: Optional[int] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """查询手动评估任务列表"""
    service = ManualEvaluationService(db)

    result = service.list_tasks(
        status=status,
        assignee_id=assignee_id,
        evaluation_task_id=evaluation_task_id,
        skip=skip,
        limit=limit
    )

    return {
        "code": 200,
        "data": {
            "items": result["items"],
            "total": result["total"],
            "skip": result["skip"],
            "limit": result["limit"]
        }
    }


@router.put("/tasks/{task_id}")
async def update_manual_task(
    task_id: int,
    data: ManualTaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新手动评估任务状态"""
    service = ManualEvaluationService(db)

    try:
        task = service.update_task_status(task_id, data.status)

        return {
            "code": 200,
            "message": "任务状态更新成功",
            "data": {
                "id": task.id,
                "status": task.status,
                "updated_at": datetime.now()
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/tasks/{task_id}")
async def delete_manual_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除手动评估任务"""
    service = ManualEvaluationService(db)
    success = service.delete_task(task_id)

    if not success:
        raise HTTPException(status_code=404, detail="手动评估任务不存在")

    return {
        "code": 200,
        "message": "手动评估任务删除成功"
    }


# ==================== 样本采样API ====================

@router.get("/tasks/{task_id}/samples")
async def get_samples(
    task_id: int,
    n: int = Query(20, ge=1, le=100),
    method: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取待标注样本

    - **task_id**: 手动评估任务ID
    - **n**: 采样数量
    - **method**: 采样方法（可选，覆盖任务默认方法）
    """
    service = ManualEvaluationService(db)

    try:
        samples = service.sample_for_annotation(task_id, n, method)

        return {
            "code": 200,
            "data": {
                "task_id": task_id,
                "samples": samples,
                "count": len(samples)
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ==================== 标注提交API ====================

@router.post("/annotations")
async def submit_annotation(
    data: AnnotationSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    提交标注结果

    - **task_id**: 手动评估任务ID
    - **text**: 原文文本
    - **pred_label**: 预测标签
    - **true_label**: 真实标签
    - **model_confidence**: 模型置信度
    - **is_correct**: 预测是否正确 (1/0/-1)
    - **confidence_score**: 标注者置信度 (1/2/3)
    - **notes**: 备注
    """
    service = ManualEvaluationService(db)

    try:
        annotation = service.submit_annotation(
            task_id=data.task_id,
            text=data.text,
            pred_label=data.pred_label,
            true_label=data.true_label,
            model_confidence=data.model_confidence,
            is_correct=data.is_correct,
            confidence_score=data.confidence_score,
            notes=data.notes,
            annotator_id=current_user.id
        )

        return {
            "code": 200,
            "message": "标注提交成功",
            "data": {
                "id": annotation.id,
                "task_id": annotation.task_id,
                "text": annotation.text,
                "true_label": annotation.true_label,
                "pred_label": annotation.pred_label,
                "annotated_at": annotation.annotated_at
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/tasks/{task_id}/annotations")
async def get_annotations(
    task_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取标注记录列表"""
    service = ManualEvaluationService(db)

    result = service.get_annotations(task_id, skip, limit)

    return {
        "code": 200,
        "data": {
            "items": result["items"],
            "total": result["total"],
            "skip": result["skip"],
            "limit": result["limit"]
        }
    }


# ==================== 标注指南API ====================

@router.post("/guidelines")
async def create_guideline(
    data: GuidelineCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建标注指南"""
    service = ManualEvaluationService(db)

    guideline = service.create_guideline(
        name=data.name,
        description=data.description,
        labels=data.labels,
        guidelines=data.guidelines,
        examples=data.examples,
        created_by=current_user.id
    )

    return {
        "code": 200,
        "message": "标注指南创建成功",
        "data": {
            "id": guideline.id,
            "name": guideline.name,
            "version": guideline.version,
            "created_at": guideline.created_at
        }
    }


@router.get("/guidelines/active")
async def get_active_guideline(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取当前激活的标注指南"""
    service = ManualEvaluationService(db)
    guideline = service.get_active_guideline()

    if not guideline:
        raise HTTPException(status_code=404, detail="未找到激活的标注指南")

    return {
        "code": 200,
        "data": guideline
    }


@router.get("/guidelines")
async def list_guidelines(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """查询标注指南列表"""
    service = ManualEvaluationService(db)
    result = service.list_guidelines(skip, limit)

    return {
        "code": 200,
        "data": {
            "items": result["items"],
            "total": result["total"],
            "skip": result["skip"],
            "limit": result["limit"]
        }
    }


# ==================== 指标计算API ====================

@router.get("/tasks/{task_id}/metrics")
async def get_manual_metrics(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取手动评估指标

    计算人工标注与模型预测的对比指标
    """
    service = ManualEvaluationService(db)

    # 验证任务是否存在
    task = service.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="手动评估任务不存在")

    # 计算指标
    metrics = service.compute_manual_metrics(task_id)

    return {
        "code": 200,
        "data": {
            "task_id": task_id,
            "metrics": metrics,
            "computed_at": datetime.now()
        }
    }
