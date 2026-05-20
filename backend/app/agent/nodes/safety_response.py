"""
安全回复节点

当 risk_check_node 检测到高风险内容时，进入此节点。

此节点不会继续普通的恋爱建议流程，而是：
1. 生成安全安抚内容
2. 建议用户寻求专业帮助
3. 提供心理援助热线等资源
"""

from app.agent.state import EmotionAgentState
from app.services.mock_llm_service import generate_safety_response


def safety_response_node(state: EmotionAgentState) -> dict:
    """
    生成安全回复

    当检测到高风险内容时，不继续普通恋爱建议流程，
    而是输出安全安抚内容，引导用户寻求专业帮助。

    Args:
        state: 当前状态

    Returns:
        状态更新：追加 AI 安全回复到 messages
    """
    safety_reply = generate_safety_response()

    return {
        "messages": [("ai", safety_reply)],
        # 高风险内容不生成普通摘要
        "summary_for_self": "检测到高风险内容，已提供安全回复",
        "summary_for_partner": "",
        "emotion_labels": ["需要关注"],
        "trigger_event": "检测到高风险表达",
        "core_need": "需要专业帮助和支持",
    }
