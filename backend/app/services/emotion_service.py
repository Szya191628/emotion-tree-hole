"""
女生端情绪服务

处理女生倾诉相关的业务逻辑，包括：
- 创建倾诉会话
- 发送消息并调用 LangGraph 图
- 生成情绪摘要
- 获取历史会话
- 获取会话详情
"""

import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.user import User
from app.models.couple import Couple
from app.models.emotion_session import EmotionSession
from app.models.emotion_message import EmotionMessage
from app.models.shared_card import SharedCard
from app.schemas.emotion import (
    CreateSessionRequest,
    SendMessageRequest,
    SendMessageResponse,
    MessageResponse,
    SessionResponse,
    SessionListResponse,
    SummaryResponse,
)
from app.agent.graph import emotion_graph


def create_session(db: Session, current_user: User, request: CreateSessionRequest) -> SessionResponse:
    """
    创建倾诉会话

    业务逻辑：
    1. 验证用户已绑定情侣
    2. 创建新的情绪会话
    3. 返回会话信息

    Args:
        db: 数据库会话
        current_user: 当前登录用户（女生）
        request: 创建会话请求

    Returns:
        会话信息

    Raises:
        HTTPException 400: 未绑定情侣
    """
    # 验证用户已绑定情侣
    couple = db.query(Couple).filter(
        (Couple.user_a_id == current_user.id) | (Couple.user_b_id == current_user.id),
        Couple.status == "active"
    ).first()

    if not couple:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请先绑定情侣关系"
        )

    # 创建新的情绪会话
    new_session = EmotionSession(
        id=str(uuid.uuid4()),
        couple_id=couple.id,
        owner_user_id=current_user.id,
        privacy_level=request.privacy_level,
        risk_level="low",
    )

    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    return SessionResponse.model_validate(new_session)


def send_message(
    db: Session,
    current_user: User,
    session_id: str,
    request: SendMessageRequest
) -> SendMessageResponse:
    """
    发送消息并调用 LangGraph 图

    业务逻辑：
    1. 验证会话存在且属于当前用户
    2. 保存用户消息到数据库
    3. 调用 LangGraph 图进行 AI 分析
    4. 保存 AI 回复到数据库
    5. 更新会话的情绪分析结果
    6. 返回 AI 回复

    Args:
        db: 数据库会话
        current_user: 当前登录用户（女生）
        session_id: 会话 ID
        request: 发送消息请求

    Returns:
        包含用户消息和 AI 回复的响应

    Raises:
        HTTPException 404: 会话不存在
        HTTPException 403: 无权访问
    """
    # 验证会话存在且属于当前用户
    session = db.query(EmotionSession).filter(
        EmotionSession.id == session_id,
        EmotionSession.owner_user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在或无权访问"
        )

    # 获取历史消息（用于 LangGraph 上下文）
    history_messages = db.query(EmotionMessage).filter(
        EmotionMessage.session_id == session_id
    ).order_by(EmotionMessage.created_at).all()

    # 构建消息历史格式
    messages_history = []
    for msg in history_messages:
        messages_history.append((msg.sender_type, msg.content))

    # 保存用户消息
    user_message = EmotionMessage(
        id=str(uuid.uuid4()),
        session_id=session_id,
        sender_type="user",
        content_type=request.content_type,
        content=request.content,
    )
    db.add(user_message)
    db.commit()

    # 调用 LangGraph 图
    initial_state = {
        "couple_id": session.couple_id,
        "session_id": session_id,
        "user_id": current_user.id,
        "role": current_user.gender_role,
        "raw_input": request.content,
        "input_type": request.content_type,
        "messages": messages_history,
        "emotion_labels": session.emotion_labels or [],
        "trigger_event": session.trigger_event or "",
        "core_need": session.core_need or "",
        "risk_level": session.risk_level or "low",
        "privacy_level": session.privacy_level or "private",
        "should_share": False,
        "summary_for_self": session.summary or "",
        "summary_for_partner": "",
        "avoid_replies": session.avoid_replies or [],
        "recommended_strategy": session.recommended_strategy or "",
        "boyfriend_style_profile": {},
        "suggested_reply": "",
        "error": None,
    }

    # 执行图
    result = emotion_graph.invoke(initial_state)

    # 从结果中获取 AI 回复
    ai_reply_content = ""
    if result.get("messages"):
        # 获取最后一条 AI 消息
        for msg in reversed(result["messages"]):
            if isinstance(msg, tuple) and msg[0] == "ai":
                ai_reply_content = msg[1]
                break
            elif hasattr(msg, "type") and msg.type == "ai":
                ai_reply_content = msg.content
                break

    # 如果没有获取到 AI 回复，使用默认回复
    if not ai_reply_content:
        ai_reply_content = "我在听你说，你愿意继续告诉我吗？"

    # 保存 AI 回复
    ai_message = EmotionMessage(
        id=str(uuid.uuid4()),
        session_id=session_id,
        sender_type="ai",
        content_type="text",
        content=ai_reply_content,
    )
    db.add(ai_message)

    # 更新会话的情绪分析结果
    session.emotion_labels = result.get("emotion_labels", [])
    session.trigger_event = result.get("trigger_event", "")
    session.core_need = result.get("core_need", "")
    session.risk_level = result.get("risk_level", "low")
    session.summary = result.get("summary_for_self", "")
    session.avoid_replies = result.get("avoid_replies", [])
    session.recommended_strategy = result.get("recommended_strategy", "")

    # S3 新增：保存男生沟通建议和风格回复
    session.partner_advice = result.get("partner_advice", "")
    session.avoid_phrases = result.get("avoid_phrases", [])
    session.comfort_strategy = result.get("comfort_strategy", [])
    session.style_replies = result.get("style_replies", {})

    session.updated_at = datetime.now()

    db.commit()
    db.refresh(user_message)
    db.refresh(ai_message)

    return SendMessageResponse(
        user_message=MessageResponse.model_validate(user_message),
        ai_reply=MessageResponse.model_validate(ai_message),
        emotion_labels=result.get("emotion_labels", []),
        risk_level=result.get("risk_level", "low"),
    )


def generate_summary(db: Session, current_user: User, session_id: str) -> SummaryResponse:
    """
    生成情绪摘要

    从会话中提取情绪分析结果，生成结构化摘要。

    Args:
        db: 数据库会话
        current_user: 当前登录用户（女生）
        session_id: 会话 ID

    Returns:
        摘要响应

    Raises:
        HTTPException 404: 会话不存在
    """
    # 验证会话存在且属于当前用户
    session = db.query(EmotionSession).filter(
        EmotionSession.id == session_id,
        EmotionSession.owner_user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在或无权访问"
        )

    # 如果会话还没有摘要，调用图生成
    if not session.summary:
        # 获取会话的所有消息
        messages = db.query(EmotionMessage).filter(
            EmotionMessage.session_id == session_id
        ).order_by(EmotionMessage.created_at).all()

        if messages:
            # 使用最后一条用户消息调用图
            last_user_message = None
            for msg in reversed(messages):
                if msg.sender_type == "user":
                    last_user_message = msg.content
                    break

            if last_user_message:
                # 构建消息历史
                messages_history = [(msg.sender_type, msg.content) for msg in messages]

                initial_state = {
                    "couple_id": session.couple_id,
                    "session_id": session_id,
                    "user_id": current_user.id,
                    "role": current_user.gender_role,
                    "raw_input": last_user_message,
                    "input_type": "text",
                    "messages": messages_history,
                    "emotion_labels": session.emotion_labels or [],
                    "trigger_event": session.trigger_event or "",
                    "core_need": session.core_need or "",
                    "risk_level": session.risk_level or "low",
                    "privacy_level": session.privacy_level or "private",
                    "should_share": False,
                    "summary_for_self": "",
                    "summary_for_partner": "",
                    "avoid_replies": [],
                    "recommended_strategy": "",
                    "boyfriend_style_profile": {},
                    "suggested_reply": "",
                    "error": None,
                }

                result = emotion_graph.invoke(initial_state)

                # 更新会话
                session.summary = result.get("summary_for_self", "")
                session.emotion_labels = result.get("emotion_labels", [])
                session.trigger_event = result.get("trigger_event", "")
                session.core_need = result.get("core_need", "")
                session.avoid_replies = result.get("avoid_replies", [])
                session.recommended_strategy = result.get("recommended_strategy", "")
                session.updated_at = datetime.now()
                db.commit()

    return SummaryResponse(
        summary_for_self=session.summary or "",
        summary_for_partner="",
        emotion_labels=session.emotion_labels or [],
        trigger_event=session.trigger_event or "",
        core_need=session.core_need or "",
        avoid_replies=session.avoid_replies or [],
        recommended_strategy=session.recommended_strategy or "",
    )


def get_sessions(db: Session, current_user: User) -> SessionListResponse:
    """
    获取历史会话列表

    Args:
        db: 数据库会话
        current_user: 当前登录用户

    Returns:
        会话列表
    """
    sessions = db.query(EmotionSession).filter(
        EmotionSession.owner_user_id == current_user.id
    ).order_by(EmotionSession.created_at.desc()).all()

    return SessionListResponse(
        sessions=[SessionResponse.model_validate(s) for s in sessions],
        total=len(sessions)
    )


def get_session_detail(db: Session, current_user: User, session_id: str) -> dict:
    """
    获取会话详情（含消息历史）

    Args:
        db: 数据库会话
        current_user: 当前登录用户
        session_id: 会话 ID

    Returns:
        会话详情和消息列表

    Raises:
        HTTPException 404: 会话不存在
    """
    session = db.query(EmotionSession).filter(
        EmotionSession.id == session_id,
        EmotionSession.owner_user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在或无权访问"
        )

    messages = db.query(EmotionMessage).filter(
        EmotionMessage.session_id == session_id
    ).order_by(EmotionMessage.created_at).all()

    return {
        "session": SessionResponse.model_validate(session),
        "messages": [MessageResponse.model_validate(m) for m in messages],
    }


def share_session(
    db: Session,
    current_user: User,
    session_id: str,
    share_type: str
) -> dict:
    """
    分享会话给男生

    业务逻辑：
    1. 验证会话存在且属于当前用户
    2. 验证用户已绑定情侣
    3. 验证分享类型合法
    4. 检查是否已经分享过（同一会话同一类型不重复创建）
    5. 创建分享卡片
    6. 更新会话的隐私级别

    Args:
        db: 数据库会话
        current_user: 当前登录用户（女生）
        session_id: 会话 ID
        share_type: 分享类型（summary / partial / full）

    Returns:
        分享卡片信息

    Raises:
        HTTPException 404: 会话不存在
        HTTPException 400: 未绑定情侣或分享类型不合法
    """
    # 验证分享类型
    valid_share_types = ["summary", "partial", "full"]
    if share_type not in valid_share_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"分享类型只能是 {', '.join(valid_share_types)}"
        )

    # 验证会话存在且属于当前用户
    session = db.query(EmotionSession).filter(
        EmotionSession.id == session_id,
        EmotionSession.owner_user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在或无权访问"
        )

    # 验证用户已绑定情侣
    couple = db.query(Couple).filter(
        (Couple.user_a_id == current_user.id) | (Couple.user_b_id == current_user.id),
        Couple.status == "active"
    ).first()

    if not couple:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请先绑定情侣关系"
        )

    # 获取对方用户 ID
    partner_id = couple.user_b_id if couple.user_a_id == current_user.id else couple.user_a_id

    # 检查是否已经有未撤回的分享
    existing_share = db.query(SharedCard).filter(
        SharedCard.session_id == session_id,
        SharedCard.from_user_id == current_user.id,
        SharedCard.revoked == False
    ).first()

    if existing_share:
        # 如果已存在相同类型的分享，直接返回
        if existing_share.share_type == share_type:
            return {
                "id": existing_share.id,
                "session_id": existing_share.session_id,
                "from_user_id": existing_share.from_user_id,
                "to_user_id": existing_share.to_user_id,
                "share_type": existing_share.share_type,
                "visible_content": existing_share.visible_content,
                "revoked": existing_share.revoked,
                "created_at": existing_share.created_at,
                "message": "已经分享过了"
            }
        # 如果类型不同，更新分享类型和内容
        existing_share.share_type = share_type
        existing_share.visible_content = _generate_visible_content(session, share_type)
        db.commit()
        db.refresh(existing_share)
        return {
            "id": existing_share.id,
            "session_id": existing_share.session_id,
            "from_user_id": existing_share.from_user_id,
            "to_user_id": existing_share.to_user_id,
            "share_type": existing_share.share_type,
            "visible_content": existing_share.visible_content,
            "revoked": existing_share.revoked,
            "created_at": existing_share.created_at,
            "message": "分享类型已更新"
        }

    # 生成男生可见的内容
    visible_content = _generate_visible_content(session, share_type)

    # 创建分享卡片
    new_share = SharedCard(
        id=str(uuid.uuid4()),
        session_id=session_id,
        from_user_id=current_user.id,
        to_user_id=partner_id,
        share_type=share_type,
        visible_content=visible_content,
        revoked=False,
    )

    db.add(new_share)

    # 更新会话的隐私级别
    privacy_level_map = {
        "summary": "summary_shared",
        "partial": "partial_shared",
        "full": "full_shared",
    }
    session.privacy_level = privacy_level_map.get(share_type, "private")
    session.updated_at = datetime.now()

    db.commit()
    db.refresh(new_share)

    return {
        "id": new_share.id,
        "session_id": new_share.session_id,
        "from_user_id": new_share.from_user_id,
        "to_user_id": new_share.to_user_id,
        "share_type": new_share.share_type,
        "visible_content": new_share.visible_content,
        "revoked": new_share.revoked,
        "created_at": new_share.created_at,
        "message": "分享成功"
    }


def revoke_share(
    db: Session,
    current_user: User,
    session_id: str
) -> dict:
    """
    撤回分享

    业务逻辑：
    1. 验证会话存在且属于当前用户
    2. 查找该会话的未撤回分享
    3. 将分享标记为已撤回
    4. 将会话隐私级别改回 private

    Args:
        db: 数据库会话
        current_user: 当前登录用户（女生）
        session_id: 会话 ID

    Returns:
        撤回结果

    Raises:
        HTTPException 404: 会话不存在或无分享记录
    """
    # 验证会话存在且属于当前用户
    session = db.query(EmotionSession).filter(
        EmotionSession.id == session_id,
        EmotionSession.owner_user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在或无权访问"
        )

    # 查找未撤回的分享
    share = db.query(SharedCard).filter(
        SharedCard.session_id == session_id,
        SharedCard.from_user_id == current_user.id,
        SharedCard.revoked == False
    ).first()

    if not share:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="没有找到可撤回的分享记录"
        )

    # 标记为已撤回
    share.revoked = True

    # 将会话隐私级别改回 private
    session.privacy_level = "private"
    session.updated_at = datetime.now()

    db.commit()

    return {
        "message": "撤回成功",
        "session_id": session_id,
        "revoked": True
    }


def get_share_status(
    db: Session,
    current_user: User,
    session_id: str
) -> dict:
    """
    获取分享状态

    Args:
        db: 数据库会话
        current_user: 当前登录用户
        session_id: 会话 ID

    Returns:
        分享状态信息
    """
    # 验证会话存在且属于当前用户
    session = db.query(EmotionSession).filter(
        EmotionSession.id == session_id,
        EmotionSession.owner_user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在或无权访问"
        )

    # 查找未撤回的分享
    share = db.query(SharedCard).filter(
        SharedCard.session_id == session_id,
        SharedCard.from_user_id == current_user.id,
        SharedCard.revoked == False
    ).first()

    if share:
        return {
            "is_shared": True,
            "share_info": {
                "id": share.id,
                "session_id": share.session_id,
                "from_user_id": share.from_user_id,
                "to_user_id": share.to_user_id,
                "share_type": share.share_type,
                "visible_content": share.visible_content,
                "revoked": share.revoked,
                "created_at": share.created_at,
            }
        }

    return {
        "is_shared": False,
        "share_info": None
    }


def _generate_visible_content(session: EmotionSession, share_type: str) -> str:
    """
    根据分享类型生成男生可见的内容

    Args:
        session: 情绪会话
        share_type: 分享类型

    Returns:
        男生可见的内容文本
    """
    if share_type == "summary":
        # 只分享摘要
        parts = []
        if session.emotion_labels:
            parts.append(f"情绪标签：{', '.join(session.emotion_labels)}")
        if session.summary:
            parts.append(f"情绪摘要：{session.summary}")
        if session.core_need:
            parts.append(f"核心需求：{session.core_need}")
        if session.trigger_event:
            parts.append(f"触发事件：{session.trigger_event}")
        return "\n".join(parts) if parts else "暂无摘要信息"

    elif share_type == "partial":
        # 分享部分内容（摘要 + 部分消息）
        parts = []
        if session.emotion_labels:
            parts.append(f"情绪标签：{', '.join(session.emotion_labels)}")
        if session.summary:
            parts.append(f"情绪摘要：{session.summary}")
        if session.core_need:
            parts.append(f"核心需求：{session.core_need}")
        if session.trigger_event:
            parts.append(f"触发事件：{session.trigger_event}")
        if session.recommended_strategy:
            parts.append(f"建议策略：{session.recommended_strategy}")
        return "\n".join(parts) if parts else "暂无内容"

    elif share_type == "full":
        # 分享完整内容
        parts = []
        if session.emotion_labels:
            parts.append(f"情绪标签：{', '.join(session.emotion_labels)}")
        if session.summary:
            parts.append(f"情绪摘要：{session.summary}")
        if session.core_need:
            parts.append(f"核心需求：{session.core_need}")
        if session.trigger_event:
            parts.append(f"触发事件：{session.trigger_event}")
        if session.recommended_strategy:
            parts.append(f"建议策略：{session.recommended_strategy}")
        if session.avoid_replies:
            parts.append(f"避免说的话：{', '.join(session.avoid_replies)}")
        return "\n".join(parts) if parts else "暂无内容"

    return ""
