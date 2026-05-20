"""
男生端情绪服务

处理男生端相关的业务逻辑，包括：
- 获取分享的情绪卡片列表
- 获取卡片详情（含 AI 建议）
- 获取沟通建议
- 获取风格回复
"""

from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.user import User
from app.models.couple import Couple
from app.models.emotion_session import EmotionSession
from app.models.shared_card import SharedCard
from app.schemas.partner import (
    PartnerSessionResponse,
    PartnerAdviceResponse,
    StyleRepliesResponse,
    SharedCardListResponse,
)


def get_shared_cards(db: Session, current_user: User) -> SharedCardListResponse:
    """
    获取男生收到的分享卡片列表

    只查询 shared_cards 中 to_user_id=自己 且 revoked=false 的记录。

    Args:
        db: 数据库会话
        current_user: 当前登录用户（男生）

    Returns:
        分享卡片列表
    """
    # 查询未撤回的分享卡片
    shared_cards = db.query(SharedCard).filter(
        SharedCard.to_user_id == current_user.id,
        SharedCard.revoked == False
    ).order_by(SharedCard.created_at.desc()).all()

    cards = []
    for card in shared_cards:
        # 获取对应的会话
        session = db.query(EmotionSession).filter(
            EmotionSession.id == card.session_id
        ).first()

        if session:
            cards.append(PartnerSessionResponse(
                id=session.id,
                couple_id=session.couple_id,
                owner_user_id=session.owner_user_id,
                privacy_level=session.privacy_level,
                risk_level=session.risk_level or "low",
                emotion_labels=session.emotion_labels or [],
                summary=session.summary or "",
                trigger_event=session.trigger_event or "",
                core_need=session.core_need or "",
                partner_advice=session.partner_advice or "",
                avoid_phrases=session.avoid_phrases or [],
                comfort_strategy=session.comfort_strategy or [],
                style_replies=session.style_replies or {},
                created_at=session.created_at,
                updated_at=session.updated_at,
            ))

    return SharedCardListResponse(
        cards=cards,
        total=len(cards)
    )


def get_session_detail_for_partner(
    db: Session,
    current_user: User,
    session_id: str
) -> PartnerSessionResponse:
    """
    男生查看分享会话的详情

    权限要求：
    - 用户必须登录
    - session owner 可以查看
    - 被分享的 shared_user_id 可以查看
    - 其他用户不能查看
    - 如果 session 未分享，则非 owner 不能查看

    Args:
        db: 数据库会话
        current_user: 当前登录用户
        session_id: 会话 ID

    Returns:
        会话详情

    Raises:
        HTTPException 404: 会话不存在
        HTTPException 403: 无权访问
    """
    # 查询会话
    session = db.query(EmotionSession).filter(
        EmotionSession.id == session_id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )

    # 检查权限：owner 可以查看
    if session.owner_user_id == current_user.id:
        return _build_session_response(session)

    # 检查权限：被分享的用户可以查看
    share = db.query(SharedCard).filter(
        SharedCard.session_id == session_id,
        SharedCard.to_user_id == current_user.id,
        SharedCard.revoked == False
    ).first()

    if not share:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此会话"
        )

    return _build_session_response(session)


def get_partner_advice(
    db: Session,
    current_user: User,
    session_id: str
) -> PartnerAdviceResponse:
    """
    获取男生沟通建议

    Args:
        db: 数据库会话
        current_user: 当前登录用户（男生）
        session_id: 会话 ID

    Returns:
        沟通建议

    Raises:
        HTTPException 404: 会话不存在
        HTTPException 403: 无权访问
    """
    # 验证权限
    session = _verify_partner_access(db, current_user, session_id)

    return PartnerAdviceResponse(
        partner_advice=session.partner_advice or "",
        avoid_phrases=session.avoid_phrases or [],
        comfort_strategy=session.comfort_strategy or [],
    )


def get_style_replies(
    db: Session,
    current_user: User,
    session_id: str
) -> StyleRepliesResponse:
    """
    获取风格回复

    Args:
        db: 数据库会话
        current_user: 当前登录用户（男生）
        session_id: 会话 ID

    Returns:
        风格回复

    Raises:
        HTTPException 404: 会话不存在
        HTTPException 403: 无权访问
    """
    # 验证权限
    session = _verify_partner_access(db, current_user, session_id)

    return StyleRepliesResponse(
        style_replies=session.style_replies or {}
    )


def _verify_partner_access(
    db: Session,
    current_user: User,
    session_id: str
) -> EmotionSession:
    """
    验证男生是否有权访问会话

    Args:
        db: 数据库会话
        current_user: 当前登录用户
        session_id: 会话 ID

    Returns:
        会话对象

    Raises:
        HTTPException 404: 会话不存在
        HTTPException 403: 无权访问
    """
    # 查询会话
    session = db.query(EmotionSession).filter(
        EmotionSession.id == session_id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )

    # 检查权限：owner 可以查看
    if session.owner_user_id == current_user.id:
        return session

    # 检查权限：被分享的用户可以查看
    share = db.query(SharedCard).filter(
        SharedCard.session_id == session_id,
        SharedCard.to_user_id == current_user.id,
        SharedCard.revoked == False
    ).first()

    if not share:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此会话"
        )

    return session


def _build_session_response(session: EmotionSession) -> PartnerSessionResponse:
    """
    构建会话响应

    Args:
        session: 会话对象

    Returns:
        会话响应
    """
    return PartnerSessionResponse(
        id=session.id,
        couple_id=session.couple_id,
        owner_user_id=session.owner_user_id,
        privacy_level=session.privacy_level,
        risk_level=session.risk_level or "low",
        emotion_labels=session.emotion_labels or [],
        summary=session.summary or "",
        trigger_event=session.trigger_event or "",
        core_need=session.core_need or "",
        partner_advice=session.partner_advice or "",
        avoid_phrases=session.avoid_phrases or [],
        comfort_strategy=session.comfort_strategy or [],
        style_replies=session.style_replies or {},
        created_at=session.created_at,
        updated_at=session.updated_at,
    )
