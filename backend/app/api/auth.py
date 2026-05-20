"""
认证 API

提供用户注册和登录接口：
- POST /api/auth/register - 用户注册
- POST /api/auth/login - 用户登录
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.auth import UserRegisterRequest, UserLoginRequest, TokenResponse
from app.services.auth_service import register_user, login_user

# 创建认证路由组
# prefix="/api/auth" 表示所有路由都以 /api/auth 开头
# tags=["认证"] 用于 Swagger 文档分组
router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/register", response_model=TokenResponse, summary="用户注册")
def register(
    request: UserRegisterRequest,
    db: Session = Depends(get_db)
):
    """
    用户注册接口

    - **nickname**: 用户昵称（2-50 个字符，不能重复）
    - **password**: 密码（6-50 个字符）
    - **gender_role**: 角色（girlfriend / boyfriend）

    注册成功后返回 JWT Token，后续请求需要在 Header 中携带：
    ```
    Authorization: Bearer <token>
    ```
    """
    return register_user(db, request)


@router.post("/login", response_model=TokenResponse, summary="用户登录")
def login(
    request: UserLoginRequest,
    db: Session = Depends(get_db)
):
    """
    用户登录接口

    - **nickname**: 用户昵称
    - **password**: 密码

    登录成功后返回 JWT Token。
    """
    return login_user(db, request)
