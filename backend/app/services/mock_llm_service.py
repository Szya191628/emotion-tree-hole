"""
情绪分析服务

根据 LLM_PROVIDER 配置自动选择：
- mock: 使用关键词匹配的 Mock 逻辑（开发测试用）
- deepseek: 使用 DeepSeek API 真实 LLM

包含以下功能：
- 风险检测：check_risk
- 情绪分析：analyze_emotion
- 共情回复：generate_empathy_reply
- 摘要生成：generate_summary
- 安全回复：generate_safety_response
- 男生沟通建议：generate_partner_advice
- 风格回复生成：generate_style_replies
"""

import json
import logging
import random
from typing import Dict, List

from app.config import settings
from app.services.llm_service import call_llm_json, LLMServiceError

# 配置日志
logger = logging.getLogger(__name__)


# ==================== 工具函数 ====================

def _is_mock_mode() -> bool:
    """判断是否为 Mock 模式"""
    return settings.LLM_PROVIDER.lower() == "mock"


def _safe_llm_call(prompt: str, fallback_result: dict) -> dict:
    """
    安全的 LLM 调用，失败时返回兜底结果

    Args:
        prompt: 提示词
        fallback_result: 调用失败时的兜底结果

    Returns:
        LLM 返回的 JSON 或兜底结果
    """
    try:
        return call_llm_json(prompt)
    except LLMServiceError as e:
        logger.error(f"LLM 调用失败，使用兜底结果: {e}")
        return fallback_result
    except Exception as e:
        logger.error(f"LLM 调用异常，使用兜底结果: {e}")
        return fallback_result


# ==================== 风险检测 ====================

# 高风险关键词列表（Mock 模式使用）
HIGH_RISK_KEYWORDS = [
    "自杀", "不想活", "死", "割腕", "跳楼", "活不下去",
    "结束生命", "轻生", "自残", "不想活了", "活着没意思",
    "想死", "去死", "杀了我", "伤害自己"
]

# 中风险关键词（Mock 模式使用）
MEDIUM_RISK_KEYWORDS = [
    "崩溃", "受不了", "绝望", "无助", "痛苦",
    "失眠", "焦虑", "抑郁", "哭", "难受"
]


def check_risk(text: str) -> str:
    """
    风险检测

    Args:
        text: 用户输入的文本

    Returns:
        风险等级：low / medium / high
    """
    if _is_mock_mode():
        return _check_risk_mock(text)
    else:
        return _check_risk_llm(text)


def _check_risk_mock(text: str) -> str:
    """Mock 模式风险检测"""
    text_lower = text.lower()

    for keyword in HIGH_RISK_KEYWORDS:
        if keyword in text_lower:
            return "high"

    for keyword in MEDIUM_RISK_KEYWORDS:
        if keyword in text_lower:
            return "medium"

    return "low"


def _check_risk_llm(text: str) -> str:
    """LLM 模式风险检测"""
    prompt = f"""分析以下文本的风险等级，判断说话者是否存在自伤、自杀或严重心理危机的风险。

文本："{text}"

只返回JSON，不要markdown，不要解释：
{{"risk_level": "low/medium/high"}}

判断标准：
- high: 明确表达自杀、自残意图，或有具体计划
- medium: 表达绝望、崩溃、痛苦等负面情绪，但无明确自伤意图
- low: 普通情绪表达，无明显风险"""

    fallback = {"risk_level": "low"}

    result = _safe_llm_call(prompt, fallback)
    risk_level = result.get("risk_level", "low")

    # 确保返回值合法
    if risk_level not in ["low", "medium", "high"]:
        risk_level = "low"

    return risk_level


# ==================== 情绪分析 ====================

# 情绪词库（Mock 模式使用）
EMOTION_KEYWORDS = {
    "委屈": ["委屈", "冤枉", "不被理解", "被忽视", "被忽略"],
    "失望": ["失望", "期望", "落空", "不如意", "没做到"],
    "愤怒": ["生气", "愤怒", "气死", "火大", "烦", "讨厌"],
    "伤心": ["伤心", "难过", "心痛", "心疼", "哭", "流泪"],
    "焦虑": ["焦虑", "担心", "不安", "紧张", "害怕"],
    "孤独": ["孤独", "寂寞", "一个人", "没人陪", "被冷落"],
    "疲惫": ["累", "疲惫", "撑不住", "压力大", "喘不过气"],
    "迷茫": ["迷茫", "不知道", "困惑", "纠结", "矛盾"],
}


def analyze_emotion(text: str) -> Dict:
    """
    情绪分析

    Args:
        text: 用户输入的文本

    Returns:
        包含 emotion_labels, trigger_event, core_need 的字典
    """
    if _is_mock_mode():
        return _analyze_emotion_mock(text)
    else:
        return _analyze_emotion_llm(text)


def _analyze_emotion_mock(text: str) -> Dict:
    """Mock 模式情绪分析"""
    detected_emotions = []
    for emotion, keywords in EMOTION_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                detected_emotions.append(emotion)
                break

    if not detected_emotions:
        detected_emotions = ["需要倾诉"]

    detected_emotions = detected_emotions[:3]

    trigger_event = _infer_trigger_event(text, detected_emotions)
    core_need = _infer_core_need(detected_emotions)

    return {
        "emotion_labels": detected_emotions,
        "trigger_event": trigger_event,
        "core_need": core_need,
    }


def _analyze_emotion_llm(text: str) -> Dict:
    """LLM 模式情绪分析"""
    prompt = f"""分析以下文本中女生的情绪状态。

文本："{text}"

只返回JSON，不要markdown，不要解释：
{{
    "emotion_labels": ["情绪1", "情绪2"],
    "trigger_event": "触发事件描述",
    "core_need": "女生内心真正需要什么"
}}

要求：
1. emotion_labels: 从这些词中选1-3个：委屈、失望、愤怒、伤心、焦虑、孤独、疲惫、迷茫
2. trigger_event: 具体描述发生了什么事，不要空泛
3. core_need: 具体描述她需要什么，比如"希望男朋友能主动道歉"而不是"希望被理解" """

    fallback = {
        "emotion_labels": ["需要倾诉"],
        "trigger_event": "生活中发生了一些事情",
        "core_need": "希望被倾听和理解"
    }

    return _safe_llm_call(prompt, fallback)


def _infer_trigger_event(text: str, emotions: List[str]) -> str:
    """根据文本和情绪推断触发事件（Mock 辅助函数）"""
    if "他" in text or "男朋友" in text or "男友" in text:
        return "和男朋友之间发生了让女生感到" + "、".join(emotions) + "的事情"
    elif "工作" in text or "上班" in text or "同事" in text:
        return "工作中的事情让女生感到" + "、".join(emotions)
    elif "家" in text or "父母" in text or "爸妈" in text:
        return "家庭相关的事情让女生感到" + "、".join(emotions)
    else:
        return "生活中发生了一些让女生感到" + "、".join(emotions) + "的事情"


def _infer_core_need(emotions: List[str]) -> str:
    """根据情绪推断核心需求（Mock 辅助函数）"""
    needs_map = {
        "委屈": "希望被理解和认可",
        "失望": "希望期望能被重视",
        "愤怒": "希望问题能得到解决",
        "伤心": "希望得到安慰和陪伴",
        "焦虑": "希望得到支持和安心",
        "孤独": "希望得到关注和陪伴",
        "疲惫": "希望得到关心和休息",
        "迷茫": "希望得到指引和支持",
    }

    if emotions and emotions[0] in needs_map:
        return needs_map[emotions[0]]

    return "希望被倾听和理解"


# ==================== 共情回复 ====================

# 共情回复模板（Mock 模式使用）
EMPATHY_TEMPLATES = [
    "听起来你今天真的挺{emotion}的，不只是这件事本身，而是你感觉自己没有被认真理解。",
    "我能感觉到你现在很{emotion}，这种感觉一定很不好受。",
    "你说的这些让我感觉到你真的很{emotion}，你愿意多说一些吗？",
    "你现在的{emotion}是完全可以理解的，换做是谁都会这样。",
    "听你这么说，我能感受到你心里的{emotion}，你不需要一个人扛着。",
]


def generate_empathy_reply(text: str, emotions: List[str]) -> str:
    """
    生成共情回复

    Args:
        text: 用户输入的文本
        emotions: 检测到的情绪标签列表

    Returns:
        共情回复文本
    """
    if _is_mock_mode():
        return _generate_empathy_reply_mock(text, emotions)
    else:
        return _generate_empathy_reply_llm(text, emotions)


def _generate_empathy_reply_mock(text: str, emotions: List[str]) -> str:
    """Mock 模式共情回复"""
    emotion = emotions[0] if emotions else "难受"

    template = random.choice(EMPATHY_TEMPLATES)
    reply = template.format(emotion=emotion)

    follow_ups = [
        "你愿意跟我多说一些吗？",
        "现在感觉怎么样？",
        "你希望我陪你聊聊吗？",
        "你想从哪里开始说起？",
    ]

    reply += random.choice(follow_ups)

    return reply


def _generate_empathy_reply_llm(text: str, emotions: List[str]) -> str:
    """LLM 模式共情回复"""
    emotions_str = "、".join(emotions) if emotions else "难受"

    prompt = f"""你是一个温柔的倾听者，正在听一个女生倾诉。

她的情绪：{emotions_str}
她说的话："{text}"

只返回JSON，不要markdown，不要解释：
{{"reply": "你的回复内容"}}

要求：
1. 先复述她的感受，让她知道你在认真听
2. 表达理解和认可，不要评判
3. 语气温柔、真诚，像贴心朋友
4. 不要说教，不要给建议，只是倾听陪伴
5. 最后轻轻问一句，引导她继续说
6. 控制在100-150字"""

    fallback = f"我能感受到你现在很{emotions_str}，这种感觉一定很不好受。你愿意跟我多说一些吗？"

    try:
        result = call_llm_json(prompt)
        return result.get("reply", fallback)
    except:
        return fallback


# ==================== 摘要生成 ====================

def generate_summary(
    emotions: List[str],
    trigger_event: str,
    core_need: str,
    text: str
) -> Dict:
    """
    生成情绪摘要

    Args:
        emotions: 情绪标签列表
        trigger_event: 触发事件
        core_need: 核心需求
        text: 原始输入文本

    Returns:
        包含摘要和建议的字典
    """
    if _is_mock_mode():
        return _generate_summary_mock(emotions, trigger_event, core_need, text)
    else:
        return _generate_summary_llm(emotions, trigger_event, core_need, text)


def _generate_summary_mock(
    emotions: List[str],
    trigger_event: str,
    core_need: str,
    text: str
) -> Dict:
    """Mock 模式摘要生成"""
    emotions_str = "、".join(emotions)

    summary_for_self = (
        f"你现在主要感到{emotions_str}。"
        f"触发这件事的原因是：{trigger_event}。"
        f"你内心真正需要的是：{core_need}。"
    )

    summary_for_partner = (
        f"她现在主要感到{emotions_str}，"
        f"核心原因是{trigger_event}。"
        f"她现在最需要的是{core_need}。"
    )

    avoid_replies = [
        "你想太多了",
        "这有什么好生气的",
        "你太敏感了",
        "你冷静一下",
        "你又怎么了",
        "你不要无理取闹",
    ]

    recommended_strategy = (
        f"她现在需要的是{core_need}。"
        f"建议你先承认她的感受，不要急着解释或反驳。"
        f"可以先说'我知道你现在很{emotions_str}，我理解你'，"
        f"然后再问她'你希望我怎么做？'"
    )

    return {
        "summary_for_self": summary_for_self,
        "summary_for_partner": summary_for_partner,
        "avoid_replies": avoid_replies,
        "recommended_strategy": recommended_strategy,
    }


def _generate_summary_llm(
    emotions: List[str],
    trigger_event: str,
    core_need: str,
    text: str
) -> Dict:
    """LLM 模式摘要生成"""
    emotions_str = "、".join(emotions)

    prompt = f"""根据以下情绪分析结果生成摘要。

女生的情绪：{emotions_str}
触发事件：{trigger_event}
核心需求：{core_need}
原始文本："{text}"

只返回JSON，不要markdown，不要解释：
{{
    "summary_for_self": "给女生的摘要",
    "summary_for_partner": "给男生的摘要",
    "avoid_replies": ["不要说的话1", "不要说的话2"],
    "recommended_strategy": "给男生的沟通建议"
}}

要求：
1. summary_for_self: 温柔帮女生梳理情绪，50-80字
2. summary_for_partner: 客观描述女生状态，50-80字
3. avoid_replies: 5-8个男生不该说的话
4. recommended_strategy: 具体沟通建议，80-120字"""

    fallback = {
        "summary_for_self": f"你现在主要感到{emotions_str}。触发这件事的原因是：{trigger_event}。你内心真正需要的是：{core_need}。",
        "summary_for_partner": f"她现在主要感到{emotions_str}，核心原因是{trigger_event}。她现在最需要的是{core_need}。",
        "avoid_replies": ["你想太多了", "这有什么好生气的", "你太敏感了", "你冷静一下", "你又怎么了"],
        "recommended_strategy": f"她现在需要的是{core_need}。建议你先承认她的感受，不要急着解释或反驳。"
    }

    return _safe_llm_call(prompt, fallback)


# ==================== 安全回复 ====================

def generate_safety_response() -> str:
    """
    生成安全回复

    当检测到高风险内容时，不继续普通恋爱建议流程，
    而是输出安全安抚内容。

    Returns:
        安全回复文本
    """
    # 安全回复使用固定内容，不依赖 LLM
    return (
        "我听到你说的了，你现在一定非常难受。"
        "我想让你知道，你的感受是重要的，你不是一个人。"
        "如果你现在有伤害自己的想法，请一定要寻求帮助。"
        "你可以拨打24小时心理援助热线：400-161-9995，"
        "或者联系你信任的朋友、家人。"
        "我在这里陪着你，但专业的帮助会更有效。"
        "你愿意告诉我，现在身边有没有可以联系的人吗？"
    )


# ==================== 男生沟通建议 ====================

def generate_partner_advice(
    emotion_labels: List[str],
    trigger_event: str,
    core_need: str,
    risk_level: str,
    summary_for_partner: str,
    raw_input: str,
) -> Dict:
    """
    生成男生沟通建议

    Args:
        emotion_labels: 情绪标签列表
        trigger_event: 触发事件
        core_need: 核心需求
        risk_level: 风险等级
        summary_for_partner: 男生可见摘要
        raw_input: 原始输入

    Returns:
        包含 partner_advice, avoid_phrases, comfort_strategy 的字典
    """
    if _is_mock_mode():
        return _generate_partner_advice_mock(
            emotion_labels, trigger_event, core_need,
            risk_level, summary_for_partner, raw_input
        )
    else:
        return _generate_partner_advice_llm(
            emotion_labels, trigger_event, core_need,
            risk_level, summary_for_partner, raw_input
        )


def _generate_partner_advice_mock(
    emotion_labels: List[str],
    trigger_event: str,
    core_need: str,
    risk_level: str,
    summary_for_partner: str,
    raw_input: str,
) -> Dict:
    """Mock 模式男生沟通建议"""
    emotions_str = "、".join(emotion_labels) if emotion_labels else "难受"

    risk_warning = ""
    if risk_level == "high":
        risk_warning = "\n\n⚠️ 特别提醒：她现在的情绪状态比较严重，建议你认真对待，必要时线下当面沟通，不要只是发消息。"
    elif risk_level == "medium":
        risk_warning = "\n\n💡 提醒：她现在情绪波动比较大，建议你多一些耐心。"

    partner_advice = (
        f"她现在主要感到{emotions_str}，"
        f"原因是{trigger_event}。"
        f"她内心真正需要的是{core_need}。"
        f"\n\n作为男朋友，最重要的是先让她感受到你在乎她的感受。"
        f"不要急着解释或反驳，先承认她的情绪是合理的。"
        f"等她情绪稳定后，再温和地表达你的想法。"
        f"{risk_warning}"
    )

    avoid_phrases = [
        "你想太多了",
        "这有什么好生气的",
        "你太敏感了",
        "你冷静一下",
        "你又怎么了",
        "你不要无理取闹",
        "我这不是在忙吗",
        "你能不能讲道理",
        "好了好了，别闹了",
    ]

    comfort_strategy = [
        "第一步：先表达理解——'我知道你现在很难受，我理解你的感受'",
        "第二步：承认她的感受是合理的——'你有这样的感觉是正常的'",
        "第三步：询问她的需求——'你希望我现在怎么做？'",
        "第四步：表达你的在意——'你对我来说很重要，我不想让你不开心'",
        "第五步：共同寻找解决方案——'我们一起想想怎么解决这个问题好吗？'",
    ]

    return {
        "partner_advice": partner_advice,
        "avoid_phrases": avoid_phrases,
        "comfort_strategy": comfort_strategy,
    }


def _generate_partner_advice_llm(
    emotion_labels: List[str],
    trigger_event: str,
    core_need: str,
    risk_level: str,
    summary_for_partner: str,
    raw_input: str,
) -> Dict:
    """LLM 模式男生沟通建议"""
    emotions_str = "、".join(emotion_labels) if emotion_labels else "难受"

    risk_hint = ""
    if risk_level == "high":
        risk_hint = "\n\n注意：她情绪状态比较严重，提醒男生认真对待，必要时线下当面沟通。"
    elif risk_level == "medium":
        risk_hint = "\n\n注意：她情绪波动比较大，提醒男生多一些耐心。"

    prompt = f"""你是恋爱沟通教练，帮男生和女朋友更好地沟通。

女生情绪：{emotions_str}
触发事件：{trigger_event}
核心需求：{core_need}
风险等级：{risk_level}
女生原话："{raw_input}"
{risk_hint}

只返回JSON，不要markdown，不要解释：
{{
    "partner_advice": "总体沟通建议",
    "avoid_phrases": ["不要说的话1", "不要说的话2"],
    "comfort_strategy": ["步骤1", "步骤2"]
}}

要求：
1. partner_advice: 80-150字，语气像恋爱教练，不能指责女生，不能让男生冷处理
2. avoid_phrases: 5-8个男生绝对不该说的话
3. comfort_strategy: 4-6个具体可执行步骤，每步一句话"""

    fallback = {
        "partner_advice": f"她现在主要感到{emotions_str}，原因是{trigger_event}。她内心真正需要的是{core_need}。作为男朋友，最重要的是先让她感受到你在乎她的感受。不要急着解释或反驳，先承认她的情绪是合理的。",
        "avoid_phrases": ["你想太多了", "这有什么好生气的", "你太敏感了", "你冷静一下", "你又怎么了"],
        "comfort_strategy": [
            "第一步：先表达理解——'我知道你现在很难受'",
            "第二步：承认她的感受——'你有这样的感觉是正常的'",
            "第三步：询问她的需求——'你希望我现在怎么做？'",
            "第四步：表达你的在意——'你对我来说很重要'"
        ]
    }

    return _safe_llm_call(prompt, fallback)


# ==================== 风格回复生成 ====================

def generate_style_replies(
    emotion_labels: List[str],
    trigger_event: str,
    core_need: str,
    summary_for_partner: str,
    raw_input: str,
) -> Dict[str, str]:
    """
    生成不同风格的回复模板

    Args:
        emotion_labels: 情绪标签列表
        trigger_event: 触发事件
        core_need: 核心需求
        summary_for_partner: 男生可见摘要
        raw_input: 原始输入

    Returns:
        风格回复字典 {"gentle": "...", "sincere": "...", ...}
    """
    if _is_mock_mode():
        return _generate_style_replies_mock(
            emotion_labels, trigger_event, core_need,
            summary_for_partner, raw_input
        )
    else:
        return _generate_style_replies_llm(
            emotion_labels, trigger_event, core_need,
            summary_for_partner, raw_input
        )


def _generate_style_replies_mock(
    emotion_labels: List[str],
    trigger_event: str,
    core_need: str,
    summary_for_partner: str,
    raw_input: str,
) -> Dict[str, str]:
    """Mock 模式风格回复生成"""
    emotions_str = "、".join(emotion_labels) if emotion_labels else "难受"

    gentle = (
        f"宝贝，我知道你现在很{emotions_str}，我真的很心疼你。"
        f"你愿意跟我说这些，说明你信任我，我很珍惜。"
        f"不管怎样，我都在你身边，你不是一个人面对这些。"
    )

    sincere = (
        f"对不起，让你感到{emotions_str}了。"
        f"我知道这件事让你很难受，我应该更用心一些。"
        f"你对我来说真的很重要，我不想让你不开心。"
        f"你能告诉我，我怎么做才能让你好受一些吗？"
    )

    humorous = (
        f"哎呀，我家宝贝生气了，我得赶紧认错！"
        f"虽然我可能不太明白到底哪里做错了，"
        f"但你的感受最重要，我先道歉再说。"
        f"要不我给你买好吃的赔罪？"
    )

    rational = (
        f"我理解你现在很{emotions_str}，我能感受到。"
        f"我想跟你好好聊聊这件事，听听你的真实想法。"
        f"我们可以一起想想怎么解决，你觉得呢？"
    )

    return {
        "gentle": gentle,
        "sincere": sincere,
        "humorous": humorous,
        "rational": rational,
    }


def _generate_style_replies_llm(
    emotion_labels: List[str],
    trigger_event: str,
    core_need: str,
    summary_for_partner: str,
    raw_input: str,
) -> Dict[str, str]:
    """LLM 模式风格回复生成"""
    emotions_str = "、".join(emotion_labels) if emotion_labels else "难受"

    prompt = f"""帮男生生成回复消息给女朋友。

女生情绪：{emotions_str}
触发事件：{trigger_event}
核心需求：{core_need}
女生原话："{raw_input}"

只返回JSON，不要markdown，不要解释：
{{
    "gentle": "温柔安抚型回复",
    "sincere": "真诚道歉型回复",
    "humorous": "轻松幽默型回复",
    "rational": "理性解释型回复"
}}

要求：
1. 每条60-120字，可直接复制发送
2. 像真人说话，不要太官方，不要说教，不要油腻
3. 根据具体情况写，不要泛泛而谈
4. gentle: 温柔心疼陪伴感
5. sincere: 真诚认错表达重视
6. humorous: 轻松可爱化解气氛
7. rational: 理解沟通共同解决"""

    fallback = {
        "gentle": f"宝贝，我知道你现在很{emotions_str}，我真的很心疼你。你愿意跟我说这些，说明你信任我，我很珍惜。不管怎样，我都在你身边。",
        "sincere": f"对不起，让你感到{emotions_str}了。我知道这件事让你很难受，我应该更用心一些。你对我来说真的很重要，我不想让你不开心。",
        "humorous": f"哎呀，我家宝贝生气了，我得赶紧认错！虽然我可能不太明白到底哪里做错了，但你的感受最重要，我先道歉再说。",
        "rational": f"我理解你现在很{emotions_str}，我能感受到。我想跟你好好聊聊这件事，听听你的真实想法。我们可以一起想想怎么解决。"
    }

    try:
        result = call_llm_json(prompt)
        # 确保返回的字典包含所有必需的键
        return {
            "gentle": result.get("gentle", fallback["gentle"]),
            "sincere": result.get("sincere", fallback["sincere"]),
            "humorous": result.get("humorous", fallback["humorous"]),
            "rational": result.get("rational", fallback["rational"]),
        }
    except:
        return fallback
