from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from sloplint_zh import analyze


ROOT = Path(__file__).resolve().parents[1]


class AnalyzerTests(unittest.TestCase):
    def test_detects_explainable_rules_with_positions(self):
        report = analyze("在当今数字化时代下，本文将分析这个至关重要的问题。")
        rule_ids = {item["rule_id"] for item in report["findings"]}
        self.assertTrue({"empty-era-opening", "meta-outline", "significance-inflation"} <= rule_ids)
        self.assertTrue(all(item["line"] >= 1 and item["column"] >= 1 for item in report["findings"]))

    def test_plain_factual_sentence_is_not_called_ai(self):
        report = analyze("8 月 11 日，团队修复了登录超时，并补充了 6 个回归测试。")
        self.assertEqual(report["summary"]["finding_count"], 0)
        self.assertEqual(report["summary"]["band"], "clean")
        self.assertIn("不是 AI 作者概率", report["summary"]["note"])

    def test_clean_input_does_not_fail_low_threshold(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "clean.md"
            path.write_text("团队修复了登录超时，并补充了 6 个回归测试。", encoding="utf-8")
            completed = subprocess.run(
                [sys.executable, "-m", "sloplint_zh", str(path), "--fail-on", "low"],
                cwd=ROOT,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 0)

    def test_dynamic_connector_rule(self):
        report = analyze("首先，核对订单。其次，联系仓库。最后，回复客户。")
        self.assertIn("connector-scaffold", {item["rule_id"] for item in report["findings"]})

    def test_rhetorical_question_with_immediate_answer(self):
        report = analyze("为什么现在必须调整？答案是市场已经变了。")
        self.assertIn("rhetorical-answer", {item["rule_id"] for item in report["findings"]})

    def test_json_cli_and_fail_threshold(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "sample.md"
            path.write_text("专家普遍认为，这是一项里程碑式进展。", encoding="utf-8")
            command = [sys.executable, "-m", "sloplint_zh", str(path), "--format", "json", "--fail-on", "medium"]
            completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
            self.assertEqual(completed.returncode, 1)
            payload = json.loads(completed.stdout)
            self.assertEqual(payload["source"], str(path))
            self.assertGreaterEqual(payload["summary"]["score"], 15)

    def test_missing_file_returns_usage_error(self):
        completed = subprocess.run(
            [sys.executable, "-m", "sloplint_zh", "missing-file.md"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 2)
        self.assertIn("找不到输入文件", completed.stderr)


if __name__ == "__main__":
    unittest.main()
