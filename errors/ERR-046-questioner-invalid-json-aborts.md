# ERR-046：questioner 返回非 JSON 直接把 prepare 崩掉，没有重试或降级

- **日期**：2026-12-21 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：T15 初始规划 / agent-pap questioner、`planning_loop.py`、`t15_cli.py`
- **分类**：pap-longrun / 规划与任务契约

## 现象（贴原文，别总结）

T15 R2 重跑的 prepare 阶段直接退出：

```text
prepare failed: no JSON object found in questioner response
```

此前同一任务还在 prepare 阶段出现过：

```text
pap.questioner.QuestionerOutputError: invalid questioner JSON:
Expecting ',' delimiter
```

两次都还没有进入 plan/task 执行；questioner 模型输出一次格式抖动就让整轮
准备失败。

## 根因

1. `pap.questioner.parse_questioner_output` 对非 JSON/非法 JSON 抛
   `QuestionerOutputError`；
2. `planning_loop.run_initial_planning` 调用 questioner 时没有重试/降级；
3. T15 CLI 虽然现在能捕获 ValueError 并打印 `prepare failed`，但仍是硬失败
   （本次已由 ERR-045 的 CLI 保护覆盖出可读输出，但问题本身没解决）。

## 解决

**当时尚未修复（Open）**（后续修复见文末）。建议在 planning_loop 对 questioner 的一次可重试格式
错误做有限重试（记录每次原文/原因），或在无法解析时返回结构化
`needs_clarification/prepare_failed`，不抛出裸异常；不得把格式错误当成
“没有歧义”。

## 预防

- [ ] 模型输出解析失败要有明确的重试次数/退避和最终错误状态；
- [ ] 不得静默把坏 JSON 当 `ambiguity=[]` 或跳过问题；
- [ ] 增加 questioner 返回 malformed JSON/非 JSON/缺字段的回归测试。
- [ ] 门禁候选：注入坏 questioner 输出，CLI 不应 traceback，也不应继续执行。

## 现场

`vendor/agent-pap/pap/questioner.py:34-56`、
`planning_loop.py:124`、T15 日志 `/tmp/agent-pap-r2-t15i.log` 与
`/tmp/agent-pap-r2-t15l.log` · 相关：ERR-045


**后续修复（2026-12-21）**：`t15_runtime.ask` 对
`QuestionerOutputError` 做最多 2 次尝试（只重试格式错误，不吞掉坏输出）；
两次都失败才抛出。补充了“一次失败后成功”和“两次都失败必须报错”的测试。


**后续增强（2026-12-21）**：重试上限从 2 次提高到 4 次；agent-pap questioner
系统/用户提示强化为“单个合法 JSON 对象，不要 Markdown/代码块/尾随文字/
尾随逗号，双引号必须转义，无问题也必须返回 {"ambiguity":[]}”（commit
`b9eabc0`）。

**2026-12-26 复核补充**：questioner 已迁到 `workflow/questioner.py`，
`vendor/agent-pap` 已移除；当前重试/纯 JSON 约束在 `t15_runtime.py` 和
`workflow/questioner.py`。行为与状态 Fixed 仍成立。
