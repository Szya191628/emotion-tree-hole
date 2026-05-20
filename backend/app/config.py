"""
项目配置文件

集中管理所有配置项，包括：
- 数据库连接
- JWT 认证密钥
- Redis 连接
- LLM API 配置（后续阶段使用）

使用 pydantic-settings 从环境变量或 .env 文件加载配置
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """项目配置类"""

    # ==================== 项目基础配置 ====================
    PROJECT_NAME: str = "情绪树洞"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "情侣情绪沟通辅助系统"

    # ==================== 数据库配置 ====================
    # 开发阶段使用 SQLite，后续切换 MySQL 只需修改这两个值
    DATABASE_URL: str = "sqlite:///./emotion_tree_hole.db"

    # MySQL 配置示例（后续切换时使用）：
    # DATABASE_URL: str = "mysql+pymysql://root:123123@localhost:3306/emotion_tree_hole?charset=utf8mb4"

    # ==================== JWT 认证配置 ====================
    # JWT 密钥，生产环境请替换为随机生成的强密钥
    SECRET_KEY: str = "emotion-tree-hole-secret-key-change-in-production"
    # JWT 签名算法
    ALGORITHM: str = "HS256"
    # Token 过期时间（分钟）
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 小时

    # ==================== Redis 配置（后续阶段使用） ====================
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    # ==================== LLM 配置 ====================
    # LLM 提供商：mock / deepseek / mimo
    LLM_PROVIDER: str = "mock"

    # 小米 MIMO API 配置
    MIMO_API_KEY: Optional[str] = None
    MIMO_BASE_URL: str = "https://token-plan-cn.xiaomimimo.com/v1"
    MIMO_MODEL: str = "mimo-v2.5-pro"

    # DeepSeek API 配置
    DEEPSEEK_API_KEY: Optional[str] = None
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"
    DEEPSEEK_MODEL: str = "deepseek-chat"

    class Config:
        # 从 .env 文件加载配置
        env_file = ".env"
        env_file_encoding = "utf-8"


# 创建全局配置实例
settings = Settings()
