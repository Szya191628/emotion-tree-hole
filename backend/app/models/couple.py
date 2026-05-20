"""
情侣关系模型

存储两个人的绑定关系，包括：
- 情侣 ID（UUID）
- 用户 A 的 ID
- 用户 B 的 ID
- 状态（pending / active / unbound）
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, ForeignKey
from app.database import Base


class Couple(Base):
    """情侣关系表"""

    __tablename__ = "couples"

    # 情侣关系 ID
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # 用户 A 的 ID（发起绑定的人）
    user_a_id = Column(String(36), ForeignKey("users.id"), nullable=False)

    # 用户 B 的 ID（被绑定的人）
    user_b_id = Column(String(36), ForeignKey("users.id"), nullable=False)

    # 关系状态：
    # - pending: 等待确认
    # - active: 已绑定
    # - unbound: 已解绑
    status = Column(String(20), default="pending")

    # 创建时间
    created_at = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<Couple(id={self.id}, status={self.status})>"
