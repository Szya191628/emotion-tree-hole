"""
情侣关系服务

处理情侣绑定和解绑的业务逻辑，包括：
- 发起绑定
- 解绑
- 查询绑定状态
"""

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.user import User
from app.models.couple import Couple
from app.schemas.couple import CoupleBindRequest, CoupleResponse, CoupleStatusResponse


def bind_couple(db: Session, current_user: User, request: CoupleBindRequest) -> CoupleResponse:
    """
    情侣绑定

    业务逻辑：
    1. 验证对方用户存在
    2. 验证不能和自己绑定
    3. 验证双方角色不同（一个 girlfriend，一个 boyfriend）
    4. 检查是否已经绑定
    5. 创建绑定关系（状态为 active）

    Args:
        db: 数据库会话
        current_user: 当前登录用户
        request: 绑定请求数据

    Returns:
        情侣关系信息

    Raises:
        HTTPException 400: 各种验证失败
    """
    # 验证对方用户存在
    partner = db.query(User).filter(User.id == request.partner_id).first()
    if not partner:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="对方用户不存在"
        )

    # 验证不能和自己绑定
    if current_user.id == request.partner_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能和自己绑定"
        )

    # 验证双方角色不同
    if current_user.gender_role == partner.gender_role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="情侣绑定需要一个 girlfriend 和一个 boyfriend"
        )

    # 检查当前用户是否已经绑定
    existing_couple = db.query(Couple).filter(
        (Couple.user_a_id == current_user.id) | (Couple.user_b_id == current_user.id),
        Couple.status == "active"
    ).first()
    if existing_couple:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="您已经绑定过了，请先解绑再重新绑定"
        )

    # 检查对方是否已经绑定
    partner_couple = db.query(Couple).filter(
        (Couple.user_a_id == partner.id) | (Couple.user_b_id == partner.id),
        Couple.status == "active"
    ).first()
    if partner_couple:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="对方已经绑定过了"
        )

    # 创建绑定关系
    new_couple = Couple(
        user_a_id=current_user.id,
        user_b_id=partner.id,
        status="active"
    )

    db.add(new_couple)
    db.commit()
    db.refresh(new_couple)

    return CoupleResponse.model_validate(new_couple)


def unbind_couple(db: Session, current_user: User) -> dict:
    """
    情侣解绑

    业务逻辑：
    1. 查找当前用户的情侣关系
    2. 将状态改为 unbound

    Args:
        db: 数据库会话
        current_user: 当前登录用户

    Returns:
        解绑成功消息

    Raises:
        HTTPException 400: 未绑定
    """
    # 查找当前用户的情侣关系
    couple = db.query(Couple).filter(
        (Couple.user_a_id == current_user.id) | (Couple.user_b_id == current_user.id),
        Couple.status == "active"
    ).first()

    if not couple:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="您还没有绑定情侣关系"
        )

    # 将状态改为 unbound
    couple.status = "unbound"
    db.commit()

    return {"message": "解绑成功"}


def get_couple_status(db: Session, current_user: User) -> CoupleStatusResponse:
    """
    查询情侣绑定状态

    Args:
        db: 数据库会话
        current_user: 当前登录用户

    Returns:
        情侣状态信息
    """
    # 查找当前用户的情侣关系
    couple = db.query(Couple).filter(
        (Couple.user_a_id == current_user.id) | (Couple.user_b_id == current_user.id),
        Couple.status == "active"
    ).first()

    if not couple:
        return CoupleStatusResponse(is_bound=False, couple=None, partner=None)

    # 获取对方用户信息
    partner_id = couple.user_b_id if couple.user_a_id == current_user.id else couple.user_a_id
    partner = db.query(User).filter(User.id == partner_id).first()

    return CoupleStatusResponse(
        is_bound=True,
        couple=CoupleResponse.model_validate(couple),
        partner={
            "id": partner.id,
            "nickname": partner.nickname,
            "gender_role": partner.gender_role
        }
    )
