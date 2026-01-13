"""
数据集管理API
"""
import logging
import os
import hashlib
import shutil
import csv
import json
from pathlib import Path
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/datasets", tags=["数据集管理"])

# 文件上传配置
UPLOAD_DIR = Path(__file__).parent.parent.parent.parent / "uploads" / "datasets"
ALLOWED_EXTENSIONS = {".csv", ".json", ".jsonl", ".txt", ".parquet", ".pq"}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB
PREVIEW_ROWS = 100  # 预览行数


@router.get("")
async def list_datasets(
    dataset_type: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取数据集列表"""
    try:
        from app.models.dataset import Dataset
        from sqlalchemy import and_

        query = db.query(Dataset).filter(Dataset.is_deleted == 0)

        if dataset_type:
            query = query.filter(Dataset.dataset_type == dataset_type)

        total = query.count()
        offset = (page - 1) * page_size
        items = query.order_by(Dataset.created_at.desc()).offset(offset).limit(page_size).all()

        # 转换为字典
        items_dict = []
        for item in items:
            items_dict.append({
                "id": item.id,
                "dataset_name": item.dataset_name,
                "dataset_type": item.dataset_type,
                "version": item.version,
                "data_size": item.data_size,
                "file_path": item.file_path,
                "file_hash": item.file_hash,
                "file_size": item.file_size,
                "description": item.description,
                "tags": item.tags,
                "is_public": item.is_public,
                "is_active": item.is_active,
                "created_at": item.created_at.isoformat() if item.created_at else None,
                "updated_at": item.updated_at.isoformat() if item.updated_at else None,
            })

        return {
            "items": items_dict,
            "total": total,
            "page": page,
            "page_size": page_size
        }

    except Exception as e:
        logger.error(f"查询数据集列表失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


@router.post("")
async def create_dataset(
    data: dict,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """创建数据集"""
    try:
        from app.models.dataset import Dataset

        dataset = Dataset(
            dataset_name=data.get('dataset_name'),
            dataset_type=data.get('dataset_type'),
            data_size=data.get('data_size'),
            file_path=data.get('file_path'),
            description=data.get('description'),
            tags=data.get('tags'),
            is_public=data.get('is_public', 0),
            is_active=data.get('is_active', 1),
            created_by=1,
            updated_by=1
        )

        db.add(dataset)
        db.commit()
        db.refresh(dataset)

        logger.info(f"数据集创建成功: {dataset.dataset_name}")
        return dataset

    except Exception as e:
        logger.error(f"创建数据集失败: {e}")
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="创建失败")


@router.get("/{dataset_id}")
async def get_dataset(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取数据集详情"""
    try:
        from app.models.dataset import Dataset
        from sqlalchemy import and_

        dataset = db.query(Dataset).filter(
            and_(
                Dataset.id == dataset_id,
                Dataset.is_deleted == 0
            )
        ).first()

        if not dataset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据集不存在")

        return dataset

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询数据集详情失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


@router.delete("/{dataset_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dataset(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """删除数据集"""
    try:
        from app.models.dataset import Dataset

        dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
        if not dataset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据集不存在")

        dataset.is_deleted = 1
        dataset.updated_by = 1
        db.commit()

        logger.info(f"数据集已删除: {dataset.dataset_name}")
        return None

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除数据集失败: {e}")
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="删除失败")


def validate_dataset_extension(filename: str) -> bool:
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


def preview_csv(file_path: Path, rows: int = PREVIEW_ROWS) -> dict:
    """预览CSV文件"""
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i >= rows:
                break
            data.append(dict(row))
    return {
        "format": "csv",
        "headers": list(data[0].keys()) if data else [],
        "rows": data,
        "total_preview_rows": len(data)
    }


def preview_json(file_path: Path, rows: int = PREVIEW_ROWS) -> dict:
    """预览JSON文件"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 如果是列表，取前N条
    if isinstance(data, list):
        preview_data = data[:rows]
        return {
            "format": "json",
            "type": "array",
            "rows": preview_data,
            "total_preview_rows": len(preview_data)
        }
    # 如果是字典，直接返回
    else:
        return {
            "format": "json",
            "type": "object",
            "data": data
        }


def preview_txt(file_path: Path, rows: int = PREVIEW_ROWS) -> dict:
    """预览TXT文件"""
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    preview_lines = lines[:rows]
    return {
        "format": "txt",
        "rows": [line.strip() for line in preview_lines],
        "total_preview_rows": len(preview_lines)
    }


def preview_parquet(file_path: Path, rows: int = PREVIEW_ROWS) -> dict:
    """预览Parquet文件"""
    try:
        import pandas as pd
        df = pd.read_parquet(file_path)

        # 获取前N行数据
        preview_df = df.head(rows)

        # 转换为字典列表
        data = preview_df.to_dict('records')

        return {
            "format": "parquet",
            "headers": list(df.columns.tolist()),
            "rows": data,
            "total_preview_rows": len(data),
            "shape": df.shape
        }
    except ImportError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="缺少pandas或pyarrow库，请安装: pip install pandas pyarrow"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"读取Parquet文件失败: {str(e)}"
        )


@router.post("/{dataset_id}/upload")
async def upload_dataset_file(
    dataset_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    上传数据集文件

    需要权限：dataset:write
    支持格式：.csv, .json, .jsonl, .txt, .parquet, .pq
    文件大小限制：最大500MB
    自动递增版本号
    """
    try:
        logger.info(f"用户 {current_user.id if hasattr(current_user, 'id') else 1} 上传数据集文件: dataset_id={dataset_id}, filename={file.filename}")

        # 验证文件扩展名
        if not file.filename or not validate_dataset_extension(file.filename):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"不支持的文件格式。支持的格式: {', '.join(ALLOWED_EXTENSIONS)}"
            )

        # 确保上传目录存在
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

        # 检查数据集是否存在
        from app.models.dataset import Dataset
        dataset = db.query(Dataset).filter(
            Dataset.id == dataset_id,
            Dataset.is_deleted == 0
        ).first()

        if not dataset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据集不存在")

        # 递增版本号
        old_version = dataset.version
        new_version = old_version + 1

        # 保存文件
        file_ext = Path(file.filename).suffix
        new_filename = f"{dataset_id}_v{new_version}{file_ext}"
        file_path = UPLOAD_DIR / new_filename
        temp_path = UPLOAD_DIR / f"temp_{new_filename}"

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

            # 如果已存在文件，保留为历史版本
            if dataset.file_path and Path(dataset.file_path).exists():
                old_file = Path(dataset.file_path)
                # 旧文件已经包含版本号，不需要重命名
                logger.info(f"保留旧版本文件: {old_file}")

            # 移动到最终位置
            shutil.move(str(temp_path), str(file_path))

            # 计算数据量(行数)
            data_size = None
            try:
                if file_ext == '.csv':
                    with open(file_path, 'r', encoding='utf-8') as f:
                        # 减去表头行
                        data_size = sum(1 for _ in f) - 1
                elif file_ext == '.json' or file_ext == '.jsonl':
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if isinstance(data, list):
                            data_size = len(data)
                        else:
                            data_size = 1
                elif file_ext == '.txt':
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data_size = len(f.readlines())
                elif file_ext in ['.parquet', '.pq']:
                    import pandas as pd
                    df = pd.read_parquet(file_path)
                    data_size = len(df)
            except Exception as e:
                logger.warning(f"计算数据量失败: {e}")

            # 更新数据集信息
            dataset.file_path = str(file_path)
            dataset.file_hash = file_hash
            dataset.file_size = file_size
            dataset.version = new_version
            if data_size is not None:
                dataset.data_size = data_size
            dataset.updated_by = current_user.id if hasattr(current_user, 'id') else 1
            db.commit()
            db.refresh(dataset)

            logger.info(f"数据集文件上传成功: dataset_id={dataset_id}, version={new_version}, file_size={file_size}")
            return {
                "id": dataset.id,
                "dataset_name": dataset.dataset_name,
                "version": dataset.version,
                "file_path": dataset.file_path,
                "file_size": file_size,
                "message": "文件上传成功，版本号已更新"
            }

        except Exception as e:
            # 清理临时文件
            if temp_path.exists():
                temp_path.unlink()
            raise e

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"上传数据集文件异常: dataset_id={dataset_id}, error={e}")
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="文件上传失败")


@router.get("/{dataset_id}/download")
async def download_dataset_file(
    dataset_id: int,
    version: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    下载数据集文件

    需要权限：dataset:read
    可选参数：version（指定版本号，不指定则下载最新版本）
    """
    try:
        logger.info(f"用户 {current_user.id if hasattr(current_user, 'id') else 1} 下载数据集文件: dataset_id={dataset_id}")

        from app.models.dataset import Dataset

        # 如果指定版本号，查询特定版本
        if version:
            dataset = db.query(Dataset).filter(
                Dataset.id == dataset_id,
                Dataset.version == version,
                Dataset.is_deleted == 0
            ).first()
        else:
            dataset = db.query(Dataset).filter(
                Dataset.id == dataset_id,
                Dataset.is_deleted == 0
            ).first()

        if not dataset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据集不存在")

        if not dataset.file_path:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据集文件不存在")

        file_path = Path(dataset.file_path)
        if not file_path.exists():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件未找到")

        # 生成下载文件名
        filename = f"{dataset.dataset_name}_v{dataset.version}{file_path.suffix}"

        logger.info(f"数据集文件下载成功: dataset_id={dataset_id}, version={dataset.version}")
        return FileResponse(
            path=str(file_path),
            filename=filename,
            media_type='application/octet-stream'
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"下载数据集文件异常: dataset_id={dataset_id}, error={e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="文件下载失败")


@router.get("/{dataset_id}/preview")
async def preview_dataset_file(
    dataset_id: int,
    rows: int = PREVIEW_ROWS,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    预览数据集文件内容

    需要权限：dataset:read
    返回前100行数据（默认）
    """
    try:
        from app.models.dataset import Dataset

        dataset = db.query(Dataset).filter(
            Dataset.id == dataset_id,
            Dataset.is_deleted == 0
        ).first()

        if not dataset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据集不存在")

        if not dataset.file_path:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据集文件不存在")

        file_path = Path(dataset.file_path)
        if not file_path.exists():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件未找到")

        file_ext = file_path.suffix.lower()

        # 根据文件类型进行预览
        try:
            if file_ext == '.csv':
                preview_data = preview_csv(file_path, rows)
            elif file_ext == '.json' or file_ext == '.jsonl':
                preview_data = preview_json(file_path, rows)
            elif file_ext == '.txt':
                preview_data = preview_txt(file_path, rows)
            elif file_ext in ['.parquet', '.pq']:
                preview_data = preview_parquet(file_path, rows)
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"不支持的文件格式: {file_ext}"
                )

            # 添加元数据
            preview_data['dataset_id'] = dataset_id
            preview_data['dataset_name'] = dataset.dataset_name
            preview_data['version'] = dataset.version
            preview_data['file_size'] = dataset.file_size
            preview_data['file_format'] = file_ext

            logger.info(f"数据集文件预览成功: dataset_id={dataset_id}, format={file_ext}")
            return preview_data

        except Exception as e:
            logger.error(f"预览文件内容失败: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"预览文件失败: {str(e)}"
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"预览数据集文件异常: dataset_id={dataset_id}, error={e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="预览失败")


@router.get("/{dataset_id}/versions")
async def get_dataset_versions(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    获取数据集的所有版本

    需要权限：dataset:read
    """
    try:
        from app.models.dataset import Dataset
        from sqlalchemy import and_

        # 获取数据集名称
        base_dataset = db.query(Dataset).filter(
            and_(
                Dataset.id == dataset_id,
                Dataset.is_deleted == 0
            )
        ).first()

        if not base_dataset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据集不存在")

        # 查询所有版本
        versions = db.query(Dataset).filter(
            and_(
                Dataset.dataset_name == base_dataset.dataset_name,
                Dataset.is_deleted == 0
            )
        ).order_by(Dataset.version.desc()).all()

        return {
            "dataset_id": dataset_id,
            "dataset_name": base_dataset.dataset_name,
            "total_versions": len(versions),
            "versions": [
                {
                    "id": v.id,
                    "version": v.version,
                    "file_path": v.file_path,
                    "file_size": v.file_size,
                    "created_at": v.created_at.isoformat() if v.created_at else None
                }
                for v in versions
            ]
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询数据集版本失败: dataset_id={dataset_id}, error={e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")
