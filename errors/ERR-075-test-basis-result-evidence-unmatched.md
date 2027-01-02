# ERR-075：test basis 的 test-result 证据未参与任务匹配

- **日期**：2027-01-02 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：T15 driver（`t15_driver.py`）
- **分类**：pap-longrun / 状态与决策

## 现象

增加 `test-result:PASS/FAIL <paths>` evidence 支持初期，代码解析了该格式，
但没有把解析结果纳入任务/测试路径匹配，`snapshot=pass` 的 test basis 仍为
`unknown`。

## 根因

1. 新 evidence 格式只加入了读取解析，未加入 `matched` 条件；
2. 已有测试只覆盖 `tests:` 文本列表，没有覆盖 `test-result:`；
3. 格式解析、任务匹配、状态折叠三个环节没有一起验证。

## 解决

`matched` 同时检查 `result_evidence`；PASS→intact、FAIL→invalidated；commit
`8c9b79f`。回归：
`tests/test_decision_production.py::test_basis_recompute_observes_test_result_evidence`、
`::test_basis_recompute_supports_test_result_lines`。

## 预防

- [x] 新增 evidence 格式同时测试解析、匹配、状态折叠
- [x] 缺失/失败/PASS 三类 test basis 回归
- [x] 旧 `tests:`/verify evidence 语义保留

## 现场

`t15_driver.py:490-517`（test basis 观察） ·
commit `8c9b79f` ·
`tests/test_decision_production.py::test_basis_recompute_observes_test_result_evidence`
