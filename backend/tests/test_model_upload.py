"""
测试模型文件上传和下载功能
"""
import pytest
import os
import sys
import tempfile
from pathlib import Path

# 添加项目路径到sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import get_db
from app.models.model import ModelInfo

# 使用内存数据库进行测试
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_model.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


# 不覆盖依赖，使用真实的数据库连接


@pytest.fixture
def client():
    """创建测试客户端"""
    return TestClient(app)


@pytest.fixture
def db():
    """创建测试数据库"""
    ModelInfo.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        ModelInfo.metadata.drop_all(bind=engine)
        # 清理测试数据库文件
        if os.path.exists("test_model.db"):
            os.remove("test_model.db")


@pytest.fixture
def db():
    """创建测试数据库"""
    ModelInfo.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        ModelInfo.metadata.drop_all(bind=engine)


@pytest.fixture
def test_model(db):
    """创建测试模型"""
    model = ModelInfo(
        model_name="测试模型",
        model_type=2,
        model_version="1.0.0",
        description="测试用模型",
        created_by=1,
        updated_by=1
    )
    db.add(model)
    db.commit()
    db.refresh(model)
    return model


@pytest.fixture
def temp_model_file():
    """创建临时模型文件"""
    with tempfile.NamedTemporaryFile(mode='wb', suffix='.pt', delete=False) as f:
        # 写入一些测试数据
        f.write(b"fake model data" * 100)
        temp_path = f.name
    try:
        yield temp_path
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)


class TestModelUpload:
    """测试模型文件上传"""

    def test_upload_model_file_success(self, test_model, temp_model_file):
        """测试成功上传模型文件"""
        with open(temp_model_file, 'rb') as f:
            response = client.post(
                f"/api/v1/models/{test_model.id}/upload",
                files={"file": ("test_model.pt", f, "application/octet-stream")}
            )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_model.id
        assert data["file_path"] is not None
        assert data["model_size_mb"] > 0
        assert data["file_hash"] is not None

    def test_upload_model_file_invalid_extension(self, test_model):
        """测试上传不支持的文件格式"""
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.txt', delete=False) as f:
            f.write(b"test data")
            temp_path = f.name

        try:
            with open(temp_path, 'rb') as f:
                response = client.post(
                    f"/api/v1/models/{test_model.id}/upload",
                    files={"file": ("test.txt", f, "text/plain")}
                )

            assert response.status_code == 400
            assert "不支持的文件格式" in response.json()["detail"]
        finally:
            os.unlink(temp_path)

    def test_upload_model_file_not_found(self, temp_model_file):
        """测试上传到不存在的模型"""
        with open(temp_model_file, 'rb') as f:
            response = client.post(
                "/api/v1/models/99999/upload",
                files={"file": ("test_model.pt", f, "application/octet-stream")}
            )

        assert response.status_code == 404
        assert "模型不存在" in response.json()["detail"]


class TestModelDownload:
    """测试模型文件下载"""

    def test_download_model_file_success(self, test_model, temp_model_file):
        """测试成功下载模型文件"""
        # 先上传文件
        with open(temp_model_file, 'rb') as f:
            upload_response = client.post(
                f"/api/v1/models/{test_model.id}/upload",
                files={"file": ("test_model.pt", f, "application/octet-stream")}
            )
        assert upload_response.status_code == 200

        # 下载文件
        response = client.get(f"/api/v1/models/{test_model.id}/download")

        assert response.status_code == 200
        assert response.headers["content-type"] == "application/octet-stream"
        assert len(response.content) > 0

    def test_download_model_file_not_found(self):
        """测试下载不存在的模型文件"""
        response = client.get("/api/v1/models/99999/download")

        assert response.status_code == 404
        assert "模型不存在" in response.json()["detail"]

    def test_download_model_no_file(self, test_model):
        """测试模型没有关联文件"""
        response = client.get(f"/api/v1/models/{test_model.id}/download")

        assert response.status_code == 404
        assert "模型文件不存在" in response.json()["detail"]


class TestModelVersionControl:
    """测试模型版本控制"""

    def test_upload_multiple_versions(self, test_model, temp_model_file):
        """测试上传多个版本"""
        # 上传第一个版本
        with open(temp_model_file, 'rb') as f:
            response1 = client.post(
                f"/api/v1/models/{test_model.id}/upload",
                files={"file": ("v1.pt", f, "application/octet-stream")}
            )
        assert response1.status_code == 200

        # 修改模型版本号
        db = TestingSessionLocal()
        model = db.query(ModelInfo).filter(ModelInfo.id == test_model.id).first()
        model.model_version = "2.0.0"
        db.commit()

        # 上传第二个版本
        with open(temp_model_file, 'rb') as f:
            response2 = client.post(
                f"/api/v1/models/{test_model.id}/upload",
                files={"file": ("v2.pt", f, "application/octet-stream")}
            )
        assert response2.status_code == 200

        # 获取版本列表
        response = client.get(f"/api/v1/models/{test_model.id}/versions")
        assert response.status_code == 200
        versions = response.json()
        assert len(versions) >= 1
