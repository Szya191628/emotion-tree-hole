"""
男生话语分析相关的 Pydantic 模型
"""

from pydantic import BaseModel, Field
from typing import List


# ==================== 请求模型 ====================

class PartnerMessageAnalysisRequest(BaseModel):
    """男生话语分析请求"""
    message: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="男生说的原话"
    )
    context: str = Field(
        default="",
        max_length=1000,
        description="补充上下文（可选，如：我们刚刚因为他没有及时回复消息吵架了）"
    )


# ==================== 响应模型 ====================

class PartnerMessageAnalysisResponse(BaseModel):
    """男生话语分析响应"""
    surface_meaning: str = Field(
        ...,
        description="表面含义：他这句话表面上在表达什么"
    )
    possible_emotions: List[str] = Field(
        ...,
        description="可能的情绪：如 疲惫、压力、防御"
    )
    possible_needs: List[str] = Field(
        ...,
        description="可能的需求：如 需要休息、希望冲突暂停"
    )
    hidden_pressure: str = Field(
        ...,
        description="隐藏的压力：他可能正在经历什么"
    )
    intent_analysis: str = Field(
        ...,
        description="意图分析：这不一定代表他不在乎你..."
    )
    girlfriend_suggested_response: str = Field(
        ...,
        description="建议的女生回应：温和、不质问的回应方式"
    )
    conflict_risk_level: str = Field(
        ...,
        description="冲突风险等级：low / medium / high"
    )
    conflict_avoid_replies: List[str] = Field(
        ...,
        description="避免说的话：这些话可能会激化矛盾"
    )
