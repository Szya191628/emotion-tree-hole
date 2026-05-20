"""
安全模块

提供密码哈希和 JWT Token 相关功能：
- 密码加密（bcrypt 算法）
- 密码验证
- JWT Token 生成
- JWT Token 解析

bcrypt 是目前最安全的密码哈希算法之一，每次加密同一个密码
都会产生不同的哈希值（因为包含随机盐值），但验证时能正确匹配。
"""

from datetime import datetime, timedelta
from typing import Optional

from jose import jwt, JWTError
from passlib.context import CryptContext

from app.config import settings

# 创建密码加密上下文
# bcrypt 是单向哈希算法，无法逆向解密，只能通过比对验证
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    将明文密码加密为哈希值

    Args:
        password: 明文密码

    Returns:
        加密后的哈希值

    Example:
        >>> hash_password("123456")
        '$2b$12$LJ3m4ys3Lz0Yo9N9J9Yo6...'
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证明文密码是否与哈希值匹配

    Args:
        plain_password: 用户输入的明文密码
        hashed_password: 数据库中存储的哈希值

    Returns:
        密码是否匹配

    Example:
        >>> verify_password("123456", "$2b$12$LJ3m4ys3Lz0Yo9N9J9Yo6...")
        True
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    创建 JWT Token

    JWT Token 由三部分组成：Header.Payload.Signature
    - Header: 算法信息
    - Payload: 存储用户信息（如 user_id）
    - Signature: 使用密钥对前两部分签名，防止篡改

    Args:
        data: 要存储在 Token 中的数据（通常是 {"sub": user_id}）
        expires_delta: Token 过期时间，默认使用配置中的值

    Returns:
        编码后的 JWT Token 字符串

    Example:
        >>> token = create_access_token({"sub": "user-123"})
        >>> # token 类似 "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    """
    to_encode = data.copy()

    # 计算过期时间
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    # 将过期时间添加到 Payload 中
    to_encode.update({"exp": expire})

    # 使用密钥和算法对 Payload 进行签名，生成 Token
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """
    解析并验证 JWT Token

    解析 Token 中的 Payload，如果 Token 无效或已过期，返回 None。

    Args:
        token: JWT Token 字符串

    Returns:
        解析后的 Payload 字典，如果无效则返回 None

    Example:
        >>> payload = decode_access_token("eyJhbGciOiJIUzI1NiIs...")
        >>> # payload 类似 {"sub": "user-123", "exp": 1234567890}
    """
    try:
        # 使用密钥验证签名并解码 Payload
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        # Token 无效（签名错误、格式错误、已过期等）
        return None
