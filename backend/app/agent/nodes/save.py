"""
保存节点

这是图的最后一个节点，负责将分析结果持久化到数据库。

保存内容包括：
1. 更新 emotion_sessions 表（摘要、情绪标签、风险等级等）
2. 保存 AI 回复到 emotion_messages 表

注意：这个节点不在图内部调用数据库，
而是在图执行完成后，由 emotion_service.py 负责保存。
这样做的好处是：
- 图的节点只负责 AI 逻辑，不依赖数据库
- 便于测试和复用
- 数据库操作在 service 层统一管理

所以这个节点实际上只是一个标记节点，
表示图的 AI 分析流程已经完成。
"""

from app.agent.state import EmotionAgentState


def save_node(state: EmotionAgentState) -> dict:
    """
    保存节点（标记节点）

    标记图的 AI 分析流程已完成。
    实际的数据库保存操作由 emotion_service.py 在图执行完成后完成。

    Args:
        state: 当前状态

    Returns:
        空字典（不做状态更新）
    """
    # 这个节点不做任何状态更新
    # 实际的保存逻辑在 emotion_service.py 中完成
    return {}
