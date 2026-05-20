"""
隐私决策节点

根据 privacy_level 决定是否走分享流程：
- private: 不分享，直接保存
- summary/partial/full: 分享给男生（S3 阶段实现）

本阶段（S2-A）暂时不实现男生端流程，
即使 should_share = true，也走 save_node → END。
"""

from app.agent.state import EmotionAgentState


def privacy_decision_node(state: EmotionAgentState) -> dict:
    """
    隐私决策

    根据 privacy_level 决定是否分享给男生：
    - private: should_share = False
    - 其他: should_share = True（但 S2-A 阶段暂时也走保存流程）

    Args:
        state: 当前状态

    Returns:
        状态更新：should_share 字段
    """
    privacy_level = state.get("privacy_level", "private")

    # 默认不分享
    should_share = privacy_level != "private"

    return {
        "should_share": should_share,
    }
