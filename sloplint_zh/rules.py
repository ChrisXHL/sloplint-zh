"""Deterministic, explainable heuristics for Chinese prose.

These rules identify editing candidates. They do not determine authorship.
"""

from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Rule:
    id: str
    category: str
    pattern: re.Pattern[str]
    message: str
    suggestion: str
    severity: str
    weight: int


def _rule(
    rule_id: str,
    category: str,
    pattern: str,
    message: str,
    suggestion: str,
    severity: str = "medium",
    weight: int = 8,
) -> Rule:
    return Rule(
        id=rule_id,
        category=category,
        pattern=re.compile(pattern, re.MULTILINE),
        message=message,
        suggestion=suggestion,
        severity=severity,
        weight=weight,
    )


RULES = (
    _rule(
        "empty-era-opening",
        "空泛开场",
        r"在当今(?:这个)?(?:快速发展|日新月异|瞬息万变|数字化|信息化|人工智能)?的?(?:时代|背景|浪潮)下",
        "这类时代背景通常可以套在任何主题前，延迟了真正的信息。",
        "直接从具体事件、问题、对象或数据开始。",
    ),
    _rule(
        "meta-outline",
        "元话语",
        r"(?:本文|本报告|下面|接下来)(?:将|会)?(?:从.{0,18})?(?:展开|探讨|介绍|分析|阐述|说明)",
        "句子只是在预告文章结构，没有提供主题本身的信息。",
        "删除预告，直接进入第一项事实或判断。",
        "low",
        5,
    ),
    _rule(
        "significance-inflation",
        "意义拔高",
        r"(?:至关重要|举足轻重|里程碑式|具有深远意义|开启了?[^。！？\n]{0,16}新篇章|标志着[^。！？\n]{0,20}(?:飞跃|转折|新阶段))",
        "结论被拔高，但附近通常没有足够证据支撑这种强度。",
        "改成可核验的变化：谁做了什么、影响了什么。",
        "high",
        13,
    ),
    _rule(
        "vague-attribution",
        "模糊归因",
        r"(?:有研究|研究表明|专家(?:们)?(?:普遍)?认为|业内人士指出|相关数据显示|数据显示|众所周知)",
        "信息被归给模糊来源，读者无法核验。",
        "给出具体来源、样本和时间；无法补充时收窄或删除该判断。",
        "high",
        12,
    ),
    _rule(
        "abstract-empowerment",
        "抽象增益",
        r"(?:赋能|助力)(?:[^。！？\n]{0,24})(?:升级|转型|发展|增长|创新|提效)|(?:全面提升|持续推动|不断深化)(?:[^。！？\n]{0,24})",
        "句子声称带来积极作用，却没有说明机制或可观察结果。",
        "补充动作、对象和结果；如果没有证据，改成有限的计划表述。",
        "medium",
        9,
    ),
    _rule(
        "binary-contrast",
        "公式化对照",
        r"不仅仅?是[^。！？\n]{1,36}(?:更是|而是)[^。！？\n]{1,48}",
        "“不只是 X，更是 Y”容易制造戏剧性，却没有增加信息。",
        "直接陈述更重要的那一层，并补充具体理由。",
        "medium",
        8,
    ),
    _rule(
        "canned-transition",
        "模板连接",
        r"(?:值得一提的是|需要注意的是|不可否认的是|毋庸置疑|不难发现|由此可见)",
        "连接短语替读者宣布重要性或结论。",
        "删除提示语，让后面的事实自行承担重要性。",
        "low",
        5,
    ),
    _rule(
        "canned-ending",
        "模板结尾",
        r"(?:综上所述|总而言之|展望未来|让我们(?:共同)?期待|未来可期)",
        "结尾使用通用收束语，容易重复前文或落入口号。",
        "以决定、下一步、未解决问题或最关键的事实结束。",
        "medium",
        7,
    ),
    _rule(
        "rhetorical-answer",
        "预制反问",
        r"[^。！？?\n]{2,40}[？?](?:答案|关键|原因)(?:其实)?是",
        "反问后立即给出预制答案，常把简单判断包装成悬念。",
        "直接说出答案，再解释证据。",
        "medium",
        7,
    ),
)


OPENERS = ("首先", "其次", "再次", "最后", "此外", "同时", "因此", "然而", "总之")
REPEATED_ABSTRACTIONS = ("提升", "优化", "促进", "推动", "赋能", "深化")
