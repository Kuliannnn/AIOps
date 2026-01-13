"""
数据加密工具
支持AES-256加密 + Base64编码

用途:
- 用户敏感信息加密(身份证、手机号等)
- 模型文件加密
- 数据集文件加密
"""
import base64
import os
from typing import Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import logging

logger = logging.getLogger(__name__)


class CryptoUtil:
    """数据加密工具类"""

    def __init__(self, secret_key: Optional[str] = None):
        """
        初始化加密工具

        Args:
            secret_key: 加密密钥,默认从环境变量读取
        """
        self.secret_key = secret_key or os.getenv('ENCRYPTION_KEY')
        if not self.secret_key:
            logger.warning("ENCRYPTION_KEY未设置,使用默认密钥(仅开发环境)")
            # 开发环境默认密钥(生产环境必须设置)
            self.secret_key = "development-encryption-key-change-in-production-min-32-chars"

        # 生成Fernet密钥
        self.cipher = self._create_cipher(self.secret_key)

    def _create_cipher(self, secret_key: str) -> Fernet:
        """
        从密钥创建Fernet cipher

        Args:
            secret_key: 密钥字符串

        Returns:
            Fernet cipher对象
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'medical_ai_platform_v1',  # 固定salt方便复现
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(secret_key.encode()))
        return Fernet(key)

    def encrypt(self, plaintext: str) -> str:
        """
        加密字符串

        Args:
            plaintext: 明文字符串

        Returns:
            加密后的Base64字符串
        """
        if not plaintext:
            return plaintext

        try:
            encrypted_bytes = self.cipher.encrypt(plaintext.encode('utf-8'))
            return base64.urlsafe_b64encode(encrypted_bytes).decode('utf-8')
        except Exception as e:
            logger.error(f"加密失败: {e}")
            raise

    def decrypt(self, ciphertext: str) -> str:
        """
        解密字符串

        Args:
            ciphertext: 加密的Base64字符串

        Returns:
            解密后的明文字符串
        """
        if not ciphertext:
            return ciphertext

        try:
            encrypted_bytes = base64.urlsafe_b64decode(ciphertext.encode('utf-8'))
            decrypted_bytes = self.cipher.decrypt(encrypted_bytes)
            return decrypted_bytes.decode('utf-8')
        except Exception as e:
            logger.error(f"解密失败: {e}")
            raise

    def encrypt_bytes(self, plaintext: bytes) -> bytes:
        """
        加密字节数据

        Args:
            plaintext: 明文字节

        Returns:
            加密后的字节
        """
        if not plaintext:
            return plaintext

        try:
            return self.cipher.encrypt(plaintext)
        except Exception as e:
            logger.error(f"加密失败: {e}")
            raise

    def decrypt_bytes(self, ciphertext: bytes) -> bytes:
        """
        解密字节数据

        Args:
            ciphertext: 加密的字节

        Returns:
            解密后的字节
        """
        if not ciphertext:
            return ciphertext

        try:
            return self.cipher.decrypt(ciphertext)
        except Exception as e:
            logger.error(f"解密失败: {e}")
            raise

    def encrypt_dict(self, data: dict, fields: list) -> dict:
        """
        加密字典中的指定字段

        Args:
            data: 数据字典
            fields: 需要加密的字段列表

        Returns:
            加密后的字典
        """
        result = data.copy()
        for field in fields:
            if field in result and result[field]:
                if isinstance(result[field], str):
                    result[field] = self.encrypt(result[field])
                elif isinstance(result[field], (int, float)):
                    result[field] = self.encrypt(str(result[field]))
        return result

    def decrypt_dict(self, data: dict, fields: list) -> dict:
        """
        解密字典中的指定字段

        Args:
            data: 数据字典
            fields: 需要解密的字段列表

        Returns:
            解密后的字典
        """
        result = data.copy()
        for field in fields:
            if field in result and result[field]:
                try:
                    result[field] = self.decrypt(result[field])
                except Exception:
                    # 如果解密失败,保持原值
                    pass
        return result

    def mask_id_card(self, id_card: str) -> str:
        """
        脱敏身份证号

        Args:
            id_card: 身份证号

        Returns:
            脱敏后的身份证号(110***1234)
        """
        if not id_card or len(id_card) < 4:
            return '***'
        return id_card[:3] + '***********' + id_card[-4:]

    def mask_phone(self, phone: str) -> str:
        """
        脱敏手机号

        Args:
            phone: 手机号

        Returns:
            脱敏后的手机号(138****5678)
        """
        if not phone or len(phone) < 7:
            return '***'
        return phone[:3] + '****' + phone[-4:]


# 全局实例
crypto_util = CryptoUtil()


# 便捷函数
def encrypt_text(plaintext: str) -> str:
    """加密文本"""
    return crypto_util.encrypt(plaintext)


def decrypt_text(ciphertext: str) -> str:
    """解密文本"""
    return crypto_util.decrypt(ciphertext)


def mask_sensitive_data(data_type: str, value: str) -> str:
    """
    脱敏敏感数据

    Args:
        data_type: 数据类型(id_card/phone/email)
        value: 原始值

    Returns:
        脱敏后的值
    """
    if not value:
        return value

    if data_type == 'id_card':
        return crypto_util.mask_id_card(value)
    elif data_type == 'phone':
        return crypto_util.mask_phone(value)
    elif data_type == 'email':
        # 邮箱脱敏: a***@example.com
        if '@' in value:
            parts = value.split('@')
            return parts[0][:1] + '***@' + parts[1]
        return '***'
    else:
        return '***'
