# ERR-072：O4 human_required=true 被忽略，任务继续推进

- **日期**：2027-01-02 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：T15 driver（`t15_driver.py`）
- **分类**：pap-longrun / 执行与验收

## 现象

reviewer 返回 `verdict=PROCEED` 但 `human_required=true` 时，step、key-node、
irreversible 三条 O4 路径未停在人工，任务可能继续推进。

## 根因

1. O4 处理只按 verdict 分支，没有把独立的 `human_required` 信号当作人工停点；
2. `PROCEED` 直接进入保存/推进逻辑，绕过 review_queue 与人工确认；
3. 缺少覆盖 `PROCEED + human_required` 的回归断言。

## 解决

driver 三条 O4 路径检查 `human_required`，转为 `human_review_needed`、加入
review_queue（必要时写 pending review），不保存任务为 done；T22 对
`human_review_needed` 只允许 stop；commit `6325664`、`b1e84ac`。回归：
`tests/test_t15_driver.py::test_review_human_required_stops_even_on_proceed`、
`tests/test_decision_production.py::test_irreversible_o4_human_required_stops_for_human`。

## 预防

- [x] `human_required` 作为独立于 verdict 的安全信号检查
- [x] step/key-node/irreversible 三条路径都覆盖
- [x] `PROCEED + human_required` 回归测试

## 现场

`t15_driver.py:1956`（key-node）、`:2086`（step）、`:2214`（irreversible） ·
commit `6325664`、`b1e84ac` ·
`tests/test_t15_driver.py::test_review_human_required_stops_even_on_proceed`
