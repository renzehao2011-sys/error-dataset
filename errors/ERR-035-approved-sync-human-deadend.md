# ERR-035：T19 的已批准 done_when 同步信任当前 plan，手工改动可绕过审批；HUMAN 阻断没有恢复出口

- **日期**：2026-12-21 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：T19 人工审批 / `pap-longrun/goal_drift.py`、`t15_driver.py`、`t15_human.py`
- **分类**：pap-longrun / 状态与决策

## 现象（贴原文，别总结）

1. `_sync_changes` 看到最新带 `approval` 的 `plan.updated` 事件后，直接执行：

```python
if latest.data.get("approval"):
    state.approved_done_when = plan.done_when
```

若审批变更之后又手工改了 `plan.md`（revision 不变、无对应事件），下一次
`observe` 仍会把手工内容当成 approved，绕过 `ApprovalRequired` 的审批边界。
2. `human_reproject_required` 状态下调用 `submit_revise`，`record_revise`
   会把状态重置为 active；但下一次 `observe` 又会从 `plan.events` 重算
   `done_when_changes_after_revise >= 2`，立即重新进入 HUMAN。看起来恢复了，
   实际没有任何可继续执行的出口。

复现：
- 保存带 approval 的 done_when 变更后，用同 revision 的 Plan 对象或手工改
  `plan.md` 增加额外 done_when，旧同步逻辑会接受；
- 触发 HUMAN 后再 `submit_revise`，下一次 `run_step` 仍返回
  `human_reproject_required`。

## 根因

1. 审批状态绑定在“当前文件内容”，没有绑定到产生它的具体事件 revision 和
   历史快照；当前 plan 是可变输入，不能当作审批凭证。
2. HUMAN 是终态但缺少显式状态转换；`record_revise` 只清内存字段，未清
  human 判定依据，导致假恢复。
3. 没有针对“审批后再手工改文件”和“终态恢复”的反向测试。

## 解决

- `DriftState` 增加 `approved_done_when_revision`；同步时只处理比已同步
  revision 更新的带 approval 事件，并通过 `_plan_at_revision` 读取该
  revision 对应的当前/历史快照，不直接信任当前 plan.done_when。测试
  `test_approved_done_when_sync_does_not_accept_later_manual_edit`。
- 增加显式重新立项入口：
  - `GoalDriftMonitor.reset_human(reason, plan)`：把当前 plan 作为新基线、
    清空 revise 计数；
  - `T15Driver.reproject(reason)` 与 `t15_human.py drift-reproject`；
  - HUMAN 状态下 `submit_revise` 抛出 DriverError，避免假恢复。
- 测试：`test_driver_reproject_clears_human_block` 等。commit `abb54b0`。

## 预防

- [ ] 审批/授权类状态必须绑定事件 revision 或内容 hash，不能读取“当前文件”
      作为旧审批的等价物；同步前先校验版本/快照。
- [ ] 每一个停机/阻断状态都要定义显式的恢复状态转换，不能靠修改普通业务
      方法顺带清除。
- [ ] 为“批准后手改”“阻断后普通操作”补反向测试。
- [x] 自动化：`tests/test_goal_drift.py` 手工编辑拒绝 + reproject 测试。
- [ ] 门禁候选：手工修改 plan.md 的保护字段后，检查 T19 仍 fail-closed；
      HUMAN 状态只能通过显式 reproject 变更。

## 现场

`goal_drift.py:164-168`（approved 同步）、`goal_drift.py:371`（reset_human）、
`t15_driver.py:1067`（submit_revise）/ `t15_driver.py:1116`（reproject）、
`t15_human.py`（drift-reproject）· 修复 commit `abb54b0`
相关：ERR-034、ERR-032、ERR-022（假恢复/自陈）
