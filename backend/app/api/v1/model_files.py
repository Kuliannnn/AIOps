"""
模型文件管理API
"""
import os
import logging
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/model-files", tags=["模型文件"])

# 模型文件存储目录
MODEL_FILE_DIR = "model_files"
os.makedirs(MODEL_FILE_DIR, exist_ok=True)


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_model_file(
    model_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """上传模型文件"""
    try:
        # 创建模型目录
        model_dir = os.path.join(MODEL_FILE_DIR, f"model_{model_id}")
        os.makedirs(model_dir, exist_ok=True)

        # 保存文件
        file_path = os.path.join(model_dir, file.filename)
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        logger.info(f"模型文件上传成功: {file_path}")

        return {
            "message": "文件上传成功",
            "file_path": file_path,
            "file_size": len(content)
        }

    except Exception as e:
        logger.error(f"模型文件上传失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="上传失败")


@router.get("/download/{model_id}/{filename}")
async def download_model_file(
    model_id: int,
    filename: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """下载模型文件"""
    try:
        file_path = os.path.join(MODEL_FILE_DIR, f"model_{model_id}", filename)

        if not os.path.exists(file_path):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件不存在")

        return FileResponse(
            path=file_path,
            filename=filename,
            media_type='application/octet-stream'
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"模型文件下载失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="下载失败")


@router.get("/list/{model_id}")
async def list_model_files(
    model_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """列出模型文件"""
    try:
        model_dir = os.path.join(MODEL_FILE_DIR, f"model_{model_id}")

        if not os.path.exists(model_dir):
            return {"files": []}

        files = os.listdir(model_dir)
        file_info = []

        for filename in files:
            file_path = os.path.join(model_dir, filename)
            if os.path.isfile(file_path):
                file_info.append({
                    "filename": filename,
                    "size": os.path.getsize(file_path),
                    "created_at": os.path.getctime(file_path)
                })

        return {"files": file_info}

    except Exception as e:
        logger.error(f"获取模型文件列表失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")
