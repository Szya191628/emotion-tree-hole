"""
数据模型包

导入所有模型，确保 SQLAlchemy 能发现并创建对应的数据库表。
"""

from app.models.user import User
from app.models.couple import Couple
from app.models.emotion_session import EmotionSession
from app.models.emotion_message import EmotionMessage
from app.models.shared_card import SharedCard
from app.models.partner_style import PartnerStyleProfile
from app.models.boy_words_analysis import BoyWordsAnalysis

__all__ = [
    "User",
    "Couple",
    "EmotionSession",
    "EmotionMessage",
    "SharedCard",
    "PartnerStyleProfile",
    "BoyWordsAnalysis",
]
