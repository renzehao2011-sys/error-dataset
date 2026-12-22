# ERR-041：R2 验收任务没定义 limit 语义，T15 实现成“额外工具数上限”而失败

- **日期**：2026-12-21 ｜ **级别**：S2 ｜ **状态**：Mitigated
- **模块**：R2 T15 对照任务 / `agent-pap/tests/test_select_tools.py`、任务说明
- **分类**：通用 / 契约与接口

## 现象（贴原文，别总结）

T15 对照 R2 时把任务拆成 T1/T2/T3，T1 生成 `select_with_core`，但测试失败：

```
FAILED tests/test_select_tools.py::test_select_with_core_limit_never_cuts_core
AssertionError: assert ['observe', 'act', 'verify', 'deploy'] ==
                ['observe', 'act', 'verify']
```

T15 的实现文档写着“limit 只约束非核心段长度（0 = 只留核心）”；参考实现/
测试则要求 `limit` 是总工具数上限：`limit=2` 时仍返回 3 个核心工具，
不能把 `limit` 当作额外核心外工具预算。T1 随后 E_MAX_TURNS/E1，T2/T3 未执行。

## 根因

1. 任务文本只写“limit 不能截掉已有核心工具”，没有定义它是“总数”还是
   “核心外额外数”；
2. 参考答案的内部文档写了总数语义，但没有作为任务契约传给 T15；
3. 验收测试单独看不足以消除参数语义歧义；T15 与参考实现做出了两种都
   看似合理的解释。

## 解决

**已缓解**：在 `docs/TOOL_PRUNING_RECHECK.md` 明确
`select_with_core(limit=...)` 的契约：limit 是总返回数上限；核心工具永不
删；若 limit 小于核心数，返回全部核心工具（总数可超过 limit）。后续 T15
任务文本必须携带这段语义并重跑，才能判断其它实现缺陷。T15 的具体失败
根因是任务定义而非 T19/allowlist。

## 预防

- [ ] 每个会被验收测试检查的参数，在任务文本和参考契约里写清“计数对象、
      边界、特殊值”；不能只写“不要截核心”。
- [ ] 对 `limit` 至少测 `limit < len(core)`、`limit == len(core)`、
      `limit > len(core)` 三档，并先跑参考实现确认。
- [ ] T15 对照任务失败时先分账：任务语义 / 测试 / 执行器 / 模型能力。
- [x] 文档已补契约；待 T15 重跑验证。
- [ ] 门禁候选：任务生成器必须带参数语义摘要，否则不启动长任务。

## 现场

`agent-pap/tests/test_select_tools.py:54`（limit 核心测试）、
`agent-pap/pap/select_tools.py`（参考 `select_with_core`）、
T15 运行日志 `/tmp/agent-pap-r2-t15d.log`（实验记录，不在仓库）
· 相关 commit `c3a0a6c`/`164e876` 相关：ERR-037、ERR-040
