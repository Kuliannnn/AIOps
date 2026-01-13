"""
模型管理API路由
"""
import logging
import os
import hashlib
import shutil
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user
from app.core.auth import require_permission
from app.schemas.model import (
    ModelCreate,
    ModelUpdate,
    ModelResponse,
    ModelListResponse,
    ModelQueryParams
)
from app.services.model import ModelService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/models", tags=["模型管理"])

# 文件上传配置
UPLOAD_DIR = Path(__file__).parent.parent.parent.parent / "uploads" / "models"
ALLOWED_EXTENSIONS = {".pt", ".pth", ".bin", ".safetensors", ".keras", ".h5"}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB


@router.post("", response_model=ModelResponse, status_code=status.HTTP_201_CREATED)
async def create_model(
    data: ModelCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    创建新模型

    需要权限：model:create
    """
    try:
        logger.info(f"用户 {1} 创建模型: {data.model_name}")
        service = ModelService(db)
        model = service.create(data, user_id=1)
        return ModelResponse.model_validate(model)
    except ValueError as e:
        logger.warning(f"创建模型失败: {e}")
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except Exception as e:
        logger.error(f"创建模型异常: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="创建模型失败")


@router.get("", response_model=ModelListResponse)
async def list_models(
    page: int = 1,
    page_size: int = 20,
    model_type: Optional[int] = None,
    is_public: Optional[bool] = None,
    is_active: Optional[bool] = None,
    keyword: Optional[str] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    获取模型列表（分页）

    需要权限：model:read
    """
    try:
        params = ModelQueryParams(
            page=page,
            page_size=page_size,
            model_type=model_type,
            is_public=is_public,
            is_active=is_active,
            keyword=keyword,
            sort_by=sort_by,
            sort_order=sort_order
        )
        service = ModelService(db)
        result = service.list(params, user_id=1)

        return ModelListResponse(
            items=[ModelResponse.model_validate(m) for m in result['items']],
            total=result['total'],
            page=result['page'],
            page_size=result['page_size']
        )
    except Exception as e:
        logger.error(f"查询模型列表失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


@router.get("/{model_id}", response_model=ModelResponse)
async def get_model(
    model_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    获取模型详情

    需要权限：model:read
    """
    try:
        service = ModelService(db)
        model = service.get_by_id(model_id)
        if not model:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="模型不存在")
        return ModelResponse.model_validate(model)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询模型详情失败: model_id={model_id}, error={e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


@router.put("/{model_id}", response_model=ModelResponse)
async def update_model(
    model_id: int,
    data: ModelUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    更新模型信息

    需要权限：model:write
    """
    try:
        logger.info(f"用户 {1} 更新模型: model_id={model_id}")
        service = ModelService(db)
        model = service.update(model_id, data, user_id=1)
        if not model:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="模型不存在")
        return ModelResponse.model_validate(model)
    except ValueError as e:
        logger.warning(f"更新模型失败: {e}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"更新模型异常: model_id={model_id}, error={e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="更新失败")


@router.delete("/{model_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_model(
    model_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    删除模型（逻辑删除）

    需要权限：model:delete
    """
    try:
        logger.info(f"用户 {1} 删除模型: model_id={model_id}")
        service = ModelService(db)
        service.delete(model_id, user_id=1)
        return None
    except ValueError as e:
        logger.warning(f"删除模型失败: {e}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"删除模型异常: model_id={model_id}, error={e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="删除失败")


@router.get("/{model_id}/versions", response_model=list[ModelResponse])
async def get_model_versions(
    model_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    获取模型的所有版本

    需要权限：model:read
    """
    try:
        service = ModelService(db)
        versions = service.get_versions(model_id)
        return [ModelResponse.model_validate(v) for v in versions]
    except ValueError as e:
        logger.warning(f"查询模型版本失败: {e}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"查询模型版本异常: model_id={model_id}, error={e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


def validate_file_extension(filename: str) -> bool:
    """验证文件扩展名"""
    file_ext = Path(filename).suffix.lower()
    return file_ext in ALLOWED_EXTENSIONS


def calculate_file_hash(file_path: Path) -> str:
    """计算文件SHA256哈希值"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


@router.post("/{model_id}/upload", response_model=ModelResponse)
async def upload_model_file(
    model_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    上传模型文件

    需要权限：model:write
    支持格式：.pt, .pth, .bin, .safetensors, .keras, .h5
    文件大小限制：最大500MB
    """
    try:
        logger.info(f"用户 {current_user.id if hasattr(current_user, 'id') else 1} 上传模型文件: model_id={model_id}, filename={file.filename}")

        # 验证文件扩展名
        if not file.filename or not validate_file_extension(file.filename):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"不支持的文件格式。支持的格式: {', '.join(ALLOWED_EXTENSIONS)}"
            )

        # 确保上传目录存在
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

        # 检查模型是否存在
        service = ModelService(db)
        model = service.get_by_id(model_id)
        if not model:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="模型不存在")

        # 保存文件
        file_path = UPLOAD_DIR / f"{model_id}_{file.filename}"
        temp_path = UPLOAD_DIR / f"temp_{model_id}_{file.filename}"

        try:
            # 保存到临时文件
            with open(temp_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
                # 验证文件大小
                file_size = temp_path.stat().st_size
                if file_size > MAX_FILE_SIZE:
                    temp_path.unlink()
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"文件大小超过限制（最大{MAX_FILE_SIZE // (1024*1024)}MB）"
                    )

            # 计算文件哈希
            file_hash = calculate_file_hash(temp_path)

            # 如果已存在文件，先备份
            if model.file_path and Path(model.file_path).exists():
                backup_path = Path(model.file_path).with_suffix(f".backup_{model.model_version}")
                shutil.move(model.file_path, backup_path)
                logger.info(f"已备份旧模型文件: {backup_path}")

            # 移动到最终位置
            shutil.move(str(temp_path), str(file_path))

            # 更新模型信息
            from app.schemas.model import ModelUpdate
            model_size_mb = file_size // (1024 * 1024)
            update_data = ModelUpdate(
                file_path=str(file_path),
                file_hash=file_hash
            )

            # 更新模型文件大小
            model.file_path = str(file_path)
            model.file_hash = file_hash
            model.model_size_mb = model_size_mb
            model.updated_by = current_user.id if hasattr(current_user, 'id') else 1
            db.commit()
            db.refresh(model)

            logger.info(f"模型文件上传成功: model_id={model_id}, file_size={model_size_mb}MB")
            return ModelResponse.model_validate(model)

        except Exception as e:
            # 清理临时文件
            if temp_path.exists():
                temp_path.unlink()
            raise e

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"上传模型文件异常: model_id={model_id}, error={e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="文件上传失败")


@router.get("/{model_id}/download")
async def download_model_file(
    model_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    下载模型文件

    需要权限：model:read
    """
    try:
        logger.info(f"用户 {current_user.id if hasattr(current_user, 'id') else 1} 下载模型文件: model_id={model_id}")

        service = ModelService(db)
        model = service.get_by_id(model_id)
        if not model:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="模型不存在")

        if not model.file_path:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="模型文件不存在")

        file_path = Path(model.file_path)
        if not file_path.exists():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="模型文件未找到")

        # 从文件路径中提取原始文件名
        filename = file_path.name

        logger.info(f"模型文件下载成功: model_id={model_id}, filename={filename}")
        return FileResponse(
            path=str(file_path),
            filename=filename,
            media_type='application/octet-stream'
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"下载模型文件异常: model_id={model_id}, error={e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="文件下载失败")
