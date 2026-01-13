"""
模型服务单元测试
"""
import pytest
from datetime import datetime
from sqlalchemy.orm import Session
from app.services.model import ModelService
from app.schemas.model import ModelCreate, ModelUpdate, ModelQueryParams


class TestModelService:
    """模型服务测试类"""

    def test_create_model_success(self, db_session: Session):
        """测试成功创建模型"""
        service = ModelService(db_session)

        data = ModelCreate(
            model_name="测试模型",
            model_type=2,
            model_version="1.0.0",
            framework="pytorch",
            description="这是一个测试模型"
        )

        model = service.create(data, user_id=1)

        assert model.id is not None
        assert model.model_name == "测试模型"
        assert model.model_type == 2
        assert model.model_version == "1.0.0"
        assert model.created_by == 1

    def test_create_model_duplicate_version(self, db_session: Session):
        """测试创建重复版本号应该失败"""
        service = ModelService(db_session)

        data = ModelCreate(
            model_name="测试模型",
            model_type=2,
            model_version="1.0.0"
        )

        # 第一次创建成功
        service.create(data, user_id=1)

        # 第二次创建应该失败
        with pytest.raises(ValueError, match="版本号.*已存在"):
            service.create(data, user_id=2)

    def test_get_model_by_id(self, db_session: Session):
        """测试根据ID获取模型"""
        service = ModelService(db_session)

        data = ModelCreate(
            model_name="测试模型",
            model_type=2,
            model_version="1.0.0"
        )

        created = service.create(data, user_id=1)
        found = service.get_by_id(created.id)

        assert found is not None
        assert found.id == created.id
        assert found.model_name == "测试模型"

    def test_get_model_by_id_not_found(self, db_session: Session):
        """测试获取不存在的模型"""
        service = ModelService(db_session)
        model = service.get_by_id(99999)
        assert model is None

    def test_list_models(self, db_session: Session):
        """测试查询模型列表"""
        service = ModelService(db_session)

        # 创建多个模型
        for i in range(5):
            data = ModelCreate(
                model_name=f"测试模型{i}",
                model_type=2,
                model_version=f"1.{i}.0"
            )
            service.create(data, user_id=1)

        params = ModelQueryParams(page=1, page_size=10)
        result = service.list(params)

        assert len(result['items']) >= 5
        assert result['total'] >= 5
        assert result['page'] == 1

    def test_list_models_with_filter(self, db_session: Session):
        """测试带筛选条件的查询"""
        service = ModelService(db_session)

        # 创建不同类型的模型
        service.create(ModelCreate(
            model_name="GPT模型",
            model_type=1,
            model_version="1.0.0"
        ), user_id=1)

        service.create(ModelCreate(
            model_name="BERT模型",
            model_type=2,
            model_version="1.0.0"
        ), user_id=1)

        # 筛选BERT模型
        params = ModelQueryParams(
            page=1,
            page_size=10,
            model_type=2
        )
        result = service.list(params)

        assert all(m.model_type == 2 for m in result['items'])

    def test_update_model(self, db_session: Session):
        """测试更新模型"""
        service = ModelService(db_session)

        # 创建模型
        data = ModelCreate(
            model_name="原名称",
            model_type=2,
            model_version="1.0.0"
        )
        model = service.create(data, user_id=1)

        # 更新
        update_data = ModelUpdate(
            model_name="新名称",
            description="更新后的描述"
        )
        updated = service.update(model.id, update_data, user_id=1)

        assert updated.model_name == "新名称"
        assert updated.description == "更新后的描述"

    def test_delete_model(self, db_session: Session):
        """测试删除模型（逻辑删除）"""
        service = ModelService(db_session)

        data = ModelCreate(
            model_name="待删除模型",
            model_type=2,
            model_version="1.0.0"
        )
        model = service.create(data, user_id=1)

        # 删除
        result = service.delete(model.id, user_id=1)
        assert result is True

        # 验证已被逻辑删除
        found = service.get_by_id(model.id)
        assert found is None

    def test_get_model_versions(self, db_session: Session):
        """测试获取模型版本列表"""
        service = ModelService(db_session)

        # 创建同名的多个版本
        service.create(ModelCreate(
            model_name="测试模型",
            model_type=2,
            model_version="1.0.0"
        ), user_id=1)

        service.create(ModelCreate(
            model_name="测试模型",
            model_type=2,
            model_version="1.1.0"
        ), user_id=1)

        service.create(ModelCreate(
            model_name="测试模型",
            model_type=2,
            model_version="2.0.0"
        ), user_id=1)

        # 获取第一个模型的版本列表
        params = ModelQueryParams(page=1, page_size=1)
        result = service.list(params)
        first_model = result['items'][0]

        versions = service.get_versions(first_model.id)

        assert len(versions) == 3
        assert all(v.model_name == "测试模型" for v in versions)
