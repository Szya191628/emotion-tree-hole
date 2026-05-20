"""
男生风格画像模型

存储男生的沟通风格偏好，用于生成更贴合的回复草稿，包括：
- 画像 ID（UUID）
- 用户 ID（男生）
- 常用称呼
- 句式风格（short / medium / long）
- 语气风格（gentle / humorous / direct / calm）
- 避免使用的词
- 样本消息
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, JSON, ForeignKey
from app.database import Base


class PartnerStyleProfile(Base):
    """男生风格画像表"""

    __tablename__ = "partner_style_profiles"

    # 画像 ID
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # 用户 ID（男生），一个男生只有一个画像
    user_id = Column(String(36), ForeignKey("users.id"), unique=True, nullable=False)

    # 常用称呼（如"宝贝""亲爱的"）
    nickname_preference = Column(String(50), nullable=True)

    # 句式风格：
    # - short: 短句（"嗯""好的""知道了"）
    # - medium: 中等长度
    # - long: 长句（喜欢详细解释）
    sentence_style = Column(String(20), default="medium")

    # 语气风格：
    # - gentle: 温柔
    # - humorous: 幽默
    # - direct: 直接
    # - calm: 平静
    tone = Column(String(20), default="gentle")

    # 避免使用的词（JSON 数组）
    avoid_words = Column(JSON, nullable=True)

    # 男生授权提供的样本消息（JSON 数组）
    sample_messages = Column(JSON, nullable=True)

    # 更新时间
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self):
        return f"<PartnerStyleProfile(user_id={self.user_id}, tone={self.tone})>"
