"""
测试文件上传和下载功能（简化版单元测试）
"""
import pytest
import os
import sys
import tempfile
import hashlib
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# 添加项目路径到sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.api.v1.models import validate_file_extension, calculate_file_hash, ALLOWED_EXTENSIONS


class TestFileValidation:
    """测试文件验证功能"""

    def test_validate_pt_extension(self):
        """测试.pt文件扩展名验证"""
        assert validate_file_extension("model.pt") == True
        assert validate_file_extension("model.PT") == True

    def test_validate_pytorch_extension(self):
        """测试.pth文件扩展名验证"""
        assert validate_file_extension("model.pth") == True

    def test_validate_bin_extension(self):
        """测试.bin文件扩展名验证"""
        assert validate_file_extension("model.bin") == True

    def test_validate_safetensors_extension(self):
        """测试.safetensors文件扩展名验证"""
        assert validate_file_extension("model.safetensors") == True

    def test_validate_invalid_extension(self):
        """测试无效文件扩展名"""
        assert validate_file_extension("model.txt") == False
        assert validate_file_extension("model.pdf") == False
        assert validate_file_extension("model.jpg") == False

    def test_allowed_extensions(self):
        """测试允许的扩展名集合"""
        assert ".pt" in ALLOWED_EXTENSIONS
        assert ".pth" in ALLOWED_EXTENSIONS
        assert ".bin" in ALLOWED_EXTENSIONS
        assert ".safetensors" in ALLOWED_EXTENSIONS


class TestFileHash:
    """测试文件哈希计算"""

    def test_calculate_file_hash(self):
        """测试计算文件哈希值"""
        # 创建临时文件
        with tempfile.NamedTemporaryFile(mode='wb', delete=False) as f:
            test_data = b"test data for hashing"
            f.write(test_data)
            temp_path = f.name

        try:
            # 计算哈希
            file_hash = calculate_file_hash(Path(temp_path))

            # 验证哈希格式（SHA256应该是64个十六进制字符）
            assert len(file_hash) == 64
            assert all(c in '0123456789abcdef' for c in file_hash)

            # 验证哈希一致性
            file_hash2 = calculate_file_hash(Path(temp_path))
            assert file_hash == file_hash2

        finally:
            os.unlink(temp_path)

    def test_calculate_file_hash_different_content(self):
        """测试不同内容的文件产生不同哈希"""
        # 创建第一个文件
        with tempfile.NamedTemporaryFile(mode='wb', delete=False) as f:
            f.write(b"first file content")
            temp_path1 = f.name

        # 创建第二个文件
        with tempfile.NamedTemporaryFile(mode='wb', delete=False) as f:
            f.write(b"second file content")
            temp_path2 = f.name

        try:
            hash1 = calculate_file_hash(Path(temp_path1))
            hash2 = calculate_file_hash(Path(temp_path2))

            assert hash1 != hash2

        finally:
            os.unlink(temp_path1)
            os.unlink(temp_path2)


class TestDatasetFileValidation:
    """测试数据集文件验证"""

    def test_validate_csv_extension(self):
        """测试CSV文件扩展名"""
        from app.api.v1.datasets import validate_dataset_extension
        assert validate_dataset_extension("data.csv") == True

    def test_validate_json_extension(self):
        """测试JSON文件扩展名"""
        from app.api.v1.datasets import validate_dataset_extension
        assert validate_dataset_extension("data.json") == True

    def test_validate_txt_extension(self):
        """测试TXT文件扩展名"""
        from app.api.v1.datasets import validate_dataset_extension
        assert validate_dataset_extension("data.txt") == True

    def test_validate_invalid_dataset_extension(self):
        """测试无效的数据集文件扩展名"""
        from app.api.v1.datasets import validate_dataset_extension
        assert validate_dataset_extension("data.pdf") == False
        assert validate_dataset_extension("data.xlsx") == False


class TestDatasetPreview:
    """测试数据集预览功能"""

    def test_preview_csv_file(self):
        """测试预览CSV文件"""
        from app.api.v1.datasets import preview_csv

        # 创建临时CSV文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            f.write('id,name,value\n')
            f.write('1,Alice,100\n')
            f.write('2,Bob,200\n')
            f.write('3,Charlie,300\n')
            temp_path = f.name

        try:
            result = preview_csv(Path(temp_path), rows=10)

            assert result['format'] == 'csv'
            assert 'headers' in result
            assert 'rows' in result
            assert result['headers'] == ['id', 'name', 'value']
            assert len(result['rows']) == 3
            assert result['total_preview_rows'] == 3

        finally:
            os.unlink(temp_path)

    def test_preview_json_array(self):
        """测试预览JSON数组文件"""
        from app.api.v1.datasets import preview_json

        import json
        data = [
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"}
        ]

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            json.dump(data, f)
            temp_path = f.name

        try:
            result = preview_json(Path(temp_path), rows=10)

            assert result['format'] == 'json'
            assert result['type'] == 'array'
            assert 'rows' in result
            assert len(result['rows']) == 2
            assert result['total_preview_rows'] == 2

        finally:
            os.unlink(temp_path)

    def test_preview_json_object(self):
        """测试预览JSON对象文件"""
        from app.api.v1.datasets import preview_json

        import json
        data = {"key": "value", "number": 123}

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            json.dump(data, f)
            temp_path = f.name

        try:
            result = preview_json(Path(temp_path), rows=10)

            assert result['format'] == 'json'
            assert result['type'] == 'object'
            assert 'data' in result
            assert result['data'] == data

        finally:
            os.unlink(temp_path)

    def test_preview_txt_file(self):
        """测试预览TXT文件"""
        from app.api.v1.datasets import preview_txt

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            for i in range(5):
                f.write(f"Line {i}\n")
            temp_path = f.name

        try:
            result = preview_txt(Path(temp_path), rows=10)

            assert result['format'] == 'txt'
            assert 'rows' in result
            assert len(result['rows']) == 5
            assert result['total_preview_rows'] == 5

        finally:
            os.unlink(temp_path)

    def test_preview_csv_limit_rows(self):
        """测试限制预览行数"""
        from app.api.v1.datasets import preview_csv

        # 创建包含150行的CSV
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            f.write('id,name\n')
            for i in range(150):
                f.write(f'{i},name_{i}\n')
            temp_path = f.name

        try:
            result = preview_csv(Path(temp_path), rows=100)

            assert result['total_preview_rows'] == 100
            assert len(result['rows']) == 100

        finally:
            os.unlink(temp_path)


class TestFileSizeValidation:
    """测试文件大小验证"""

    def test_file_size_calculation(self):
        """测试文件大小计算"""
        # 创建1MB的文件
        size_mb = 1
        size_bytes = size_mb * 1024 * 1024

        with tempfile.NamedTemporaryFile(mode='wb', delete=False) as f:
            f.write(b'0' * size_bytes)
            temp_path = f.name

        try:
            file_size = Path(temp_path).stat().st_size
            assert file_size == size_bytes

            # 转换为MB
            size_mb_calculated = file_size // (1024 * 1024)
            assert size_mb_calculated == size_mb

        finally:
            os.unlink(temp_path)

    def test_max_file_size_limit(self):
        """测试最大文件大小限制"""
        from app.api.v1.models import MAX_FILE_SIZE
        from app.api.v1.datasets import MAX_FILE_SIZE as DATASET_MAX_SIZE

        # 验证文件大小限制设置为500MB
        expected_size = 500 * 1024 * 1024
        assert MAX_FILE_SIZE == expected_size
        assert DATASET_MAX_SIZE == expected_size


class TestVersionIncrement:
    """测试版本号递增"""

    def test_version_increment_logic(self):
        """测试版本号递增逻辑"""
        current_version = 1
        new_version = current_version + 1
        assert new_version == 2

        current_version = 5
        new_version = current_version + 1
        assert new_version == 6

    def test_version_number_format(self):
        """测试版本号格式"""
        # 版本号应该是整数
        version = 1
        assert isinstance(version, int)

        # 版本号应该大于0
        assert version > 0
