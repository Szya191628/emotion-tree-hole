"""
情侣关系相关的 Pydantic 模型

定义情侣绑定/解绑的请求和响应数据结构。
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ==================== 请求模型 ====================

class CoupleBindRequest(BaseModel):
    """情侣绑定请求"""
    partner_id: str = Field(..., description="对方的用户 ID")


# ==================== 响应模型 ====================

class CoupleResponse(BaseModel):
    """情侣关系响应"""
    id: str = Field(..., description="情侣关系 ID")
    user_a_id: str = Field(..., description="用户 A 的 ID")
    user_b_id: str = Field(..., description="用户 B 的 ID")
    status: str = Field(..., description="关系状态：pending / active / unbound")
    created_at: Optional[datetime] = Field(None, description="创建时间")

    class Config:
        from_attributes = True


class CoupleStatusResponse(BaseModel):
    """情侣状态响应"""
    is_bound: bool = Field(..., description="是否已绑定")
    couple: Optional[CoupleResponse] = Field(None, description="情侣关系信息")
    partner: Optional[dict] = Field(None, description="对方用户信息")
