# ERR-069：重复 decision id 在任务保存为 done 后才抛异常

- **日期**：2027-01-02 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：T15 driver / DecisionQueue（`t15_driver.py`、`decision_gate.py`）
- **分类**：pap-longrun / 状态与决策

## 现象

executor 产出与 decision 队列已有 id 相同、内容不同的 `DecisionRecord` 时，
driver 先把任务 `store.save` 为 done，随后 `decision_queue.add()` 抛
`ValueError: decision id 重复：D1`，异常直接冒出 `run_step`；任务已标 done
与队列异常同时出现。

## 根因

1. executor 的 `decisions` 只在任务保存后按 id 加入队列，没有在保存前比较内容；
2. `DecisionQueue.add` 只按 id 拒绝，不区分“同内容重复”和“不同内容冲突”；
3. 冲突处理在保存之后，异常路径会留下已完成的任务。

## 解决

`decision_gate.decision_content_key` 提供忽略生命周期字段的内容键；driver
`_merge_outcome_decisions` 在保存任务前处理冲突：同内容幂等跳过，不同内容
fail-closed 返回 `failed`，不标 done；commit `b1e84ac`。回归：
`tests/test_decision_production.py::test_executor_duplicate_decision_id_same_content_is_idempotent`、
`::test_executor_conflicting_duplicate_decision_is_fail_closed`。

## 预防

- [x] decision 入队前先按 id + content key 检查，不能先保存任务
- [x] 同内容重复幂等、不同内容 fail-closed；异常不得留下 done 任务
- [x] 回归覆盖同内容/冲突两条路径

## 现场

`t15_driver.py:414`（`_merge_outcome_decisions`）、`t15_driver.py:1812`
（保存前冲突检查）、`decision_gate.py:291`（`decision_content_key`）·
commit `b1e84ac` ·
`tests/test_decision_production.py::test_executor_conflicting_duplicate_decision_is_fail_closed`
