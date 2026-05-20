"""
男生话语解读模型

存储女生输入男生说的话后 AI 的分析结果，包括：
- 解读 ID（UUID）
- 所属情侣关系 ID
- 发起解读的女生 ID
- 男生原话
- 补充上下文
- AI 分析结果（可能性情绪、需求、意图等）
- 男生查看授权状态
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Text, JSON, Boolean, ForeignKey
from app.database import Base


class BoyWordsAnalysis(Base):
    """男生话语解读表"""

    __tablename__ = "boy_words_analysis"

    # 解读 ID
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # 所属情侣关系 ID
    couple_id = Column(String(36), ForeignKey("couples.id"), nullable=False)

    # 发起解读的女生 ID
    girl_user_id = Column(String(36), ForeignKey("users.id"), nullable=False)

    # 男生原话
    boy_words = Column(Text, nullable=False)

    # 补充上下文（可选，如"他刚下班回来"）
    context = Column(Text, nullable=True)

    # ==================== AI 分析结果 ====================
    # 注意：以下所有分析结果都是可能性分析，不是绝对判断

    # 可能的情绪列表
    # 格式：[{"emotion": "疲惫", "confidence": "高", "reason": "..."}]
    possible_emotions = Column(JSON, nullable=True)

    # 可能的压力来源
    possible_pressures = Column(JSON, nullable=True)

    # 可能的需求
    possible_needs = Column(JSON, nullable=True)

    # 可能的沟通意图
    communication_intent = Column(Text, nullable=True)

    # 温和回应建议列表
    # 格式：[{"style": "温柔版", "suggestion": "..."}]
    response_suggestions = Column(JSON, nullable=True)

    # 免责说明
    analysis_disclaimer = Column(Text, nullable=True)

    # ==================== 男生查看授权 ====================
    # 男生是否同意查看此解读
    boy_can_view = Column(Boolean, default=False)

    # 男生授权查看的时间
    boy_view_authorized_at = Column(DateTime, nullable=True)

    # 创建时间
    created_at = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<BoyWordsAnalysis(id={self.id}, boy_can_view={self.boy_can_view})>"
