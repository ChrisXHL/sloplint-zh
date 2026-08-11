"""Command-line interface for sloplint-zh."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .analyzer import analyze


BAND_RANK = {"clean": 0, "low": 1, "medium": 2, "high": 3}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sloplint-zh",
        description="检查中文文本中的模板化表达；结果不是 AI 作者检测。",
    )
    parser.add_argument("input", help="UTF-8 文本/Markdown 文件；使用 - 从标准输入读取")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--max-findings", type=int, default=None, help="最多展示多少条问题")
    parser.add_argument(
        "--fail-on",
        choices=("never", "low", "medium", "high"),
        default="never",
        help="达到指定等级时返回退出码 1，便于 CI 使用",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _read_input(value: str) -> tuple[str, str]:
    if value == "-":
        return sys.stdin.read(), "<stdin>"
    path = Path(value)
    if not path.is_file():
        raise FileNotFoundError(f"找不到输入文件：{path}")
    return path.read_text(encoding="utf-8"), str(path)


def _render_text(report: dict) -> str:
    summary = report["summary"]
    lines = [
        f"{report['source']}  score={summary['score']}  band={summary['band']}  findings={summary['finding_count']}",
        summary["note"],
    ]
    if not report["findings"]:
        lines.append("未命中当前规则。仍建议按受众、事实和语境进行人工复核。")
        return "\n".join(lines)

    for index, finding in enumerate(report["findings"], 1):
        lines.extend(
            [
                "",
                f"{index}. L{finding['line']}:{finding['column']} [{finding['severity']}] {finding['category']} / {finding['rule_id']}",
                f"   命中：{finding['text']}",
                f"   原因：{finding['message']}",
                f"   建议：{finding['suggestion']}",
            ]
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        text, source = _read_input(args.input)
    except (OSError, UnicodeError) as exc:
        print(f"sloplint-zh: {exc}", file=sys.stderr)
        return 2

    report = analyze(text, source=source, max_findings=args.max_findings)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(_render_text(report))

    if args.fail_on != "never" and BAND_RANK[report["summary"]["band"]] >= BAND_RANK[args.fail_on]:
        return 1
    return 0
