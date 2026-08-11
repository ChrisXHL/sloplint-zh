from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sloplint_zh import analyze  # noqa: E402


def main() -> int:
    path = Path(__file__).with_name("cases.jsonl")
    failures: list[str] = []
    total = 0
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        if not raw_line.strip():
            continue
        total += 1
        case = json.loads(raw_line)
        actual = {item["rule_id"] for item in analyze(case["text"])["findings"]}
        expected = set(case.get("expected_rule_ids", []))
        forbidden = set(case.get("forbidden_rule_ids", []))
        missing = expected - actual
        unexpected = forbidden & actual
        if missing or unexpected:
            failures.append(
                f"{case['id']}: missing={sorted(missing)} forbidden_hits={sorted(unexpected)} actual={sorted(actual)}"
            )

    if failures:
        print("\n".join(failures))
        print(f"FAIL {total - len(failures)}/{total}")
        return 1
    print(f"PASS {total}/{total} synthetic cases")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
