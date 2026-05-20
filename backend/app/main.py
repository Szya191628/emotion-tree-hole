"""
FastAPI 应用入口

这是整个后端服务的入口文件，负责：
- 创建 FastAPI 应用实例
- 注册路由
- 创建数据库表
- 提供健康检查接口
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import create_tables
from app.api.auth import router as auth_router
from app.api.couple import router as couple_router
from app.api.emotion import router as emotion_router
from app.api.partner import router as partner_router
from app.api.partner_message import router as partner_message_router

# 导入所有模型，确保 SQLAlchemy 能发现它们并创建对应的表
import app.models  # noqa: F401


# 创建 FastAPI 应用实例
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=settings.DESCRIPTION,
    docs_url="/docs",      # Swagger UI 地址
    redoc_url="/redoc",    # ReDoc 地址
)


# ==================== 中间件配置 ====================

# CORS（跨域资源共享）中间件
# 允许前端（可能运行在不同端口）访问后端 API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],            # 允许所有来源（生产环境应限制）
    allow_credentials=True,
    allow_methods=["*"],            # 允许所有 HTTP 方法
    allow_headers=["*"],            # 允许所有请求头
)


# ==================== 注册路由 ====================

# 认证相关路由（注册、登录）
app.include_router(auth_router)

# 情侣关系路由（绑定、解绑、状态查询）
app.include_router(couple_router)

# 女生端情绪路由（倾诉会话、消息、摘要）
app.include_router(emotion_router)

# 男生端路由（情绪卡片、沟通建议、风格回复）
app.include_router(partner_router)

# 男生话语分析路由
app.include_router(partner_message_router)


# ==================== 启动事件 ====================

@app.on_event("startup")
def startup_event():
    """
    应用启动时执行的操作

    - 创建数据库表（如果不存在）
    """
    print("正在创建数据库表...")
    create_tables()
    print("数据库表创建完成！")
    print(f"API 文档地址: http://localhost:8000/docs")


# ==================== 基础接口 ====================

@app.get("/health", tags=["系统"])
def health_check():
    """
    健康检查接口

    用于检查服务是否正常运行。
    返回状态信息和版本号。
    """
    return {
        "status": "ok",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION
    }


@app.get("/", tags=["系统"])
def root():
    """
    根接口

    返回项目基本信息和 API 文档地址。
    """
    return {
        "message": f"欢迎使用{settings.PROJECT_NAME}",
        "docs": "/docs",
        "health": "/health"
    }
