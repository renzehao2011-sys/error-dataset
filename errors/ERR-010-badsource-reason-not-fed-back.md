# ERR-010：`bad_source_retry` 的原因不回填，模型在同一个坑里重试 5 次

- **日期**：2026-12-04 ｜ **级别**：S0 ｜ **状态**：Fixed
- **模块**：L2 runner
- **分类**：agent-pap / 协议与执行

## 现象
基线首跑 29/60 = 48%，日志里 **178 次** `bad_source_retry`。
模型收到「重试」，但不知道**为什么**要重试，于是换个差不多的写法再撞一次。

## 根因
1. 失败原因存在 `obs_ctx["__error__"]` 里，但没进 `ctx_delta`
2. `build_user` 没有渲染 `error=` 字段
3. 机制缺口：**重试信号只传「失败」，不传「为什么失败」**

## 解决
链路打通：`obs_ctx["__error__"]` → `ctx_delta["error"]` → `build_user` 渲染 `error=`

## 预防
- [ ] 任何 retry 信号必须携带原因，否则等于让模型盲猜
- [x] 自动化：`tests/test_context_hygiene.py::test_retry_carries_error_reason`
      —— 第一轮改签名触发 bad_source_retry，断言下一轮 user 含 `error=` 且给出具体原因

## 现场
`runner.py:194` · 相关：ERR-009

## 影响面
29/60 → 54/60（14 条改善，0 条退步）
