# 贡献指南

欢迎提交新的规则、反例、文档修正和适配建议。

## 提交规则时

请同时提供：

- 要解决的具体写作问题；
- 至少一个会命中的合成示例；
- 至少一个不应命中的近似反例；
- 为什么它影响信息质量，而不仅是“看起来像 AI”；
- 对应的测试或 `eval/cases.jsonl` 更新。

不要提交用于判断作者身份、规避检测或绕过披露要求的规则。

## 本地验证

```bash
python3 -m unittest discover -s tests -v
python3 eval/run_eval.py
python3 -m sloplint_zh examples/ai-flavored.md
```
