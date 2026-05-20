"""
女生端情绪 API

提供女生倾诉相关的接口：
- POST /api/emotion/sessions - 创建倾诉会话
- POST /api/emotion/sessions/{session_id}/messages - 发送消息
- POST /api/emotion/sessions/{session_id}/summary - 生成摘要
- GET /api/emotion/sessions - 获取历史会话列表
- GET /api/emotion/sessions/{session_id} - 获取会话详情

所有接口都需要认证（需要携带 JWT Token）。
用户只能访问自己的会话。
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.emotion import (
    CreateSessionRequest,
    SendMessageRequest,
    SendMessageResponse,
    SessionResponse,
    SessionListResponse,
    SummaryResponse,
    ShareRequest,
    ShareResponse,
    ShareStatusResponse,
)
from app.services.emotion_service import (
    create_session,
    send_message,
    generate_summary,
    get_sessions,
    get_session_detail,
    share_session,
    revoke_share,
    get_share_status,
)

# 创建女生端路由组
router = APIRouter(prefix="/api/emotion", tags=["女生端"])


@router.post("/sessions", response_model=SessionResponse, summary="创建倾诉会话")
def create(
    request: CreateSessionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建倾诉会话

    - **privacy_level**: 隐私级别（private / summary / partial / full）

    创建成功后返回会话 ID，后续消息都发送到这个会话中。
    """
    return create_session(db, current_user, request)


@router.post(
    "/sessions/{session_id}/messages",
    response_model=SendMessageResponse,
    summary="发送消息"
)
def send(
    session_id: str,
    request: SendMessageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    发送消息并获取 AI 回复

    - **session_id**: 会话 ID
    - **content**: 消息内容

    AI 会先进行风险检测，然后分析情绪并生成共情回复。
    """
    return send_message(db, current_user, session_id, request)


@router.post(
    "/sessions/{session_id}/summary",
    response_model=SummaryResponse,
    summary="生成情绪摘要"
)
def summary(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    生成情绪摘要

    从会话中提取情绪分析结果，生成结构化摘要：
    - 女生自用摘要
    - 男生可见摘要
    - 情绪标签
    - 触发事件
    - 核心需求
    - 不建议说的话
    - 推荐回复策略
    """
    return generate_summary(db, current_user, session_id)


@router.get("/sessions", response_model=SessionListResponse, summary="获取历史会话列表")
def list_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取历史会话列表

    返回当前用户的所有倾诉会话，按创建时间倒序排列。
    """
    return get_sessions(db, current_user)


@router.get("/sessions/{session_id}", summary="获取会话详情")
def detail(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取会话详情

    返回会话信息和完整的消息历史。
    """
    return get_session_detail(db, current_user, session_id)


@router.post(
    "/sessions/{session_id}/share",
    response_model=ShareResponse,
    summary="分享给男生"
)
def share(
    session_id: str,
    request: ShareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    分享会话给男生

    - **session_id**: 会话 ID
    - **share_type**: 分享类型（summary / partial / full）

    分享类型说明：
    - **summary**: 只分享情绪标签、摘要、核心需求、触发事件
    - **partial**: 分享摘要 + 部分消息（含建议策略）
    - **full**: 分享完整内容（含避免说的话）

    业务规则：
    - 同一会话同一类型不重复创建，直接返回已有分享
    - 同一会话不同类型会更新分享类型和内容
    - 分享后会话隐私级别会相应更新
    """
    return share_session(db, current_user, session_id, request.share_type)


@router.delete(
    "/sessions/{session_id}/share",
    summary="撤回分享"
)
def revoke(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    撤回分享给男生的内容

    - **session_id**: 会话 ID

    撤回后：
    - 分享卡片标记为已撤回
    - 会话隐私级别恢复为 private
    """
    return revoke_share(db, current_user, session_id)


@router.get(
    "/sessions/{session_id}/share/status",
    response_model=ShareStatusResponse,
    summary="获取分享状态"
)
def share_status(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取会话的分享状态

    - **session_id**: 会话 ID

    返回：
    - **is_shared**: 是否已分享
    - **share_info**: 分享信息（如果已分享）
    """
    return get_share_status(db, current_user, session_id)
