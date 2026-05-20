"""
情绪消息模型

存储聊天消息，包括：
- 消息 ID（UUID）
- 所属会话 ID
- 发送者类型（user / ai）
- 内容类型（text / system）
- 消息内容
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Text, ForeignKey
from app.database import Base


class EmotionMessage(Base):
    """情绪消息表"""

    __tablename__ = "emotion_messages"

    # 消息 ID
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # 所属会话 ID
    session_id = Column(String(36), ForeignKey("emotion_sessions.id"), nullable=False)

    # 发送者类型：
    # - user: 用户（女生）
    # - ai: AI 智能体
    sender_type = Column(String(10), nullable=False)

    # 内容类型：
    # - text: 文本消息
    # - system: 系统消息（如风险提示）
    content_type = Column(String(10), default="text")

    # 消息内容
    content = Column(Text, nullable=False)

    # 创建时间
    created_at = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<EmotionMessage(id={self.id}, sender={self.sender_type})>"
