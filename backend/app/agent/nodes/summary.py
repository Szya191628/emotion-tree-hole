"""
摘要生成节点

负责生成两份情绪摘要：
1. summary_for_self: 女生自用，帮助她整理情绪
2. summary_for_partner: 男生可见，帮助他理解女生

同时生成：
- avoid_replies: 不建议说的话
- recommended_strategy: 推荐回复策略
"""

from app.agent.state import EmotionAgentState
from app.services.mock_llm_service import generate_summary


def summary_node(state: EmotionAgentState) -> dict:
    """
    生成情绪摘要

    调用 mock LLM 的摘要生成功能，生成结构化的情绪摘要。

    生成内容：
    - summary_for_self: 女生自用摘要
    - summary_for_partner: 男生可见摘要
    - avoid_replies: 不建议说的话列表
    - recommended_strategy: 推荐回复策略

    Args:
        state: 当前状态

    Returns:
        状态更新：摘要和建议
    """
    result = generate_summary(
        emotions=state.get("emotion_labels", []),
        trigger_event=state.get("trigger_event", ""),
        core_need=state.get("core_need", ""),
        text=state["raw_input"]
    )

    return {
        "summary_for_self": result["summary_for_self"],
        "summary_for_partner": result["summary_for_partner"],
        "avoid_replies": result["avoid_replies"],
        "recommended_strategy": result["recommended_strategy"],
    }
