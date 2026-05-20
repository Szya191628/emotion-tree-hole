"""
LangGraph 图编排

定义情绪分析智能体的执行流程：

START
  → receive_input_node（接收输入）
  → risk_check_node（风险检测）

  如果 high risk：
  → safety_response_node（安全回复）
  → save_node（保存）
  → END

  如果 low/medium risk：
  → emotion_analyze_node（情绪分析）
  → empathy_chat_node（共情回复）
  → summary_node（摘要生成）
  → partner_advice_node（男生沟通建议）  ← S3 新增
  → style_reply_node（风格回复生成）      ← S3 新增
  → privacy_decision_node（隐私决策）

  如果 should_share = false：
  → save_node → END

  如果 should_share = true：
  → save_node → END
"""

from langgraph.graph import StateGraph, START, END

from app.agent.state import EmotionAgentState
from app.agent.nodes.receive_input import receive_input_node
from app.agent.nodes.risk_check import risk_check_node
from app.agent.nodes.safety_response import safety_response_node
from app.agent.nodes.emotion_analyze import emotion_analyze_node
from app.agent.nodes.empathy_chat import empathy_chat_node
from app.agent.nodes.summary import summary_node
from app.agent.nodes.partner_advice import partner_advice_node
from app.agent.nodes.style_reply import style_reply_node
from app.agent.nodes.privacy_decision import privacy_decision_node
from app.agent.nodes.save import save_node


def route_by_risk(state: EmotionAgentState) -> str:
    """
    根据风险等级路由

    - high: 走安全回复流程
    - low/medium: 走正常情绪分析流程
    """
    if state.get("risk_level") == "high":
        return "high"
    return "normal"


def route_by_privacy(state: EmotionAgentState) -> str:
    """
    根据隐私级别路由

    - should_share = true: 走分享流程（S3 阶段实现）
    - should_share = false: 直接保存
    """
    if state.get("should_share", False):
        return "share"
    return "private"


def build_emotion_graph() -> StateGraph:
    """
    构建情绪分析智能体图

    Returns:
        编译后的可执行图
    """
    # 创建图构建器
    graph = StateGraph(EmotionAgentState)

    # ==================== 注册节点 ====================
    graph.add_node("receive_input", receive_input_node)
    graph.add_node("risk_check", risk_check_node)
    graph.add_node("safety_response", safety_response_node)
    graph.add_node("emotion_analyze", emotion_analyze_node)
    graph.add_node("empathy_chat", empathy_chat_node)
    graph.add_node("summary", summary_node)
    graph.add_node("partner_advice", partner_advice_node)  # S3 新增
    graph.add_node("style_reply", style_reply_node)  # S3 新增
    graph.add_node("privacy_decision", privacy_decision_node)
    graph.add_node("save", save_node)

    # ==================== 定义边 ====================

    # START → receive_input
    graph.add_edge(START, "receive_input")

    # receive_input → risk_check
    graph.add_edge("receive_input", "risk_check")

    # risk_check → 条件路由
    graph.add_conditional_edges(
        "risk_check",
        route_by_risk,
        {
            "high": "safety_response",      # 高风险 → 安全回复
            "normal": "emotion_analyze",    # 正常 → 情绪分析
        }
    )

    # safety_response → save → END
    graph.add_edge("safety_response", "save")

    # emotion_analyze → empathy_chat
    graph.add_edge("emotion_analyze", "empathy_chat")

    # empathy_chat → summary
    graph.add_edge("empathy_chat", "summary")

    # summary → partner_advice（S3 新增）
    graph.add_edge("summary", "partner_advice")

    # partner_advice → style_reply（S3 新增）
    graph.add_edge("partner_advice", "style_reply")

    # style_reply → privacy_decision
    graph.add_edge("style_reply", "privacy_decision")

    # privacy_decision → 条件路由
    graph.add_conditional_edges(
        "privacy_decision",
        route_by_privacy,
        {
            "share": "save",     # S2-A 阶段：分享也走保存（S3 再接男生端）
            "private": "save",   # 不分享 → 保存
        }
    )

    # save → END
    graph.add_edge("save", END)

    # 编译图
    return graph.compile()


# 创建全局图实例
emotion_graph = build_emotion_graph()
