"""
LangGraph 智能体状态定义

定义情绪分析智能体的状态结构。

State 是 LangGraph 中的核心概念，它定义了在图的各个节点之间传递的数据结构。
每个节点接收当前状态，处理后返回状态更新，LangGraph 会自动合并更新到状态中。

messages 字段使用 add_messages reducer，表示新消息会追加到列表末尾，
而不是覆盖旧消息。这是 LangGraph 内置的消息管理机制。
"""

from typing import Annotated, List, Dict, Optional
from typing_extensions import TypedDict

from langgraph.graph.message import add_messages


class EmotionAgentState(TypedDict):
    """
    情绪分析智能体状态

    这个状态在图的所有节点之间共享，每个节点可以读取和写入其中的字段。
    """

    # ==================== 身份上下文 ====================
    couple_id: str              # 情侣关系 ID
    session_id: str             # 倾诉会话 ID
    user_id: str                # 当前用户 ID（女生）
    role: str                   # 用户角色：girlfriend

    # ==================== 输入 ====================
    raw_input: str              # 用户原始输入内容
    input_type: str             # 输入类型：text（后续可扩展 voice）

    # ==================== 消息历史 ====================
    # 使用 add_messages reducer，新消息会自动追加到列表末尾
    # 格式：[("user", "我今天很委屈"), ("ai", "听起来你真的挺难受的...")]
    messages: Annotated[list, add_messages]

    # ==================== 情绪分析结果 ====================
    emotion_labels: List[str]       # 情绪标签，如 ["委屈", "失望"]
    trigger_event: str              # 触发事件描述
    core_need: str                  # 真实需求
    risk_level: str                 # 风险等级：low / medium / high

    # ==================== 隐私控制 ====================
    privacy_level: str              # 隐私级别：private / summary / partial / full
    should_share: bool              # 是否分享给男生

    # ==================== 摘要输出 ====================
    summary_for_self: str           # 女生自用摘要
    summary_for_partner: str        # 男生可见摘要
    avoid_replies: List[str]        # 不建议说的话
    recommended_strategy: str       # 推荐回复策略

    # ==================== 男生端（S3 阶段实现） ====================
    boyfriend_style_profile: Dict   # 男生风格画像
    suggested_reply: str            # 回复草稿

    # S3 新增：男生沟通建议
    partner_advice: str             # 男生沟通建议
    avoid_phrases: List[str]        # 男生需要避免的话
    comfort_strategy: List[str]     # 建议沟通步骤

    # S3 新增：不同风格回复
    style_replies: Dict[str, str]   # 不同风格回复 {"gentle": "...", "sincere": "...", ...}

    # ==================== 错误 ====================
    error: Optional[str]            # 错误信息
