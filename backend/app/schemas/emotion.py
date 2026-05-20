"""
女生端情绪相关的 Pydantic 模型

定义情绪倾诉相关的请求和响应数据结构。
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# ==================== 请求模型 ====================

class CreateSessionRequest(BaseModel):
    """创建倾诉会话请求"""
    privacy_level: str = Field(
        default="private",
        description="隐私级别：private / summary / partial / full"
    )


class SendMessageRequest(BaseModel):
    """发送消息请求"""
    content: str = Field(..., min_length=1, max_length=2000, description="消息内容")
    content_type: str = Field(default="text", description="内容类型：text")


# ==================== 响应模型 ====================

class MessageResponse(BaseModel):
    """消息响应"""
    id: str = Field(..., description="消息 ID")
    sender_type: str = Field(..., description="发送者：user / ai")
    content: str = Field(..., description="消息内容")
    content_type: str = Field(default="text", description="内容类型")
    created_at: Optional[datetime] = Field(None, description="创建时间")

    class Config:
        from_attributes = True


class SessionResponse(BaseModel):
    """会话响应"""
    id: str = Field(..., description="会话 ID")
    couple_id: str = Field(..., description="情侣关系 ID")
    owner_user_id: str = Field(..., description="倾诉者 ID")
    privacy_level: str = Field(..., description="隐私级别")
    risk_level: str = Field(default="low", description="风险等级")
    emotion_labels: Optional[List[str]] = Field(None, description="情绪标签")
    summary: Optional[str] = Field(None, description="AI 摘要")
    created_at: Optional[datetime] = Field(None, description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        from_attributes = True


class SendMessageResponse(BaseModel):
    """发送消息后的响应"""
    user_message: MessageResponse = Field(..., description="用户消息")
    ai_reply: MessageResponse = Field(..., description="AI 回复")
    emotion_labels: List[str] = Field(default_factory=list, description="情绪标签")
    risk_level: str = Field(default="low", description="风险等级")


class SummaryResponse(BaseModel):
    """摘要响应"""
    summary_for_self: str = Field(..., description="女生自用摘要")
    summary_for_partner: str = Field(..., description="男生可见摘要")
    emotion_labels: List[str] = Field(default_factory=list, description="情绪标签")
    trigger_event: str = Field(default="", description="触发事件")
    core_need: str = Field(default="", description="核心需求")
    avoid_replies: List[str] = Field(default_factory=list, description="不建议说的话")
    recommended_strategy: str = Field(default="", description="推荐回复策略")


class SessionListResponse(BaseModel):
    """会话列表响应"""
    sessions: List[SessionResponse] = Field(..., description="会话列表")
    total: int = Field(..., description="总数")


# ==================== 分享相关模型 ====================

class ShareRequest(BaseModel):
    """分享给男生请求"""
    share_type: str = Field(
        ...,
        description="分享类型：summary / partial / full"
    )


class ShareResponse(BaseModel):
    """分享响应"""
    id: str = Field(..., description="分享卡片 ID")
    session_id: str = Field(..., description="会话 ID")
    from_user_id: str = Field(..., description="分享者 ID")
    to_user_id: str = Field(..., description="接收者 ID")
    share_type: str = Field(..., description="分享类型")
    visible_content: Optional[str] = Field(None, description="男生可见内容")
    revoked: bool = Field(default=False, description="是否已撤回")
    created_at: Optional[datetime] = Field(None, description="创建时间")

    class Config:
        from_attributes = True


class ShareStatusResponse(BaseModel):
    """分享状态响应"""
    is_shared: bool = Field(..., description="是否已分享")
    share_info: Optional[ShareResponse] = Field(None, description="分享信息")
