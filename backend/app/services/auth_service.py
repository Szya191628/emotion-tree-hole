"""
认证服务

处理用户注册和登录的业务逻辑，包括：
- 检查用户是否已存在
- 创建新用户
- 验证密码
- 生成 JWT Token
"""

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.user import User
from app.schemas.auth import UserRegisterRequest, UserLoginRequest, TokenResponse
from app.core.security import hash_password, verify_password, create_access_token


def register_user(db: Session, request: UserRegisterRequest) -> TokenResponse:
    """
    用户注册

    业务逻辑：
    1. 检查昵称是否已被占用
    2. 验证角色是否合法
    3. 创建新用户（密码加密存储）
    4. 生成 JWT Token 并返回

    Args:
        db: 数据库会话
        request: 注册请求数据

    Returns:
        Token 响应（包含 Token 和用户信息）

    Raises:
        HTTPException 400: 昵称已被占用或角色不合法
    """
    # 检查昵称是否已被占用
    existing_user = db.query(User).filter(User.nickname == request.nickname).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该昵称已被占用，请换一个昵称"
        )

    # 验证角色是否合法
    if request.gender_role not in ["girlfriend", "boyfriend"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="角色只能是 girlfriend 或 boyfriend"
        )

    # 创建新用户
    # 密码使用 bcrypt 加密存储，不保存明文密码
    new_user = User(
        nickname=request.nickname,
        password_hash=hash_password(request.password),
        gender_role=request.gender_role
    )

    # 保存到数据库
    db.add(new_user)
    db.commit()
    db.refresh(new_user)  # 刷新以获取数据库生成的字段（如 id、created_at）

    # 生成 JWT Token
    access_token = create_access_token(data={"sub": new_user.id})

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user_id=new_user.id,
        nickname=new_user.nickname,
        gender_role=new_user.gender_role
    )


def login_user(db: Session, request: UserLoginRequest) -> TokenResponse:
    """
    用户登录

    业务逻辑：
    1. 根据昵称查找用户
    2. 验证密码是否正确
    3. 生成 JWT Token 并返回

    Args:
        db: 数据库会话
        request: 登录请求数据

    Returns:
        Token 响应（包含 Token 和用户信息）

    Raises:
        HTTPException 401: 昵称或密码错误
    """
    # 根据昵称查找用户
    user = db.query(User).filter(User.nickname == request.nickname).first()

    # 验证用户是否存在且密码正确
    # 为了安全，不告诉用户是"昵称不存在"还是"密码错误"，统一返回相同提示
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="昵称或密码错误"
        )

    # 生成 JWT Token
    access_token = create_access_token(data={"sub": user.id})

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        nickname=user.nickname,
        gender_role=user.gender_role
    )
