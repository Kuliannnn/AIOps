"""配置管理"""
import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""

    # 应用基本信息
    APP_NAME: str = "医保AI平台"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # 数据库配置
    # 开发环境默认使用 SQLite，生产环境使用 MySQL
    DATABASE_URL: str = "sqlite:///./medical_ai.db"

    # 或者使用环境变量切换到 MySQL
    # DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./medical_ai.db")

    # JWT配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24

    # 数据加密配置
    ENCRYPTION_KEY: Optional[str] = None

    # API配置
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    # CORS配置
    CORS_ORIGINS: list = ["*"]

    # 分页配置
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    # 文件上传配置
    MAX_UPLOAD_SIZE: int = 100 * 1024 * 1024  # 100MB
    UPLOAD_DIR: str = "uploads"

    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # 忽略额外的环境变量


# 创建全局配置实例
settings = Settings()


def get_settings() -> Settings:
    """获取配置实例"""
    return settings
