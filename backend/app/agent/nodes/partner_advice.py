"""
partner_advice_node

根据女生的情绪分析结果、风险等级、摘要和原始聊天内容，
为男生生成沟通建议。

输出内容包括：
- partner_advice：总体建议
- avoid_phrases：不要说的话
- comfort_strategy：建议沟通步骤

要求：
- 语气要像恋爱沟通教练
- 不能指责女生
- 不能让男生冷处理
- 要提醒男生先共情，再解释
- 如果 risk_level 较高，要提醒谨慎沟通，必要时线下认真沟通
"""

from app.agent.state import EmotionAgentState
from app.services.mock_llm_service import generate_partner_advice


def partner_advice_node(state: EmotionAgentState) -> dict:
    """
    生成男生沟通建议

    Args:
        state: 当前状态

    Returns:
        更新后的状态（partner_advice, avoid_phrases, comfort_strategy）
    """
    # 获取情绪分析结果
    emotion_labels = state.get("emotion_labels", [])
    trigger_event = state.get("trigger_event", "")
    core_need = state.get("core_need", "")
    risk_level = state.get("risk_level", "low")
    summary_for_partner = state.get("summary_for_partner", "")
    raw_input = state.get("raw_input", "")

    # 调用 Mock LLM 生成建议
    result = generate_partner_advice(
        emotion_labels=emotion_labels,
        trigger_event=trigger_event,
        core_need=core_need,
        risk_level=risk_level,
        summary_for_partner=summary_for_partner,
        raw_input=raw_input,
    )

    return {
        "partner_advice": result["partner_advice"],
        "avoid_phrases": result["avoid_phrases"],
        "comfort_strategy": result["comfort_strategy"],
    }
