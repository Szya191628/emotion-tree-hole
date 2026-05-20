"""
数据库连接配置

使用 SQLAlchemy 2.0 异步模式连接数据库。

开发阶段使用 SQLite（轻量、无需额外安装）。
生产环境切换 MySQL 只需修改 config.py 中的 DATABASE_URL。
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.config import settings


# 创建数据库引擎
# SQLite 不需要额外安装驱动，Python 内置支持
# connect_args={"check_same_thread": False} 是 SQLite 特有配置，允许多线程访问
engine = create_engine(
    settings.DATABASE_URL,
    echo=True,  # 开发阶段打印 SQL 语句，生产环境关闭
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

# 创建会话工厂
# Session 是 SQLAlchemy 与数据库交互的核心对象
# 每个请求使用独立的 Session，请求结束后关闭
SessionLocal = sessionmaker(
    autocommit=False,  # 不自动提交，手动控制事务
    autoflush=False,   # 不自动刷新，手动控制刷新时机
    bind=engine
)


# 声明基类
# 所有模型类都需要继承这个基类
# SQLAlchemy 通过它来管理模型与数据库表的映射关系
class Base(DeclarativeBase):
    pass


def get_db():
    """
    获取数据库会话的依赖函数

    这是一个生成器函数，用作 FastAPI 的依赖注入。
    每个请求会获得一个独立的数据库会话，请求结束后自动关闭。

    使用方式：
        @app.get("/users")
        def get_users(db: Session = Depends(get_db)):
            users = db.query(User).all()
            return users
    """
    db = SessionLocal()
    try:
        yield db  # 将会话提供给请求处理函数
    finally:
        db.close()  # 请求结束后关闭会话


def create_tables():
    """
    创建所有数据库表

    调用 Base.metadata.create_all() 会根据所有继承自 Base 的模型类
    在数据库中创建对应的表。如果表已存在，则跳过。
    """
    Base.metadata.create_all(bind=engine)
