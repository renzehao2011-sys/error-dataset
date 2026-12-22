# ERR-040：R2 的 selected 在 coupon 任务上恒等于 core，90 calls 不能验证核心外智能选择

- **日期**：2026-12-21 ｜ **级别**：S2 ｜ **状态**：Mitigated
- **模块**：agent-pap R2 工具剪枝复核 / `experiments/tool_prune.py`
- **分类**：通用 / 证据与测量

## 现象（贴原文，别总结）

R2 预注册三条件 full/core/selected，对 `ab.TASKS` 的 6 个 coupon 任务各跑 5 次：

```text
full        12 tools   30/30
core         3 tools   30/30
selected     3 tools   30/30
```

`condition_tools()` 对六个任务算出的 `selected` 全部都是
`["observe", "act", "verify"]`，与 `core` 完全相同；核心外的 9 个工具
（如 deploy/notify/sql_query）没有一个被任务文本的 triggers 命中。

## 根因

1. coupon 任务只触发 `act` 等核心关键词，工具集中 9 个非核心工具的触发词
   不在任务文本里；
2. `select_with_core` 的工具选择依赖简单 trigger 命中，本次任务集没有能
   区分“core 对照”和“任务条件化额外选择”的样本；
3. 因此 90 calls 只能验证“保留核心后删掉无关工具不掉 PASS”，无法验证
   Shapley/NSGA-II 等核心外智能选择是否有效。

## 解决

**尚未修复**：已在 `docs/TOOL_PRUNING_RECHECK.md` 明确记录这个覆盖边界，
不把 30/30 当作智能工具选择结论；真实模型结论保持限定。

待做：增加会触发非核心工具的任务/工具集（或真实 tool-call harness），
分别报告“能力边界”和“核心外选择”的收益；在此之前不启用生产剪枝。

## 预防

- [ ] 设计对照组时先检查条件是否真的不同：`selected` 至少要有任务不等于
      `core`；如果全相等，实验没有测试处理效应。
- [ ] 结论只能覆盖实际被触发的条件；coupon 任务结果不能外推到核心外工具。
- [ ] 工具清单只是 prompt 文本、模型不能真实调用时，不能宣称验证了工具调用
      能力。
- [x] 文档/结果记录：R2 90 calls 边界、`tool_prune_recheck.json`。
- [ ] 门禁候选：预注册实验先 assert 条件可区分，再开始真模型调用。

## 现场

`agent-pap/experiments/tool_prune.py`（`condition_tools`/`run`）、
`experiments/results/tool_prune_recheck.json`（90 rows）、
`docs/TOOL_PRUNING_RECHECK.md:6` · commit `c3a0a6c`
相关：ERR-039、ERR-041、ERR-026


**2026-12-23 复核补充**：后续已做 R2-ext（3 个带
`sql_query`/`notify`/`git_commit` 触发词的任务，45 calls），`selected` 不再等于
`core`；full/core/selected = 14/15、15/15、13/15，文本工具表没有显示收益。
原始 90 calls 的边界仍然成立，但后续实验已给出核心外触发数据；错误集状态
从 Open 改为 Mitigated。
