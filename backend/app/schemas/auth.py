"""
认证相关的 Pydantic 模型

定义请求和响应的数据结构，包括：
- 用户注册请求
- 用户登录请求
- Token 响应
- 用户信息响应

Pydantic 模型会自动验证请求数据的类型和格式。
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ==================== 请求模型 ====================

class UserRegisterRequest(BaseModel):
    """用户注册请求"""
    nickname: str = Field(..., min_length=2, max_length=50, description="用户昵称")
    password: str = Field(..., min_length=6, max_length=50, description="密码")
    gender_role: str = Field(..., description="角色：girlfriend / boyfriend")


class UserLoginRequest(BaseModel):
    """用户登录请求"""
    nickname: str = Field(..., description="用户昵称")
    password: str = Field(..., description="密码")


# ==================== 响应模型 ====================

class TokenResponse(BaseModel):
    """Token 响应"""
    access_token: str = Field(..., description="JWT Token")
    token_type: str = Field(default="bearer", description="Token 类型")
    user_id: str = Field(..., description="用户 ID")
    nickname: str = Field(..., description="用户昵称")
    gender_role: str = Field(..., description="用户角色")


class UserInfoResponse(BaseModel):
    """用户信息响应"""
    id: str = Field(..., description="用户 ID")
    nickname: str = Field(..., description="用户昵称")
    gender_role: str = Field(..., description="用户角色")
    created_at: Optional[datetime] = Field(None, description="创建时间")

    class Config:
        # 允许从 SQLAlchemy 模型对象创建响应
        from_attributes = True
