"""
共情回复节点

负责生成温柔的共情回复：
1. 先复述并理解用户的感受
2. 不说"你想太多了"等否定性语言
3. 不急着给解决方案
4. 像朋友聊天一样自然

这是用户体验最直接的节点，回复质量直接影响产品体验。
"""

from app.agent.state import EmotionAgentState
from app.services.mock_llm_service import generate_empathy_reply


def empathy_chat_node(state: EmotionAgentState) -> dict:
    """
    生成共情回复

    调用 mock LLM 的共情回复功能，生成温柔的陪聊回复。

    回复要求：
    - 先共情，不讲大道理
    - 不急着给解决方案
    - 帮她说清楚情绪
    - 用温柔、自然、短句风格回复

    Args:
        state: 当前状态

    Returns:
        状态更新：追加 AI 共情回复到 messages
    """
    reply = generate_empathy_reply(
        state["raw_input"],
        state.get("emotion_labels", [])
    )

    return {
        "messages": [("ai", reply)]
    }
