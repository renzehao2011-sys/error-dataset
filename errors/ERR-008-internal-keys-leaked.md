# ERR-008：runner 内部键（`__error__` / `__refuse__`）漏进模型上下文

- **日期**：2026-12-04 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：L2 runner
- **分类**：agent-pap / 协议与执行

## 现象
`ctx = {k: v for k, v in obs_ctx.items() if k != "__same__"}` —— 只排除了 `__same__`。
`__error__`、`__refuse__` 会留在 ctx 里，随后被当成观测目标一起塞进 `obs=`。

## 根因
1. 内部状态和观测目标共用同一个 dict
2. 排除时按白名单逐个列举，新增内部键就会漏
3. 机制缺口：**没有「内部键命名规范」的守卫**

## 解决
`if not k.startswith("__")`，commit `c241c1c`

## 预防
- [ ] 内部状态一律 `__` 前缀，过滤时按前缀而非枚举
- [x] 自动化：`tests/test_context_hygiene.py::test_obs_has_no_internal_keys`

## 现场
`runner.py:179` · 相关：ERR-007
