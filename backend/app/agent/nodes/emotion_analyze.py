"""
情绪分析节点

负责分析用户输入中的情绪信息：
1. 提取情绪标签（委屈、失望、愤怒等）
2. 识别触发事件
3. 分析核心需求

这是整个智能体的核心分析节点之一。
"""

from app.agent.state import EmotionAgentState
from app.services.mock_llm_service import analyze_emotion


def emotion_analyze_node(state: EmotionAgentState) -> dict:
    """
    分析用户输入中的情绪

    调用 mock LLM 的情绪分析功能，提取：
    - emotion_labels: 情绪标签列表
    - trigger_event: 触发事件描述
    - core_need: 核心需求

    Args:
        state: 当前状态

    Returns:
        状态更新：情绪分析结果
    """
    result = analyze_emotion(state["raw_input"])

    return {
        "emotion_labels": result["emotion_labels"],
        "trigger_event": result["trigger_event"],
        "core_need": result["core_need"],
    }
