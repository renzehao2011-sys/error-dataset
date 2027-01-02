# ERR-070：pending review 序列化重复决策抛 ValueError

- **日期**：2027-01-02 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：T15 driver（`t15_driver.py`）
- **分类**：pap-longrun / 状态与决策

## 现象

reviewer 开启时，自定义/重复 executor 返回同一 id 的 decision 列表；
`_write_pending_review` 构造 `DecisionQueue(outcome.decisions)` 抛
`ValueError: decision id 重复：D1`，在保存/审查前异常退出。

## 根因

pending review 写入没有复用入队前的去重结果，`StepOutcome.decisions` 直接
进入 `DecisionQueue` 构造器；重复 id 在序列化阶段才触发。

## 解决

`_write_pending_review` 按 id 去重后序列化；commit `15a431d`。回归：
`tests/test_decision_production.py::test_duplicate_decision_with_pending_review_is_serializable`。

## 预防

- [x] 从 `StepOutcome.decisions` 构造 `DecisionQueue` 前先去重
- [x] 自定义 executor 重复 id 的 pending review 回归
- [ ] 可选：统一一个 decision 合并/去重 helper 供所有入口复用

## 现场

`t15_driver.py:583`（`_write_pending_review`） ·
commit `15a431d` ·
`tests/test_decision_production.py::test_duplicate_decision_with_pending_review_is_serializable`
