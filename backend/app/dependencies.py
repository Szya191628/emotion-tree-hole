"""
公共依赖函数

提供 FastAPI 依赖注入函数，包括：
- get_current_user: 从 JWT Token 中解析当前用户

依赖注入是 FastAPI 的核心特性之一，
通过 Depends() 函数可以在路由处理函数中自动获取依赖的资源。
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.security import decode_access_token
from app.models.user import User

# 创建 HTTP Bearer 认证方案
# 这会自动从请求头的 Authorization 字段中提取 Token
# 格式：Authorization: Bearer <token>
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    从 JWT Token 中解析当前登录用户

    这个函数用作 FastAPI 的依赖注入，可以在需要认证的路由中使用：

    @app.get("/protected")
    def protected_route(current_user: User = Depends(get_current_user)):
        return {"message": f"Hello {current_user.nickname}"}

    Args:
        credentials: 从请求头中提取的 Bearer Token
        db: 数据库会话

    Returns:
        当前登录的用户对象

    Raises:
        HTTPException 401: Token 无效或已过期
        HTTPException 401: 用户不存在
    """
    # 从 credentials 中获取 Token 字符串
    token = credentials.credentials

    # 解析 Token
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token 无效或已过期",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 从 Payload 中获取用户 ID
    # 在 create_access_token 中我们使用 "sub" 作为用户 ID 的键
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token 中缺少用户信息",
        )

    # 从数据库中查询用户
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
        )

    return user
