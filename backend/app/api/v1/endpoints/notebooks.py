"""
训练脚本(Notebook)管理API
"""
import os
import json
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, Form
from sqlalchemy.orm import Session
from pathlib import Path

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.user import User

router = APIRouter()

# 延迟导入避免循环依赖
def get_notebook_executor():
    from app.services.notebook_executor import notebook_executor
    return notebook_executor


@router.post("/upload")
async def upload_notebook(
    file: UploadFile = File(...),
    name: str = Form(..., description="脚本名称"),
    description: str = Form(None, description="脚本描述"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    上传训练脚本(Notebook文件)

    Args:
        file: Notebook文件(.ipynb)
        name: 脚本名称
        description: 脚本描述
        db: 数据库会话
        current_user: 当前用户

    Returns:
        上传结果
    """
    try:
        notebook_executor = get_notebook_executor()

        # 验证文件类型
        if not file.filename.endswith('.ipynb'):
            raise HTTPException(status_code=400, detail="只支持.ipynb文件")

        # 创建用户专属目录
        user_notebooks_dir = get_notebook_executor().notebooks_dir / f"user_{current_user.id}"
        user_notebooks_dir.mkdir(parents=True, exist_ok=True)

        # 保存文件
        file_path = user_notebooks_dir / file.filename
        with open(file_path, 'wb') as f:
            content = await file.read()
            f.write(content)

        # 验证Notebook格式
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                notebook = json.load(f)
                if 'cells' not in notebook:
                    raise ValueError("无效的Notebook格式")
        except Exception as e:
            # 删除无效文件
            os.remove(file_path)
            raise HTTPException(status_code=400, detail=f"无效的Notebook文件: {str(e)}")

        # 保存元数据
        metadata = {
            "name": name,
            "filename": file.filename,
            "description": description,
            "uploaded_by": current_user.id,
            "file_path": str(file_path)
        }

        metadata_path = user_notebooks_dir / f"{file.filename}.meta.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)

        return {
            "message": "上传成功",
            "data": {
                "name": name,
                "filename": file.filename,
                "path": str(file_path),
                "description": description
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


@router.get("/list")
async def list_notebooks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取用户的训练脚本列表

    Args:
        db: 数据库会话
        current_user: 当前用户

    Returns:
        脚本列表
    """
    try:
        user_notebooks_dir = get_notebook_executor().notebooks_dir / f"user_{current_user.id}"

        if not user_notebooks_dir.exists():
            return {"items": []}

        notebooks = []
        for file_path in user_notebooks_dir.glob("*.ipynb"):
            # 跳过元数据文件
            if file_path.name.endswith('.meta.json'):
                continue

            # 读取元数据
            metadata_path = user_notebooks_dir / f"{file_path.name}.meta.json"
            metadata = {}
            if metadata_path.exists():
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)

            # 读取Notebook内容获取基本信息
            with open(file_path, 'r', encoding='utf-8') as f:
                notebook = json.load(f)

            notebooks.append({
                "filename": file_path.name,
                "path": str(file_path),
                "name": metadata.get("name", file_path.stem),
                "description": metadata.get("description", ""),
                "cells_count": len(notebook.get("cells", [])),
                "created_at": os.path.getctime(file_path),
                "size": os.path.getsize(file_path)
            })

        # 按创建时间倒序排序
        notebooks.sort(key=lambda x: x["created_at"], reverse=True)

        return {"items": notebooks}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取列表失败: {str(e)}")


@router.get("/preview/{filename}")
async def preview_notebook(
    filename: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    预览训练脚本内容

    Args:
        filename: 文件名
        db: 数据库会话
        current_user: 当前用户

    Returns:
        Notebook内容
    """
    try:
        file_path = get_notebook_executor().notebooks_dir / f"user_{current_user.id}" / filename

        if not file_path.exists():
            raise HTTPException(status_code=404, detail="文件不存在")

        with open(file_path, 'r', encoding='utf-8') as f:
            notebook = json.load(f)

        # 返回简化的预览信息
        cells_preview = []
        for cell in notebook.get("cells", [])[:10]:  # 只返回前10个单元格
            cells_preview.append({
                "cell_type": cell["cell_type"],
                "source": "".join(cell.get("source", "")[:200])  # 只返回前200字符
            })

        return {
            "filename": filename,
            "cells": cells_preview,
            "total_cells": len(notebook.get("cells", [])),
            "metadata": notebook.get("metadata", {})
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"预览失败: {str(e)}")


@router.delete("/delete/{filename}")
async def delete_notebook(
    filename: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    删除训练脚本

    Args:
        filename: 文件名
        db: 数据库会话
        current_user: 当前用户

    Returns:
        删除结果
    """
    try:
        file_path = get_notebook_executor().notebooks_dir / f"user_{current_user.id}" / filename
        metadata_path = get_notebook_executor().notebooks_dir / f"user_{current_user.id}" / f"{filename}.meta.json"

        if not file_path.exists():
            raise HTTPException(status_code=404, detail="文件不存在")

        # 删除文件
        os.remove(file_path)

        # 删除元数据
        if metadata_path.exists():
            os.remove(metadata_path)

        return {"message": "删除成功"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")


@router.get("/templates")
async def list_templates(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取系统内置的训练脚本模板

    Returns:
        模板列表
    """
    try:
        templates_dir = get_notebook_executor().notebooks_dir / "templates"

        if not templates_dir.exists():
            return {"items": []}

        templates = []
        for file_path in templates_dir.glob("*.ipynb"):
            with open(file_path, 'r', encoding='utf-8') as f:
                notebook = json.load(f)

            # 从第一个markdown单元格读取描述
            description = ""
            for cell in notebook.get("cells", []):
                if cell["cell_type"] == "markdown":
                    description = "".join(cell.get("source", ""))[:100]
                    break

            templates.append({
                "filename": file_path.name,
                "name": file_path.stem,
                "description": description,
                "path": str(file_path)
            })

        return {"items": templates}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取模板失败: {str(e)}")
