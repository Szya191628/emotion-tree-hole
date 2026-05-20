"""
style_reply_node

根据女生情绪和摘要，为男生生成不同风格的回复模板。

生成以下 4 种风格：
- gentle：温柔安抚型
- sincere：真诚道歉型
- humorous：轻松幽默型
- rational：理性解释型

要求：
- 每条回复都可以直接复制发送
- 不要太官方
- 不要说教
- 不要使用过度油腻的话
- 每条控制在 60 到 120 字左右
"""

from app.agent.state import EmotionAgentState
from app.services.mock_llm_service import generate_style_replies


def style_reply_node(state: EmotionAgentState) -> dict:
    """
    生成不同风格的回复模板

    Args:
        state: 当前状态

    Returns:
        更新后的状态（style_replies）
    """
    # 获取情绪分析结果
    emotion_labels = state.get("emotion_labels", [])
    trigger_event = state.get("trigger_event", "")
    core_need = state.get("core_need", "")
    summary_for_partner = state.get("summary_for_partner", "")
    raw_input = state.get("raw_input", "")

    # 调用 Mock LLM 生成风格回复
    style_replies = generate_style_replies(
        emotion_labels=emotion_labels,
        trigger_event=trigger_event,
        core_need=core_need,
        summary_for_partner=summary_for_partner,
        raw_input=raw_input,
    )

    return {
        "style_replies": style_replies,
    }
