"""
用户模型
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
from typing import Optional
from app.utils.crypto import crypto_util
from app.config.sensitive_fields import USER_SENSITIVE_FIELDS

Base = declarative_base()


class User(Base):
    """用户表"""
    __tablename__ = 't_user'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='用户ID')
    username = Column(String(50), unique=True, nullable=False, comment='用户名')
    password_hash = Column(String(255), nullable=False, comment='密码哈希')

    # 敏感字段(加密存储)
    id_card = Column(String(255), comment='身份证号(加密)')  # 加密后约88字符
    medical_card = Column(String(255), comment='医保卡号(加密)')
    phone = Column(String(255), comment='手机号(加密)')
    address = Column(String(500), comment='地址(加密)')
    email = Column(String(255), comment='邮箱(加密)')
    full_name = Column(String(255), comment='真实姓名(可选加密)')

    role = Column(String(20), nullable=False, default='user', comment='角色: admin/user/developer/evaluator/operations')
    is_active = Column(Integer, default=1, comment='是否激活: 0-未激活 1-激活')
    is_deleted = Column(Integer, default=0, comment='是否删除: 0-未删除 1-已删除')
    created_at = Column(DateTime, default=datetime.now, comment='创建时间')
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    last_login_at = Column(DateTime, comment='最后登录时间')

    # ========== 加密属性 ==========

    @property
    def id_card_plain(self) -> Optional[str]:
        """获取明文身份证号"""
        if not self.id_card:
            return None
        try:
            return crypto_util.decrypt(self.id_card)
        except Exception:
            return self.id_card

    @id_card_plain.setter
    def id_card_plain(self, value: str):
        """设置身份证号(自动加密)"""
        if value:
            self.id_card = crypto_util.encrypt(value)
        else:
            self.id_card = None

    @property
    def medical_card_plain(self) -> Optional[str]:
        """获取明文医保卡号"""
        if not self.medical_card:
            return None
        try:
            return crypto_util.decrypt(self.medical_card)
        except Exception:
            return self.medical_card

    @medical_card_plain.setter
    def medical_card_plain(self, value: str):
        """设置医保卡号(自动加密)"""
        if value:
            self.medical_card = crypto_util.encrypt(value)
        else:
            self.medical_card = None

    @property
    def phone_plain(self) -> Optional[str]:
        """获取明文手机号"""
        if not self.phone:
            return None
        try:
            return crypto_util.decrypt(self.phone)
        except Exception:
            return self.phone

    @phone_plain.setter
    def phone_plain(self, value: str):
        """设置手机号(自动加密)"""
        if value:
            self.phone = crypto_util.encrypt(value)
        else:
            self.phone = None

    @property
    def email_plain(self) -> Optional[str]:
        """获取明文邮箱"""
        if not self.email:
            return None
        try:
            return crypto_util.decrypt(self.email)
        except Exception:
            return self.email

    @email_plain.setter
    def email_plain(self, value: str):
        """设置邮箱(自动加密)"""
        if value:
            self.email = crypto_util.encrypt(value)
        else:
            self.email = None

    @property
    def address_plain(self) -> Optional[str]:
        """获取明文地址"""
        if not self.address:
            return None
        try:
            return crypto_util.decrypt(self.address)
        except Exception:
            return self.address

    @address_plain.setter
    def address_plain(self, value: str):
        """设置地址(自动加密)"""
        if value:
            self.address = crypto_util.encrypt(value)
        else:
            self.address = None

    # ========== 辅助方法 ==========

    def to_dict(self, include_sensitive: bool = False) -> dict:
        """
        转换为字典

        Args:
            include_sensitive: 是否包含敏感字段明文

        Returns:
            用户信息字典
        """
        result = {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'last_login_at': self.last_login_at.isoformat() if self.last_login_at else None,
        }

        # 处理邮箱
        if self.email:
            if include_sensitive:
                result['email'] = self.email_plain
            else:
                result['email'] = self._mask_email(self.email_plain)

        # 处理真实姓名
        if self.full_name:
            result['full_name'] = self.full_name

        # 处理敏感字段
        sensitive_fields = ['id_card', 'medical_card', 'phone', 'address']
        for field in sensitive_fields:
            encrypted_value = getattr(self, field)
            if encrypted_value:
                if include_sensitive:
                    # 返回明文
                    plain_field = f'{field}_plain'
                    result[field] = getattr(self, plain_field)
                else:
                    # 返回脱敏数据
                    plain_value = getattr(self, f'{field}_plain')
                    if field == 'id_card':
                        result[field] = self._mask_id_card(plain_value)
                    elif field == 'phone' or field == 'medical_card':
                        result[field] = self._mask_phone(plain_value)
                    elif field == 'address':
                        result[field] = self._mask_address(plain_value)

        return result

    @staticmethod
    def _mask_id_card(id_card: str) -> str:
        """脱敏身份证号"""
        if not id_card or len(id_card) < 4:
            return '***'
        return id_card[:3] + '***********' + id_card[-4:]

    @staticmethod
    def _mask_phone(phone: str) -> str:
        """脱敏手机号"""
        if not phone or len(phone) < 7:
            return '***'
        return phone[:3] + '****' + phone[-4:]

    @staticmethod
    def _mask_email(email: str) -> str:
        """脱敏邮箱"""
        if not email or '@' not in email:
            return '***'
        parts = email.split('@')
        return parts[0][:1] + '***@' + parts[1]

    @staticmethod
    def _mask_address(address: str) -> str:
        """脱敏地址"""
        if not address or len(address) < 6:
            return '***'
        return address[:3] + '***' + address[-3:]

    # 角色权限映射
    ROLE_PERMISSIONS = {
        'admin': ['*'],  # 管理员拥有所有权限
        'developer': [
            'model:read', 'model:create', 'model:update',
            'dataset:read', 'dataset:create', 'dataset:update',
            'training:read', 'training:create',
            'evaluation:read', 'evaluation:create',
            'deployment:read', 'deployment:create'
        ],
        'evaluator': [
            'model:read',
            'dataset:read',
            'evaluation:read', 'evaluation:create'
        ],
        'operations': [
            'model:read',
            'deployment:read', 'deployment:create', 'deployment:update'
        ],
        'user': [
            'model:read',
            'dataset:read'
        ]
    }

    def has_permission(self, permission: str) -> bool:
        """检查用户是否有指定权限"""
        if self.is_deleted == 1 or self.is_active == 0:
            return False

        permissions = self.ROLE_PERMISSIONS.get(self.role, [])
        return '*' in permissions or permission in permissions

    def get_permissions(self) -> list:
        """获取用户所有权限"""
        if self.is_deleted == 1 or self.is_active == 0:
            return []
        return self.ROLE_PERMISSIONS.get(self.role, [])
