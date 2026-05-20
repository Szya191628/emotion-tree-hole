"""
用户模型

存储用户基本信息，包括：
- 用户 ID（UUID）
- 昵称
- 密码哈希（不存储明文密码）
- 角色（girlfriend / boyfriend）
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime
from app.database import Base


class User(Base):
    """用户表"""

    __tablename__ = "users"

    # 用户 ID，使用 UUID 作为主键，避免自增 ID 的安全隐患
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # 用户昵称
    nickname = Column(String(50), nullable=False)

    # 密码哈希值，使用 bcrypt 算法加密，不存储明文密码
    password_hash = Column(String(255), nullable=False)

    # 用户角色：girlfriend（女生）/ boyfriend（男生）
    gender_role = Column(String(20), nullable=False)

    # 创建时间
    created_at = Column(DateTime, default=datetime.now)

    # 更新时间
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self):
        return f"<User(id={self.id}, nickname={self.nickname}, role={self.gender_role})>"
