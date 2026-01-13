"""
模型信息服务层
"""
import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from app.models.model import ModelInfo
from app.schemas.model import ModelCreate, ModelUpdate, ModelQueryParams

logger = logging.getLogger(__name__)


class ModelService:
    """模型信息服务类"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, data: ModelCreate, user_id: int) -> ModelInfo:
        """
        创建模型

        Args:
            data: 模型创建数据
            user_id: 创建人ID

        Returns:
            创建的模型对象
        """
        try:
            logger.info(f"创建模型: {data.model_name}, version: {data.model_version}")

            # 检查同一模型名称下的版本号是否已存在
            existing = self.db.query(ModelInfo).filter(
                and_(
                    ModelInfo.model_name == data.model_name,
                    ModelInfo.model_version == data.model_version,
                    ModelInfo.is_deleted == 0
                )
            ).first()
            if existing:
                raise ValueError(f"模型 {data.model_name} 的版本号 {data.model_version} 已存在")

            # 创建模型
            model = ModelInfo(
                model_name=data.model_name,
                model_type=data.model_type,
                model_version=data.model_version,
                base_model_id=data.base_model_id,
                parameters=data.parameters,
                framework=data.framework,
                task_type=data.task_type,
                description=data.description,
                file_path=data.file_path,
                file_hash=data.file_hash,
                is_public=data.is_public,
                is_active=data.is_active,
                remark=data.remark,
                created_by=user_id,
                updated_by=user_id
            )

            self.db.add(model)
            self.db.commit()
            self.db.refresh(model)

            logger.info(f"模型创建成功: id={model.id}")
            return model

        except Exception as e:
            logger.error(f"创建模型失败: {e}")
            self.db.rollback()
            raise

    def get_by_id(self, model_id: int) -> Optional[ModelInfo]:
        """
        根据ID获取模型

        Args:
            model_id: 模型ID

        Returns:
            模型对象或None
        """
        try:
            model = self.db.query(ModelInfo).filter(
                and_(
                    ModelInfo.id == model_id,
                    ModelInfo.is_deleted == 0
                )
            ).first()
            return model
        except Exception as e:
            logger.error(f"查询模型失败: model_id={model_id}, error={e}")
            raise

    def list(self, params: ModelQueryParams, user_id: Optional[int] = None) -> Dict[str, Any]:
        """
        获取模型列表

        Args:
            params: 查询参数
            user_id: 用户ID（用于权限过滤）

        Returns:
            模型列表和分页信息
        """
        try:
            query = self.db.query(ModelInfo).filter(ModelInfo.is_deleted == 0)

            # 筛选条件
            if params.model_type:
                query = query.filter(ModelInfo.model_type == params.model_type)
            if params.is_public is not None:
                query = query.filter(ModelInfo.is_public == params.is_public)
            if params.is_active is not None:
                query = query.filter(ModelInfo.is_active == params.is_active)
            if params.keyword:
                keyword = f"%{params.keyword}%"
                query = query.filter(ModelInfo.model_name.like(keyword))

            # 排序
            order_func = desc if params.sort_order == 'desc' else lambda x: x
            if hasattr(ModelInfo, params.sort_by):
                query = query.order_by(order_func(getattr(ModelInfo, params.sort_by)))

            # 分页
            total = query.count()
            offset = (params.page - 1) * params.page_size
            items = query.offset(offset).limit(params.page_size).all()

            return {
                'items': items,
                'total': total,
                'page': params.page,
                'page_size': params.page_size,
                'total_pages': (total + params.page_size - 1) // params.page_size
            }

        except Exception as e:
            logger.error(f"查询模型列表失败: {e}")
            raise

    def update(self, model_id: int, data: ModelUpdate, user_id: int) -> Optional[ModelInfo]:
        """
        更新模型信息

        Args:
            model_id: 模型ID
            data: 更新数据
            user_id: 更新人ID

        Returns:
            更新后的模型对象
        """
        try:
            model = self.get_by_id(model_id)
            if not model:
                raise ValueError(f"模型不存在: id={model_id}")

            logger.info(f"更新模型: id={model_id}")

            # 更新字段
            update_data = data.dict(exclude_unset=True)
            for key, value in update_data.items():
                setattr(model, key, value)

            model.updated_by = user_id
            self.db.commit()
            self.db.refresh(model)

            logger.info(f"模型更新成功: id={model_id}")
            return model

        except Exception as e:
            logger.error(f"更新模型失败: model_id={model_id}, error={e}")
            self.db.rollback()
            raise

    def delete(self, model_id: int, user_id: int) -> bool:
        """
        删除模型（逻辑删除）

        Args:
            model_id: 模型ID
            user_id: 删除人ID

        Returns:
            是否删除成功
        """
        try:
            model = self.get_by_id(model_id)
            if not model:
                raise ValueError(f"模型不存在: id={model_id}")

            logger.info(f"删除模型: id={model_id}")

            # 逻辑删除
            model.is_deleted = 1
            model.updated_by = user_id
            self.db.commit()

            logger.info(f"模型删除成功: id={model_id}")
            return True

        except Exception as e:
            logger.error(f"删除模型失败: model_id={model_id}, error={e}")
            self.db.rollback()
            raise

    def get_versions(self, model_id: int) -> List[ModelInfo]:
        """
        获取模型的所有版本

        Args:
            model_id: 模型ID

        Returns:
            模型版本列表
        """
        try:
            model = self.get_by_id(model_id)
            if not model:
                raise ValueError(f"模型不存在: id={model_id}")

            # 查询同名的所有版本
            versions = self.db.query(ModelInfo).filter(
                and_(
                    ModelInfo.model_name == model.model_name,
                    ModelInfo.is_deleted == 0
                )
            ).order_by(desc(ModelInfo.created_at)).all()

            return versions

        except Exception as e:
            logger.error(f"查询模型版本失败: model_id={model_id}, error={e}")
            raise
