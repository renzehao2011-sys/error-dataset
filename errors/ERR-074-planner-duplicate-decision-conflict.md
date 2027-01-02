# ERR-074：planner 重复 decision id 的不同内容被静默丢弃

- **日期**：2027-01-02 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：T15 driver（`t15_driver.py`）
- **分类**：pap-longrun / 规划与任务契约

## 现象

`_add_planner_decisions` 只按 id 跳过；规划器重复提出相同 id 但内容不同的
`DecisionRecord` 时只留下 `duplicate_skipped` 日志，可能误导为“已记录”，
原决策也被视为理应保留。

## 根因

planner decision 入队只检查 id 是否存在，没有比较内容 key；相同/冲突都走
同一条跳过路径，日志无法区分。

## 解决

比较 content key：同内容跳过，不同内容记录 `decision.proposed_conflict`，
保留原决策不覆盖；commit `15a431d`。回归：
`tests/test_decision_production.py::test_planner_duplicate_decision_conflict_is_logged_not_overwritten`。

## 预防

- [x] 去重日志区分“重复相同”和“冲突不同”
- [x] 冲突记录 plan 事件，不静默覆盖原决策
- [x] 回归覆盖 planner 重复 id 冲突

## 现场

`t15_driver.py:365`（`_add_planner_decisions`） ·
commit `15a431d` ·
`tests/test_decision_production.py::test_planner_duplicate_decision_conflict_is_logged_not_overwritten`
