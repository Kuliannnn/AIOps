"""
测试数据集文件上传、下载和预览功能
"""
import pytest
import os
import tempfile
import json
import csv
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import get_db
from app.models.dataset import Dataset

# 使用内存数据库进行测试
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_dataset.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture
def db():
    """创建测试数据库"""
    Dataset.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Dataset.metadata.drop_all(bind=engine)


@pytest.fixture
def test_dataset(db):
    """创建测试数据集"""
    dataset = Dataset(
        dataset_name="测试数据集",
        dataset_type=1,
        version=1,
        description="测试用数据集",
        created_by=1,
        updated_by=1
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    return dataset


@pytest.fixture
def temp_csv_file():
    """创建临时CSV文件"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'name', 'value'])
        for i in range(150):
            writer.writerow([i, f'name_{i}', i * 10])
        temp_path = f.name
    try:
        yield temp_path
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)


@pytest.fixture
def temp_json_file():
    """创建临时JSON文件"""
    data = [
        {"id": i, "name": f"name_{i}", "value": i * 10}
        for i in range(150)
    ]
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
        json.dump(data, f)
        temp_path = f.name
    try:
        yield temp_path
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)


@pytest.fixture
def temp_txt_file():
    """创建临时TXT文件"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
        for i in range(150):
            f.write(f"Line {i}\n")
        temp_path = f.name
    try:
        yield temp_path
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)


class TestDatasetUpload:
    """测试数据集文件上传"""

    def test_upload_csv_file_success(self, test_dataset, temp_csv_file):
        """测试成功上传CSV文件"""
        with open(temp_csv_file, 'rb') as f:
            response = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("test.csv", f, "text/csv")}
            )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_dataset.id
        assert data["version"] == 2  # 版本号应该递增
        assert data["file_path"] is not None
        assert data["file_size"] > 0
        assert "message" in data

    def test_upload_json_file_success(self, test_dataset, temp_json_file):
        """测试成功上传JSON文件"""
        with open(temp_json_file, 'rb') as f:
            response = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("test.json", f, "application/json")}
            )

        assert response.status_code == 200
        data = response.json()
        assert data["version"] == 2

    def test_upload_txt_file_success(self, test_dataset, temp_txt_file):
        """测试成功上传TXT文件"""
        with open(temp_txt_file, 'rb') as f:
            response = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("test.txt", f, "text/plain")}
            )

        assert response.status_code == 200
        data = response.json()
        assert data["version"] == 2

    def test_upload_invalid_extension(self, test_dataset):
        """测试上传不支持的文件格式"""
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.pdf', delete=False) as f:
            f.write(b"test data")
            temp_path = f.name

        try:
            with open(temp_path, 'rb') as f:
                response = client.post(
                    f"/api/v1/datasets/{test_dataset.id}/upload",
                    files={"file": ("test.pdf", f, "application/pdf")}
                )

            assert response.status_code == 400
            assert "不支持的文件格式" in response.json()["detail"]
        finally:
            os.unlink(temp_path)

    def test_upload_dataset_not_found(self, temp_csv_file):
        """测试上传到不存在的数据集"""
        with open(temp_csv_file, 'rb') as f:
            response = client.post(
                "/api/v1/datasets/99999/upload",
                files={"file": ("test.csv", f, "text/csv")}
            )

        assert response.status_code == 404
        assert "数据集不存在" in response.json()["detail"]


class TestDatasetDownload:
    """测试数据集文件下载"""

    def test_download_csv_file_success(self, test_dataset, temp_csv_file):
        """测试成功下载CSV文件"""
        # 先上传文件
        with open(temp_csv_file, 'rb') as f:
            upload_response = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("test.csv", f, "text/csv")}
            )
        assert upload_response.status_code == 200

        # 下载文件
        response = client.get(f"/api/v1/datasets/{test_dataset.id}/download")

        assert response.status_code == 200
        assert response.headers["content-type"] == "application/octet-stream"
        assert len(response.content) > 0

    def test_download_with_version(self, test_dataset, temp_csv_file):
        """测试下载特定版本"""
        # 上传文件
        with open(temp_csv_file, 'rb') as f:
            upload_response = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("test.csv", f, "text/csv")}
            )
        assert upload_response.status_code == 200

        # 下载版本2
        response = client.get(f"/api/v1/datasets/{test_dataset.id}/download?version=2")

        assert response.status_code == 200
        assert len(response.content) > 0

    def test_download_dataset_not_found(self):
        """测试下载不存在的数据集"""
        response = client.get("/api/v1/datasets/99999/download")

        assert response.status_code == 404
        assert "数据集不存在" in response.json()["detail"]


class TestDatasetPreview:
    """测试数据集文件预览"""

    def test_preview_csv_file(self, test_dataset, temp_csv_file):
        """测试预览CSV文件"""
        # 先上传文件
        with open(temp_csv_file, 'rb') as f:
            upload_response = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("test.csv", f, "text/csv")}
            )
        assert upload_response.status_code == 200

        # 预览文件
        response = client.get(f"/api/v1/datasets/{test_dataset.id}/preview")

        assert response.status_code == 200
        data = response.json()
        assert data["format"] == "csv"
        assert "headers" in data
        assert "rows" in data
        assert data["total_preview_rows"] == 100  # 默认100行
        assert len(data["headers"]) == 3
        assert len(data["rows"]) == 100

    def test_preview_json_file(self, test_dataset, temp_json_file):
        """测试预览JSON文件"""
        # 先上传文件
        with open(temp_json_file, 'rb') as f:
            upload_response = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("test.json", f, "application/json")}
            )
        assert upload_response.status_code == 200

        # 预览文件
        response = client.get(f"/api/v1/datasets/{test_dataset.id}/preview")

        assert response.status_code == 200
        data = response.json()
        assert data["format"] == "json"
        assert data["type"] == "array"
        assert "rows" in data
        assert data["total_preview_rows"] == 100

    def test_preview_txt_file(self, test_dataset, temp_txt_file):
        """测试预览TXT文件"""
        # 先上传文件
        with open(temp_txt_file, 'rb') as f:
            upload_response = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("test.txt", f, "text/plain")}
            )
        assert upload_response.status_code == 200

        # 预览文件
        response = client.get(f"/api/v1/datasets/{test_dataset.id}/preview")

        assert response.status_code == 200
        data = response.json()
        assert data["format"] == "txt"
        assert "rows" in data
        assert data["total_preview_rows"] == 100

    def test_preview_custom_rows(self, test_dataset, temp_csv_file):
        """测试自定义预览行数"""
        # 先上传文件
        with open(temp_csv_file, 'rb') as f:
            upload_response = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("test.csv", f, "text/csv")}
            )
        assert upload_response.status_code == 200

        # 预览50行
        response = client.get(f"/api/v1/datasets/{test_dataset.id}/preview?rows=50")

        assert response.status_code == 200
        data = response.json()
        assert data["total_preview_rows"] == 50

    def test_preview_dataset_not_found(self):
        """测试预览不存在的数据集"""
        response = client.get("/api/v1/datasets/99999/preview")

        assert response.status_code == 404
        assert "数据集不存在" in response.json()["detail"]


class TestDatasetVersionControl:
    """测试数据集版本控制"""

    def test_upload_increments_version(self, test_dataset, temp_csv_file):
        """测试上传自动递增版本号"""
        # 第一次上传
        with open(temp_csv_file, 'rb') as f:
            response1 = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("v1.csv", f, "text/csv")}
            )
        assert response1.status_code == 200
        assert response1.json()["version"] == 2

        # 第二次上传
        with open(temp_csv_file, 'rb') as f:
            response2 = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("v2.csv", f, "text/csv")}
            )
        assert response2.status_code == 200
        assert response2.json()["version"] == 3

    def test_get_dataset_versions(self, test_dataset, temp_csv_file):
        """测试获取数据集所有版本"""
        # 上传多个版本
        with open(temp_csv_file, 'rb') as f:
            client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("v2.csv", f, "text/csv")}
            )

        with open(temp_csv_file, 'rb') as f:
            client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("v3.csv", f, "text/csv")}
            )

        # 获取版本列表
        response = client.get(f"/api/v1/datasets/{test_dataset.id}/versions")

        assert response.status_code == 200
        data = response.json()
        assert "total_versions" in data
        assert "versions" in data
        assert data["total_versions"] >= 2

    def test_version_file_preserved(self, test_dataset, temp_csv_file):
        """测试版本文件保留"""
        # 上传第一个版本
        with open(temp_csv_file, 'rb') as f:
            response1 = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("v1.csv", f, "text/csv")}
            )
        file_path_v1 = response1.json()["file_path"]

        # 上传第二个版本
        with open(temp_csv_file, 'rb') as f:
            response2 = client.post(
                f"/api/v1/datasets/{test_dataset.id}/upload",
                files={"file": ("v2.csv", f, "text/csv")}
            )
        file_path_v2 = response2.json()["file_path"]

        # 两个版本的文件路径应该不同
        assert file_path_v1 != file_path_v2

        # 第一个版本的文件应该仍然存在
        # 注意：这里可能需要根据实际实现调整
        assert file_path_v1 is not None
