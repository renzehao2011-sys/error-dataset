# ERR-032：多 done_when 下“NOW 只映射 1 条”恒真，T19 每个正常任务都报 WARN

- **日期**：2026-12-21 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：T19 目标偏离 / `pap-longrun/goal_drift.py`
- **分类**：pap-longrun / 状态与决策

## 现象（贴原文，别总结）

2026-12-21 重跑 A/B/C 三条真实长任务时，每个任务都出现一条：

```
drift.warn {"reason":"当前 NOW T1 只映射到 1 条 done_when（共 7 条）：
src/order.py ...","mapped":["src/order.py ..."],"plan_revision":1}
```

A/B/C 各报 3 次（每条任务一次）。正常执行路径上几乎所有任务都会 WARN，
无法把真实的目标偏离和普通推进区分开。

复现：用 `acceptance/runs/reproduce_initial.py` 重建任一任务，跑一次
`t15_cli ... --run`，看 `plan.events.jsonl` 里的 `drift.warn`。

## 根因

1. O1 的 `Task.done_when` 是**单个字符串**，且校验要求当前 NOW 任务的
   `done_when` 属于 `plan.done_when`；正常任务按结构只会映射 1 条。
2. `T15Driver._plan_from_draft` 又把 planner 的高层 `done_when` 和每个任务
   的 `done_when` 合并进 `plan.done_when`，正常 plan 通常有 7 条判据；
   `len(approved_done_when) > 1 and len(mapped) == 1` 在任何正常任务上恒真。
3. 机制缺口：WARN 判据没有和当前 plan 实际数据结构做取值范围/可达性校验，
   把一个恒真条件当成了“轻度偏离”信号。

## 解决

移除“多 done_when 只映射 1 条”的 partial-mapping WARN。新 WARN 只用于真实
结构信号：

- 经审批的 `done_when` 偏离初始基线；
- 连续未映射但还没到 REVISE 阈值（1..limit-1）。

补充回归测试 `test_monitor_normal_multi_criteria_does_not_warn`、
`test_monitor_warns_when_approved_done_when_changes_from_baseline`。
commit `48954ef`。

## 预防

- [ ] 新增任何分档判据前，先写出它在当前数据模型下的取值范围/恒真边界；
      必须用正常 fixture 跑一条“默认不误报”的断言。
- [ ] 不要靠“去重”掩盖恒真判据；去重只降低日志噪声，不修复判据本身。
- [x] 自动化：`tests/test_goal_drift.py::test_monitor_normal_multi_criteria_does_not_warn`
      （正常多 done_when 任务不得产生 WARN）。
- [ ] 门禁候选：把正常 A/B/C 快照跑一遍 T19，要求 `drift.warn == 0`、
      `drift.revise_required == 0`（无变更时）。

## 现场

`goal_drift.py:31`（`DriftPolicy`）/ `goal_drift.py:219`（`observe`）
· 修复 commit `48954ef` · 相关：ERR-033、ERR-022、ERR-026
