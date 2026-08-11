"""Analysis engine for sloplint-zh."""

from __future__ import annotations

from collections import Counter
import re
from typing import Any

from .rules import OPENERS, REPEATED_ABSTRACTIONS, RULES


def _position(text: str, offset: int) -> tuple[int, int]:
    line = text.count("\n", 0, offset) + 1
    last_newline = text.rfind("\n", 0, offset)
    column = offset + 1 if last_newline < 0 else offset - last_newline
    return line, column


def _finding(
    text: str,
    offset: int,
    matched_text: str,
    *,
    rule_id: str,
    category: str,
    message: str,
    suggestion: str,
    severity: str,
    weight: int,
) -> dict[str, Any]:
    line, column = _position(text, offset)
    return {
        "rule_id": rule_id,
        "category": category,
        "severity": severity,
        "line": line,
        "column": column,
        "text": matched_text.strip(),
        "message": message,
        "suggestion": suggestion,
        "weight": weight,
    }


def _dynamic_findings(text: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []

    opener_pattern = re.compile(r"(?:^|[。！？!?；;\n]\s*)(" + "|".join(OPENERS) + r")[，,：:]?")
    opener_matches = list(opener_pattern.finditer(text))
    if len(opener_matches) >= 3:
        first = opener_matches[0]
        used = "、".join(match.group(1) for match in opener_matches[:6])
        findings.append(
            _finding(
                text,
                first.start(1),
                used,
                rule_id="connector-scaffold",
                category="提纲式骨架",
                message=f"检测到 {len(opener_matches)} 个句首连接词，段落可能依赖固定提纲推进。",
                suggestion="保留真正表达因果或转折的连接词，其余句子直接陈述内容。",
                severity="medium",
                weight=min(12, 5 + len(opener_matches)),
            )
        )

    counts = Counter({word: text.count(word) for word in REPEATED_ABSTRACTIONS})
    repeated = [(word, count) for word, count in counts.items() if count >= 4]
    if repeated:
        word, count = max(repeated, key=lambda item: item[1])
        offset = text.find(word)
        findings.append(
            _finding(
                text,
                offset,
                f"{word} × {count}",
                rule_id="abstract-word-repetition",
                category="抽象词重复",
                message=f"“{word}”重复 {count} 次，但每次未必对应不同的可观察变化。",
                suggestion="区分具体动作和结果，必要时重复准确名词，不要循环使用抽象近义词。",
                severity="low",
                weight=min(10, 3 + count),
            )
        )

    bold_matches = list(re.finditer(r"\*\*[^*\n]+\*\*", text))
    if len(bold_matches) >= 8:
        first = bold_matches[0]
        findings.append(
            _finding(
                text,
                first.start(),
                f"粗体片段 × {len(bold_matches)}",
                rule_id="boldface-density",
                category="格式强调过密",
                message="大量粗体让每个概念都像重点，反而削弱信息层级。",
                suggestion="只保留少量真正影响阅读路径的强调。",
                severity="low",
                weight=min(10, 3 + len(bold_matches) // 2),
            )
        )

    return findings


def analyze(text: str, source: str = "<text>", max_findings: int | None = None) -> dict[str, Any]:
    """Analyze Chinese prose and return an explainable report.

    The score is an editing-priority score, not an AI-authorship probability.
    """
    findings: list[dict[str, Any]] = []
    for rule in RULES:
        for match in rule.pattern.finditer(text):
            findings.append(
                _finding(
                    text,
                    match.start(),
                    match.group(0),
                    rule_id=rule.id,
                    category=rule.category,
                    message=rule.message,
                    suggestion=rule.suggestion,
                    severity=rule.severity,
                    weight=rule.weight,
                )
            )

    findings.extend(_dynamic_findings(text))
    findings.sort(key=lambda item: (item["line"], item["column"], item["rule_id"]))

    total_score = min(100, sum(item["weight"] for item in findings))
    if total_score == 0:
        band = "clean"
    elif total_score >= 35:
        band = "high"
    elif total_score >= 15:
        band = "medium"
    else:
        band = "low"

    total_findings = len(findings)
    if max_findings is not None:
        findings = findings[: max(0, max_findings)]

    for item in findings:
        item.pop("weight", None)

    return {
        "version": "0.1.0",
        "source": source,
        "summary": {
            "score": total_score,
            "band": band,
            "finding_count": total_findings,
            "shown_count": len(findings),
            "note": "分数表示编辑优先级，不是 AI 作者概率。",
        },
        "findings": findings,
    }
