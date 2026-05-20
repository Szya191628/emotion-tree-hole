"""
接收输入节点

这是图的第一个节点，负责：
1. 接收用户的原始输入
2. 将输入追加到消息历史中
3. 初始化状态中的基础字段
"""

from app.agent.state import EmotionAgentState


def receive_input_node(state: EmotionAgentState) -> dict:
    """
    接收用户输入并追加到消息历史

    这个节点不做任何 AI 处理，只是：
    1. 将用户的原始输入追加到 messages 列表
    2. 返回更新后的状态

    Args:
        state: 当前状态

    Returns:
        状态更新：追加用户消息到 messages
    """
    # 将用户消息追加到消息历史
    # 格式：("user", "消息内容")
    # add_messages reducer 会自动将新消息追加到列表末尾
    return {
        "messages": [("user", state["raw_input"])]
    }
