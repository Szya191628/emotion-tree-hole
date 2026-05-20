"""
男生话语分析服务

分析男生说的话背后可能隐藏的情绪、压力、需求和沟通意图。

核心原则：
- 只做可能性分析，不做绝对判断
- 使用"可能""也许""从这句话看起来"等非绝对表达
- 不能挑拨关系
- 不能直接说"他就是不爱你""他在 PUA 你"
- 分析结果默认仅女生本人可见
"""

from typing import Dict, List
import random


# ==================== 情绪分析规则 ====================

# 根据关键词推断可能的情绪
EMOTION_PATTERNS = {
    "疲惫": ["累", "疲惫", "忙", "加班", "压力大", "撑不住"],
    "压力": ["压力", "焦虑", "紧张", "担心", "害怕"],
    "防御": ["你别", "你想太多", "你又来了", "你能不能", "你总是"],
    "逃避": ["算了", "不想说", "没什么", "随便", "都行"],
    "无奈": ["我能怎么办", "没办法", "你让我怎么办", "我也不知道"],
    "烦躁": ["烦", "够了", "你有完没完", "别闹了", "你烦不烦"],
    "内疚": ["对不起", "是我的错", "我不好", "我错了"],
    "困惑": ["我不知道", "我不明白", "你到底想怎样", "你想怎样"],
}


def analyze_partner_message(message: str, context: str = "") -> Dict:
    """
    分析男生说的话

    Args:
        message: 男生说的原话
        context: 补充上下文（可选）

    Returns:
        分析结果字典
    """
    # 分析表面含义
    surface_meaning = _analyze_surface_meaning(message)

    # 分析可能的情绪
    possible_emotions = _analyze_possible_emotions(message)

    # 分析可能的需求
    possible_needs = _analyze_possible_needs(message, possible_emotions)

    # 分析隐藏的压力
    hidden_pressure = _analyze_hidden_pressure(message, possible_emotions, context)

    # 分析沟通意图
    intent_analysis = _analyze_intent(message, possible_emotions)

    # 生成女生回应建议
    girlfriend_suggested_response = _generate_response_suggestion(
        message, possible_emotions, possible_needs
    )

    # 判断冲突风险等级
    conflict_risk_level = _assess_conflict_risk(message, possible_emotions)

    # 生成避免说的话
    conflict_avoid_replies = _generate_avoid_replies(possible_emotions)

    return {
        "surface_meaning": surface_meaning,
        "possible_emotions": possible_emotions,
        "possible_needs": possible_needs,
        "hidden_pressure": hidden_pressure,
        "intent_analysis": intent_analysis,
        "girlfriend_suggested_response": girlfriend_suggested_response,
        "conflict_risk_level": conflict_risk_level,
        "conflict_avoid_replies": conflict_avoid_replies,
    }


def _analyze_surface_meaning(message: str) -> str:
    """分析表面含义"""
    if "别想" in message or "想太多" in message:
        return "他表面上是在让你不要继续纠结这件事。"
    elif "累" in message:
        return "他表面上是在表达自己很疲惫。"
    elif "随便" in message or "都行" in message:
        return "他表面上是在表示自己无所谓，但这可能是一种逃避。"
    elif "对不起" in message or "错了" in message:
        return "他表面上是在道歉，承认自己的问题。"
    elif "你能不能" in message or "你总是" in message:
        return "他表面上是在指出你的某个行为，但这可能反映出他的不满。"
    elif "算了" in message or "不想说" in message:
        return "他表面上是在表示不想继续这个话题。"
    else:
        return "他表面上是在表达自己的某个想法或感受。"


def _analyze_possible_emotions(message: str) -> List[str]:
    """分析可能的情绪"""
    detected = []
    for emotion, keywords in EMOTION_PATTERNS.items():
        for keyword in keywords:
            if keyword in message:
                detected.append(emotion)
                break

    if not detected:
        detected = ["需要表达"]

    return detected[:3]


def _analyze_possible_needs(message: str, emotions: List[str]) -> List[str]:
    """分析可能的需求"""
    needs = []

    if "疲惫" in emotions or "累" in message:
        needs.append("需要休息")
    if "压力" in emotions:
        needs.append("需要释放压力")
    if "防御" in emotions:
        needs.append("希望冲突暂停")
    if "逃避" in emotions:
        needs.append("不知道如何回应情绪")
    if "烦躁" in emotions:
        needs.append("需要个人空间")
    if "内疚" in emotions:
        needs.append("希望被原谅")
    if "困惑" in emotions:
        needs.append("需要更清晰的沟通")

    if not needs:
        needs.append("需要被理解")

    return needs[:3]


def _analyze_hidden_pressure(message: str, emotions: List[str], context: str) -> str:
    """分析隐藏的压力"""
    if "疲惫" in emotions or "累" in message:
        return "他可能最近情绪能量不足，所以面对你的情绪时会本能防御或逃避。"
    elif "防御" in emotions:
        return "他可能感到被指责或不被认可，所以会本能地保护自己。"
    elif "逃避" in emotions:
        return "他可能不知道如何处理这种情绪，所以选择回避。"
    elif "烦躁" in emotions:
        return "他可能最近压力比较大，情绪容量已经快满了。"
    else:
        return "他可能正在经历一些你不太了解的压力，这影响了他的表达方式。"


def _analyze_intent(message: str, emotions: List[str]) -> str:
    """分析沟通意图"""
    if "防御" in emotions:
        return "这不一定代表他不在乎你，也可能是他不知道如何处理你的委屈。"
    elif "疲惫" in emotions:
        return "他可能只是想表达自己也很累，并不是想忽视你的感受。"
    elif "逃避" in emotions:
        return "他可能不是不想面对你，而是不知道该说什么才能让你好受一些。"
    else:
        return "他的表达方式可能不太恰当，但这不一定代表他的真实想法。"


def _generate_response_suggestion(
    message: str,
    emotions: List[str],
    needs: List[str]
) -> str:
    """生成女生回应建议"""
    if "疲惫" in emotions or "累" in message:
        return "我知道你最近可能也很累，我不是想逼你，只是希望你能让我感觉到你还在乎我。"
    elif "防御" in emotions:
        return "我不是想指责你，我只是想让你知道我的感受。我们可以好好聊聊吗？"
    elif "逃避" in emotions:
        return "我理解你现在不想说这个，但这件事对我很重要。我们可以找一个你准备好的时候再聊吗？"
    elif "烦躁" in emotions:
        return "我感觉到你现在有点烦躁，我们可以先冷静一下，等你准备好了再聊。"
    else:
        return "我想和你好好聊聊，不是想吵架，只是想让你知道我的感受。"


def _assess_conflict_risk(message: str, emotions: List[str]) -> str:
    """评估冲突风险等级"""
    high_risk_keywords = ["分手", "不想谈了", "够了", "你有完没完"]
    for keyword in high_risk_keywords:
        if keyword in message:
            return "high"

    if "烦躁" in emotions or "防御" in emotions:
        return "medium"

    return "low"


def _generate_avoid_replies(emotions: List[str]) -> List[str]:
    """生成避免说的话"""
    avoid = [
        "你就是不爱我了",
        "你每次都这样",
        "那你别谈恋爱了",
        "你看看别人男朋友",
        "你根本就不在乎我",
    ]

    if "疲惫" in emotions:
        avoid.append("你累我更累")
    if "防御" in emotions:
        avoid.append("你有什么好防御的")

    return avoid[:5]
