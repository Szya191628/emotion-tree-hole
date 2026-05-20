"""
男生端情绪 API

提供男生端相关的接口：
- GET /api/partner/shared-cards - 获取分享的情绪卡片列表
- GET /api/partner/sessions/{session_id} - 获取会话详情
- GET /api/partner/sessions/{session_id}/advice - 获取沟通建议
- GET /api/partner/sessions/{session_id}/replies - 获取风格回复

所有接口都需要认证（需要携带 JWT Token）。
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.partner import (
    PartnerSessionResponse,
    PartnerAdviceResponse,
    StyleRepliesResponse,
    SharedCardListResponse,
)
from app.services.partner_service import (
    get_shared_cards,
    get_session_detail_for_partner,
    get_partner_advice,
    get_style_replies,
)

# 创建男生端路由组
router = APIRouter(prefix="/api/partner", tags=["男生端"])


@router.get(
    "/shared-cards",
    response_model=SharedCardListResponse,
    summary="获取分享的情绪卡片列表"
)
def list_shared_cards(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取男生收到的分享卡片列表

    只返回未撤回的分享卡片，包含：
    - 情绪标签
    - 摘要
    - 核心需求
    - 触发事件
    - 沟通建议
    - 风格回复
    """
    return get_shared_cards(db, current_user)


@router.get(
    "/sessions/{session_id}",
    response_model=PartnerSessionResponse,
    summary="获取会话详情"
)
def session_detail(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取会话详情

    权限要求：
    - session owner 可以查看
    - 被分享的用户可以查看
    - 其他用户不能查看
    """
    return get_session_detail_for_partner(db, current_user, session_id)


@router.get(
    "/sessions/{session_id}/advice",
    response_model=PartnerAdviceResponse,
    summary="获取沟通建议"
)
def partner_advice(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取男生沟通建议

    返回：
    - partner_advice: 总体建议
    - avoid_phrases: 避免说的话
    - comfort_strategy: 建议沟通步骤
    """
    return get_partner_advice(db, current_user, session_id)


@router.get(
    "/sessions/{session_id}/replies",
    response_model=StyleRepliesResponse,
    summary="获取风格回复"
)
def style_replies(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取不同风格的回复模板

    返回 4 种风格的回复：
    - gentle: 温柔安抚型
    - sincere: 真诚道歉型
    - humorous: 轻松幽默型
    - rational: 理性解释型
    """
    return get_style_replies(db, current_user, session_id)
