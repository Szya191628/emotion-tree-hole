"""
风险检测节点

负责检测用户输入中是否包含高风险内容：
- 自杀、自伤倾向
- 暴力威胁
- 极端情绪失控

如果检测到高风险，后续流程会走安全回复分支，
不再继续普通的恋爱建议流程。
"""

from app.agent.state import EmotionAgentState
from app.services.mock_llm_service import check_risk


def risk_check_node(state: EmotionAgentState) -> dict:
    """
    检测用户输入的风险等级

    调用 mock LLM 的风险检测功能，根据关键词判断：
    - high: 包含自伤、自杀等高风险内容
    - medium: 包含崩溃、绝望等中风险内容
    - low: 普通情绪表达

    Args:
        state: 当前状态

    Returns:
        状态更新：risk_level 字段
    """
    risk_level = check_risk(state["raw_input"])

    return {
        "risk_level": risk_level
    }
