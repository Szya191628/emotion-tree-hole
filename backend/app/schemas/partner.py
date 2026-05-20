"""
男生端相关的 Pydantic 模型

定义男生端情绪卡片、沟通建议、风格回复等请求和响应数据结构。
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


# ==================== 响应模型 ====================

class PartnerSessionResponse(BaseModel):
    """男生查看分享会话的响应"""
    id: str = Field(..., description="会话 ID")
    couple_id: str = Field(..., description="情侣关系 ID")
    owner_user_id: str = Field(..., description="倾诉者 ID（女生）")
    privacy_level: str = Field(..., description="隐私级别")
    risk_level: str = Field(default="low", description="风险等级")

    # 情绪分析结果
    emotion_labels: Optional[List[str]] = Field(None, description="情绪标签")
    summary: Optional[str] = Field(None, description="AI 摘要")
    trigger_event: Optional[str] = Field(None, description="触发事件")
    core_need: Optional[str] = Field(None, description="核心需求")

    # 男生沟通建议
    partner_advice: Optional[str] = Field(None, description="男生沟通建议")
    avoid_phrases: Optional[List[str]] = Field(None, description="避免说的话")
    comfort_strategy: Optional[List[str]] = Field(None, description="建议沟通步骤")

    # 不同风格回复
    style_replies: Optional[Dict[str, str]] = Field(None, description="不同风格回复")

    created_at: Optional[datetime] = Field(None, description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        from_attributes = True


class PartnerAdviceResponse(BaseModel):
    """男生沟通建议响应"""
    partner_advice: str = Field(..., description="男生沟通建议")
    avoid_phrases: List[str] = Field(default_factory=list, description="避免说的话")
    comfort_strategy: List[str] = Field(default_factory=list, description="建议沟通步骤")


class StyleRepliesResponse(BaseModel):
    """风格回复响应"""
    style_replies: Dict[str, str] = Field(
        default_factory=dict,
        description="不同风格回复 {'gentle': '...', 'sincere': '...', 'humorous': '...', 'rational': '...'}"
    )


class SharedCardListResponse(BaseModel):
    """分享卡片列表响应"""
    cards: List[PartnerSessionResponse] = Field(..., description="分享卡片列表")
    total: int = Field(..., description="总数")
