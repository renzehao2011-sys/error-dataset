# ERR-071：非法 rework 的 AttributeError 漏出 E_BAD_DECISION

- **日期**：2027-01-02 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：core executor / decision parser（`core/executor.py`、`decision_gate.py`）
- **分类**：pap-longrun / 状态与决策

## 现象

decision JSON 的 `rework` 中某选项值为 `null`（例如 `{"A": null}`）时，
`decision_from_dict` 在 `value.get(...)` 抛
`AttributeError: 'NoneType' object has no attribute 'get'`；executor 的异常
捕获未包含 `AttributeError`，异常路径逃出，未转成 `E_BAD_DECISION`。

## 根因

1. `_record_from_dict` 对 malformed `rework` 内的值未做类型检查；
2. executor 的 decision 解析异常集合只有 `KeyError/TypeError/ValueError`，
   漏掉 `AttributeError`。

## 解决

`core.executor` 校验 decision 时捕获 `AttributeError`，统一转
`E_BAD_DECISION` fail-closed；commit `b1e84ac`。回归：
`tests/test_core_executor.py::test_executor_rejects_malformed_decision_rework`。

## 预防

- [x] 模型输出解析边界统一捕获 `KeyError/TypeError/ValueError/AttributeError`
- [x] malformed `rework` 的负向回归测试
- [ ] 可选：解析器本身对 `rework` 值做显式类型校验

## 现场

`core/executor.py:359`（异常捕获）、`decision_gate.py:274-281`（`rework` 解析） ·
commit `b1e84ac` ·
`tests/test_core_executor.py::test_executor_rejects_malformed_decision_rework`
