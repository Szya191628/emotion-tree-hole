"""
情侣关系 API

提供情侣绑定/解绑接口：
- POST /api/couples/bind - 绑定情侣
- DELETE /api/couples/unbind - 解绑情侣
- GET /api/couples/status - 查询绑定状态

所有接口都需要认证（需要携带 JWT Token）。
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.couple import CoupleBindRequest, CoupleResponse, CoupleStatusResponse
from app.services.couple_service import bind_couple, unbind_couple, get_couple_status

# 创建情侣路由组
router = APIRouter(prefix="/api/couples", tags=["情侣关系"])


@router.post("/bind", response_model=CoupleResponse, summary="绑定情侣")
def bind(
    request: CoupleBindRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    绑定情侣接口

    - **partner_id**: 对方的用户 ID

    注意：
    - 不能和自己绑定
    - 双方角色必须不同（一个 girlfriend，一个 boyfriend）
    - 每人只能绑定一个情侣关系
    """
    return bind_couple(db, current_user, request)


@router.delete("/unbind", summary="解绑情侣")
def unbind(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    解绑情侣接口

    解绑后，双方的情侣关系状态变为 unbound。
    """
    return unbind_couple(db, current_user)


@router.get("/status", response_model=CoupleStatusResponse, summary="查询绑定状态")
def status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    查询情侣绑定状态

    返回：
    - is_bound: 是否已绑定
    - couple: 情侣关系信息（如果已绑定）
    - partner: 对方用户信息（如果已绑定）
    """
    return get_couple_status(db, current_user)
