# Sloplint 中文 AI 味检查器

> 指出哪里像套话，不猜是谁写的。

**A transparent Chinese AI-slop linter and portable Agent Skill.** It finds formulaic Chinese writing, explains each hit, and suggests bounded edits without claiming to detect authorship.

Sloplint-zh 用可解释规则检查中文文本中的空泛开场、模糊归因、意义拔高、固定连接词和公式化对照。每条结果都包含原文位置、命中原因和修改方向。

它不是 AI 作者检测器，也不承诺绕过任何检测系统。

## 30 秒试用

```bash
git clone https://github.com/ChrisXHL/sloplint-zh.git
cd sloplint-zh
python3 -m sloplint_zh examples/ai-flavored.md
```

输出示例：

```text
examples/ai-flavored.md  score=100  band=high  findings=13
分数表示编辑优先级，不是 AI 作者概率。

1. L3:1 [medium] 空泛开场 / empty-era-opening
   命中：在当今数字化时代下
   原因：这类时代背景通常可以套在任何主题前，延迟了真正的信息。
   建议：直接从具体事件、问题、对象或数据开始。
```

查看完整的[原文示例](examples/ai-flavored.md)和[修改后示例](examples/revised.md)。

## 安装 Agent Skill

支持 Agent Skills 格式的工具可以一条命令安装：

```bash
npx skills add ChrisXHL/sloplint-zh --skill sloplint-zh --global --yes
```

然后直接说：

```text
请检查这份中文产品介绍里的 AI 味，保留所有事实，只改有问题的片段。
```

也可以把 [`skills/sloplint-zh`](skills/sloplint-zh) 复制到 Codex、Claude Code 或其他 Agent 的 Skill 目录。

## 安装 CLI

项目没有运行时第三方依赖，需要 Python 3.10 或更高版本。

```bash
python3 -m pip install .
sloplint-zh article.md
```

不安装也可以在仓库目录直接运行：

```bash
python3 -m sloplint_zh article.md
cat article.md | python3 -m sloplint_zh - --format json
python3 -m sloplint_zh article.md --fail-on high
```

`--fail-on` 适合接入 CI：达到指定编辑优先级时返回退出码 1；读取或参数错误返回 2。

## 当前检查什么

| 类别 | 典型形式 | 修改方向 |
|---|---|---|
| 空泛开场 | “在当今数字化时代下” | 直接从具体问题或事实开始 |
| 模糊归因 | “专家认为”“数据显示” | 补充可核验来源或收窄结论 |
| 意义拔高 | “里程碑式”“开启新篇章” | 改成可观察变化 |
| 抽象增益 | “赋能创新”“全面提升” | 写清动作、对象和结果 |
| 公式化对照 | “不仅是 X，更是 Y” | 直接陈述真正结论 |
| 提纲式骨架 | 连续“首先、其次、最后” | 只保留必要逻辑关系 |
| 模板结尾 | “综上所述”“展望未来” | 用决定、下一步或限制收束 |
| 格式过密 | 大量粗体和小标题 | 恢复真实信息层级 |

规则位于 [`sloplint_zh/rules.py`](sloplint_zh/rules.py)，方法和分数边界见[方法说明](docs/methodology.md)。

## JSON 输出

```json
{
  "summary": {
    "score": 20,
    "band": "medium",
    "finding_count": 2,
    "note": "分数表示编辑优先级，不是 AI 作者概率。"
  },
  "findings": [
    {
      "rule_id": "vague-attribution",
      "line": 3,
      "column": 1,
      "text": "专家普遍认为",
      "message": "信息被归给模糊来源，读者无法核验。",
      "suggestion": "给出具体来源、样本和时间；无法补充时收窄或删除该判断。"
    }
  ]
}
```

## 验证

```bash
python3 -m unittest discover -s tests -v
python3 eval/run_eval.py
```

当前评测集包含 20 条人工编写的合成样本，只验证规则行为，不代表真实语料准确率。欢迎按照[贡献指南](CONTRIBUTING.md)提交带正例和反例的新规则。

## 与“AI 检测器”的区别

一句话可能来自模型、人类、公司模板或行业规范。Sloplint-zh 不根据表面语言推断作者，只回答三个可审计的问题：

1. 哪个片段值得编辑；
2. 它为什么影响信息质量；
3. 怎样修改而不损失事实。

改善可读性不等于隐瞒来源。学校、平台或组织要求披露 AI 使用时，请继续遵守相应规则。

## 研究材料与路线图

项目来自对中文写作、前端设计、前端代码和后端代码四个方向的整理。首发版本只承诺中文写作能力，其余内容作为经过校订的研究摘要保留：

- [中文写作中的模板感](docs/research/language.md)
- [AI 辅助前端设计的模板感](docs/research/frontend-ui.md)
- [AI 辅助前端代码的质量问题](docs/research/frontend-code.md)
- [AI 辅助后端代码的质量问题](docs/research/backend-code.md)

后续是否增加 Markdown 自动修复、编辑器插件或代码/UI 扩展，将由真实使用反馈决定。

## 许可

[MIT](LICENSE) © 2026 ChrisXHL
