# ERR-034：T19 的 NOW 取值和 driver 不一致且全 done 跳过终态，可能误判 unmapped 或漏掉结束空档

- **日期**：2026-12-21 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：T19 目标偏离 / `pap-longrun/goal_drift.py`、`t15_driver.py`
- **分类**：pap-longrun / 状态与决策

## 现象（贴原文，别总结）

1. `T15Driver._current_task` 在 `plan.now` 为空时会用
   `readiness(plan).ready[0]` 执行任务；旧 `GoalDriftMonitor._map_now`
   却只读 `plan.now`，把 `now` 为空直接记为
   `"plan.now 为空"`。一个合法 plan（now 为空但存在 ready 任务）会在
   driver 正常执行的同时被 T19 连续记 unmapped，最终误报
   `revise_required`。
2. `T15Driver.run_step` 曾在 `if all(task.status == "done")` 时直接返回
   idle，完全跳过 `drift.observe`；因此最后一个任务完成后到运行结束之间的
   终态没有目标映射检查，若 done 任务的 `done_when` 已不在已批准集合，
   仍会被当作正常完成。

复现：
- 构造 `plan.now=""` 且有 pending 任务的 plan，旧 `observe` 报未映射；
- 所有任务 done 但 done 任务 `done_when` 未命中 approved 集合时，旧 driver
  直接返回 idle，不返回目标偏离状态。

## 根因

1. T19 自己维护了一份与 driver 不同的“当前 NOW”定义；两边在 `now` 为空时
   分歧。
2. 终态被当作“没有步骤所以无需检查”，把“没有 NOW”误当成“没有需要验证的
   终态映射”。
3. 结构化检查过度信任 O1 的保存时校验，默认所有 done 任务永远合法。

## 解决

- `_effective_task` 使用与 driver 相同的规则：`plan.now` 指向未完成任务时
  用它，否则取 `readiness(plan).ready[0]`。
- 所有任务 done 时执行**终态检查**：每个 done 任务的 `done_when` 必须非空、
  在 `plan.done_when` 且命中 `approved_done_when`；不通过返回
  `revise_required`，通过才让 driver 返回 idle。
- `run_step` 把 `drift.observe` 移到 all-done 返回 idle 之前。
- 测试：`test_monitor_uses_ready_task_when_plan_now_is_empty`、
  `test_monitor_terminal_check_blocks_done_task_with_unapproved_mapping`、
  `test_driver_runs_terminal_drift_check_before_idle`。
- commit `abb54b0`（有效 NOW）与 `00edef0`（终态检查）。

## 预防

- [ ] 任何分档 gate 的“当前对象”必须复用 driver 的同一解析规则，不要
      复制一份简化定义。
- [ ] 终态/空闲/完成这类特殊状态也要有结构化检查，不能用“无步骤”跳过。
- [ ] 回归测试同时覆盖正常终态通过和异常终态阻断，且断言阻断发生在
      executor/gate 之前。
- [x] 自动化：`tests/test_goal_drift.py` 对应 3 条测试。
- [ ] 已知残余：`unmapped_streak` 仍按 `observe` 调用次数累计，失败重试同一
      NOW 也会增加；当前正常 plan 不产生 unmapped，后续按真实项目数据再决定
      是否改成 distinct NOW key。

## 现场

`goal_drift.py:197`（有效任务）/ `goal_drift.py:239-256`（终态检查）、
`t15_driver.py:693-726`（run_step 检查顺序）· 修复 commit
`abb54b0` / `00edef0` · 相关：ERR-032、ERR-033
