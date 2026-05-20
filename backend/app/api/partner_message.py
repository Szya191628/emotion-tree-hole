"""
男生话语分析 API

提供男生话语分析接口：
- POST /api/emotion/partner-message/analyze - 分析男生说的话

这个功能帮助女生理解男生话语背后可能隐藏的情绪和需求。

核心原则：
- 只做可能性分析，不做绝对判断
- 使用"可能""也许"等非绝对表达
- 不能挑拨关系
- 分析结果默认仅女生本人可见
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.partner_message import (
    PartnerMessageAnalysisRequest,
    PartnerMessageAnalysisResponse,
)
from app.services.partner_message_analysis_service import analyze_partner_message

# 创建男生话语分析路由组
router = APIRouter(prefix="/api/emotion/partner-message", tags=["男生话语分析"])


@router.post(
    "/analyze",
    response_model=PartnerMessageAnalysisResponse,
    summary="分析男生话语"
)
def analyze(
    request: PartnerMessageAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    分析男生说的话

    女生输入男生说的一句话，AI 帮她分析：
    - **surface_meaning**: 他这句话表面上在表达什么
    - **possible_emotions**: 他可能的情绪（疲惫、压力、防御等）
    - **possible_needs**: 他可能的需求（需要休息、希望冲突暂停等）
    - **hidden_pressure**: 他可能正在经历的压力
    - **intent_analysis**: 这不一定代表他不在乎你
    - **girlfriend_suggested_response**: 建议的温和回应方式
    - **conflict_risk_level**: 冲突风险等级
    - **conflict_avoid_replies**: 避免说的话

    注意：
    - 所有分析都是"可能性"，不是绝对判断
    - 不能挑拨关系
    - 分析结果仅女生本人可见

    请求示例：
    ```json
    {
        "message": "你别老想那么多，我最近真的很累。",
        "context": "我们刚刚因为他没有及时回复消息吵架了。"
    }
    ```
    """
    result = analyze_partner_message(request.message, request.context)
    return PartnerMessageAnalysisResponse(**result)
