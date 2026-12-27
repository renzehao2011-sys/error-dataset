# ERR-045：T15 初始 planner 把 task.parent 设成 plan_id，prepare 直接抛 traceback

- **日期**：2026-12-21 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：T15 初始规划 / `t15_driver.py`、`plan_state.py`
- **分类**：pap-longrun / 规划与任务契约

## 现象（贴原文，别总结）

T15 跑 R2 的一次重跑在 prepare 阶段中止：

```text
File "t15_driver.py", line 638, in _plan_from_draft
    plan = validate_plan(Plan(...))
File "plan_state.py", line 110, in validate_plan
    raise PlanValidationError(f"{task.id}: parent 不存在 {task.parent}")
plan_state.PlanValidationError: T1: parent 不存在 P1
```

planner 返回的两个任务都写了 `parent: P1`，而 `P1` 是 `plan_id`，不是任务 id。
T15 没有做结构规范化或友好拒绝，CLI 直接打印 traceback，任务无法开始。

## 根因

1. planner prompt/解析后的 `PlanDraft.tasks` 的 `parent` 语义没有和 `plan_id`
   对齐；模型把 plan id 当作根 parent；
2. `_plan_from_draft` 在构造 `Plan` 后直接调用 `validate_plan`，没有先把
   `parent == plan_id` 归一化为空，也没有捕获取舍并反馈给 planner；
3. 缺少覆盖 planner 输出非法 parent 的准备阶段回归测试；模型一次波动就能
   让整条长任务崩溃。

## 解决

**当时尚未修复（后续修复见文末）**。建议：
- 确认契约：根任务 parent 应为空；若模型返回 `plan_id`，在 adapter 归一化为空
  或在 planning_loop 重问，并记录到事件/日志；
- 对其它未知 parent 做结构化错误和一次重新规划，不让 traceback 冒到 CLI；
- 补测试：planner 返回 `parent=plan_id`、未知 parent、空 parent 三种情况。

## 预防

- [ ] 所有从模型输出转成内部 Plan 的字段要有白名单/规范化与明确错误；
- [ ] prepare 阶段的异常应转为可读的规划失败状态，不打印裸 traceback；
- [ ] 对 planner 的 parent 语义写清“根任务为空，非 plan_id”并做真实模型回归。
- [ ] 门禁候选：构造 parent=plan_id 的 PlanDraft，确认 T15 能修复/拒绝且不崩。

## 现场

`t15_driver.py:638`（`_plan_from_draft`）、`plan_state.py:110`
（`validate_plan`）· T15 运行日志 `/tmp/agent-pap-r2-t15k.log`
相关：ERR-041、ERR-043、ERR-044


**后续修复（2026-12-21）**：`T15Driver._plan_from_draft` 把
`parent == draft.plan_id` 规范化为根 `""`；其它未知 parent 抛 DriverError；
`t15_cli` 捕获 DriverError/ValueError 并打印 `prepare failed:` 返回 2。
新增规范化、未知 parent 两条 driver 测试（CLI 失败处理测试未补）。

**2026-12-26 复核补充 / 2026-12-27 修正**：修复 commit 为 `973a6e5`；
`tests/test_t15_cli.py` 没有 CLI 失败处理测试，只有 driver 的两条 parent
测试；原“新增 … CLI 失败处理测试”已改为未补。
