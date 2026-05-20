"""
分享卡片模型

存储女生分享给男生的情绪卡片，包括：
- 卡片 ID（UUID）
- 来源会话 ID
- 分享者 ID（女生）
- 接收者 ID（男生）
- 分享类型（summary / partial / full）
- 男生可见的内容
- 是否已撤回
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Text, Boolean, ForeignKey
from app.database import Base


class SharedCard(Base):
    """分享卡片表"""

    __tablename__ = "shared_cards"

    # 卡片 ID
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # 来源会话 ID
    session_id = Column(String(36), ForeignKey("emotion_sessions.id"), nullable=False)

    # 分享者 ID（女生）
    from_user_id = Column(String(36), ForeignKey("users.id"), nullable=False)

    # 接收者 ID（男生）
    to_user_id = Column(String(36), ForeignKey("users.id"), nullable=False)

    # 分享类型：
    # - summary: 只分享摘要
    # - partial: 分享部分内容
    # - full: 分享完整内容
    share_type = Column(String(20), nullable=False)

    # 男生可见的内容
    visible_content = Column(Text, nullable=True)

    # 是否已撤回
    revoked = Column(Boolean, default=False)

    # 创建时间
    created_at = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<SharedCard(id={self.id}, type={self.share_type}, revoked={self.revoked})>"
