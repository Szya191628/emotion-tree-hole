"""
情绪倾诉会话模型

存储女生的每次倾诉会话，包括：
- 会话 ID（UUID）
- 所属情侣关系 ID
- 倾诉者 ID（女生）
- 隐私级别（private / summary_shared / partial_shared / full_shared）
- 风险等级（low / medium / high）
- AI 摘要
- 情绪标签
- 触发事件
- 核心需求
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Text, JSON, ForeignKey
from app.database import Base


class EmotionSession(Base):
    """情绪倾诉会话表"""

    __tablename__ = "emotion_sessions"

    # 会话 ID
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # 所属情侣关系 ID
    couple_id = Column(String(36), ForeignKey("couples.id"), nullable=False)

    # 倾诉者 ID（应该是女生）
    owner_user_id = Column(String(36), ForeignKey("users.id"), nullable=False)

    # 隐私级别：
    # - private: 仅女生可见（默认）
    # - summary_shared: 已分享摘要给男生
    # - partial_shared: 已分享部分内容给男生
    # - full_shared: 已分享完整内容给男生
    privacy_level = Column(String(20), default="private")

    # 风险等级：
    # - low: 普通情绪
    # - medium: 需要关注
    # - high: 高风险（触发安全策略）
    risk_level = Column(String(20), default="low")

    # AI 生成的情绪摘要
    summary = Column(Text, nullable=True)

    # 核心需求（AI 分析）
    core_need = Column(Text, nullable=True)

    # 不建议的回复（JSON 数组）
    avoid_replies = Column(JSON, nullable=True)

    # 推荐回复策略
    recommended_strategy = Column(Text, nullable=True)

    # 情绪标签（JSON 数组，如 ["委屈", "失望"]）
    emotion_labels = Column(JSON, nullable=True)

    # 触发事件描述
    trigger_event = Column(Text, nullable=True)

    # S3 新增：男生沟通建议
    partner_advice = Column(Text, nullable=True)

    # S3 新增：男生需要避免的话（JSON 数组）
    avoid_phrases = Column(JSON, nullable=True)

    # S3 新增：建议沟通步骤（JSON 数组）
    comfort_strategy = Column(JSON, nullable=True)

    # S3 新增：不同风格回复（JSON 对象）
    style_replies = Column(JSON, nullable=True)

    # 创建时间
    created_at = Column(DateTime, default=datetime.now)

    # 更新时间
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self):
        return f"<EmotionSession(id={self.id}, privacy={self.privacy_level})>"
