# ERR-033：达到阈值后“永久为真”：预算预警按 plan revision 重报、DecisionGate progress 每步重验

- **日期**：2026-12-21 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：T15 预算预警 / O6 DecisionGate / `pap-longrun/t15_driver.py`、`decision_store.py`
- **分类**：pap-longrun / 状态与决策

## 现象（贴原文，别总结）

1. 预算预警 `_maybe_warn_budget` 用 `key = (plan.revision, "tokens")` 去重；
   但 plan revision 在每次任务激活/完成都会变化。一旦累计 tokens 达到
   `cost_warn_ratio`，每个后续步骤都会重新写一条 `budget.warning`，而不是
   只在达到阈值时写一次。
2. DecisionGate 的 progress 触发把 `self.decision_steps` 和
   `len(self.decision_artifacts)` 直接作为累计值传给 `review_trigger`。
   达到 `decision_step_limit` / `decision_artifact_limit` 后，每个后续步骤
   都会再次命中 `>=` 条件，反复调用 progress reviewer 或反复要求人工验收。

复现：设置 `decision_step_limit=2`，用带 reviewer 的 4 步任务连续跑；
修复前第 2、3、4 步都会触发 progress（修复后只在第 2 步，下一次周期再触发）。
预算预警用已有 `test_budget_token_warning_is_logged_once`，把步骤扩到 2 步
即可看到旧逻辑重复写日志。

## 根因

1. 分档判据对**累计值**使用 `>=`，却没有“自上次验收/预警以来的基线”或
   等价复位；阈值一旦达到，条件永久为真。
2. 预算告警的 dedupe key 含有每步变化的 `plan.revision`，看似去重，实际
   每个 revision 都会重新放行。
3. 只有“第一次达到”的测试，没有“超过阈值后继续跑”的反向测试；测试没有
   观察多次步骤是否重复触发。

## 解决

- 预算告警 key 改为 `(tokens 预算, cost_warn_ratio)`，同一预算/比例只告警
  一次（预算变更才会重新进入预警）。
- `decisions.json` 增加持久化的 `progress_steps` / `progress_artifacts`
  基线；progress 触发时用增量检查，并在一次 progress 验收完成（reviewer
  或 headless assumed）后重置基线。
- 回归测试：
  - `test_budget_token_warning_is_logged_once` 改为跑 2 步并断言只记 1 次；
  - `test_progress_threshold_does_not_retrigger_every_step` 断言阈值后下一步
    不重复触发。
- commit `abb54b0`。

## 预防

- [ ] 凡 `>= 阈值` 的分档判据，先写清楚**观察窗口/基线/周期**；累计值
      必须配“上次验收位置”或周期复位。
- [ ] 去重 key 不能包含每步都会变化的字段（如 plan revision），否则 dedupe
      是假去重。
- [ ] 触发类测试必须覆盖“超过阈值后继续执行”，验证不会每步重复触发。
- [x] 自动化：`tests/test_t15_driver.py::test_budget_token_warning_is_logged_once`、
      `test_progress_threshold_does_not_retrigger_every_step`。
- [ ] 门禁候选：用 fake reviewer/cost ledger 跑超阈值多步，断言每周期只触发一次。

## 现场

`t15_driver.py:551-561`（预算预警 key）、`t15_driver.py:897-901`（progress
增量）、`t15_driver.py:1112-1114`（重置基线）、`decision_store.py:17-22`
（持久化基线）· 修复 commit `abb54b0`
相关：ERR-032、ERR-015（恒真断言）、ERR-026（死阈值）
