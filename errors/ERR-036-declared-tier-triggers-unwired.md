# ERR-036：分档触发条件声明了但没接线：O4 key-node triggers 与 DecisionGate milestone/budget 条件不可达

- **日期**：2026-12-21 ｜ **级别**：S2 ｜ **状态**：Open
- **模块**：O4 审查触发 / O6 DecisionGate / `pap-longrun/t15_driver.py`
- **分类**：pap-longrun / 状态与决策

## 现象（贴原文，别总结）

1. `checkpoint_review.review_triggers(ReviewTriggerInput(...))` 支持
   `commit` / `merge` / `changed_goal` / `changed_deps` /
   `consecutive_failures` / `budget_threshold` / `error_promotion` /
   `irreversible` 等 trigger；仓库里只有 `tests/test_checkpoint_review.py`
   调用它。`T15Driver` 只在任务完成（或 milestone 模式下全部任务完成）时
   调用 `run_checkpoint_review(trigger="marked_done")`，上述触发器从未接入。
2. `decision_gate.review_trigger` 接受 `milestone_done=False`、
   `budget_exhausted=False` 参数明确列在 progress 条件中；但
   `T15Driver` 调用 `self.decision_queue.trigger(steps=..., step_limit=...,
   artifacts=..., artifact_limit=...)` 从未传这两个参数。对应两个 progress
   触发条件实际不可达。

复现：全仓 grep `review_triggers(` 只有测试调用；grep
`milestone_done=` / `budget_exhausted=` 在 T15 driver 中无调用点。

## 根因

1. 先写了分档协议/函数和单测，但没有做 driver 的调用接线集成测试；
2. “声明有触发器”与“真实运行时会触发”没有一一对应的验收项；
3. 与 ERR-026/ERR-022 同形：条件写在文档/API 里，但不在生产路径上。

## 解决

**尚未修复，已登记待办**：
- `T15-R6`：O4 key-node triggers 接入 T15Driver（或在协议中明确只在
  marked_done/milestone 使用）；
- `T15-R7`：DecisionGate `milestone_done` / `budget_exhausted` 由 driver
  传入（或明确不支持并删除不可达参数）。

当前未把它当成分档触发“已实现”；T15/T19/T20 整体验收不因此通过。

## 预防

- [ ] 每新增一个 trigger/阈值条件，必须同时写一个“生产路径会调用它”的集成
      测试；仅函数单测不算接线。
- [ ] 定期扫描协议/API 参数名在 driver 中的真实调用点，零调用视为 gap。
- [ ] 门禁候选：`grep`/AST 检查声明的 trigger 字段是否都有生产调用；
      或端到端注入 trigger 输入，断言 driver 返回对应 review/progress 状态。

## 现场

`checkpoint_review.py:70`（`review_triggers`）、`decision_gate.py:299-340`
（`review_trigger` 参数）、`t15_driver.py:897-901`（未传 milestone/budget）、
`docs/TODO.md` 的 `T15-R6` / `T15-R7`，commit `00edef0` 记录登记。
相关：ERR-026（死阈值）、ERR-022（假检查）、ERR-032/033/034/035
