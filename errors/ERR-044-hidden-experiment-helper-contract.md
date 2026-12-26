# ERR-044：R2 验收测试依赖未写进任务契约的内部 helper，T15 实现成另一套接口

- **日期**：2026-12-21 ｜ **级别**：S2 ｜ **状态**：Mitigated
- **模块**：R2 T15 对照任务 / `experiments/tool_prune.py`、验收测试
- **分类**：通用 / 契约与接口

## 现象（贴原文，别总结）

T15 的 T1 已实现 `select_with_core` 并通过自己的单测；T2 改
`experiments/tool_prune.py` 时，验收测试却直接调用：

- `condition_tools(task, tools)`
- `condition_block(task, key, tools=TOOLS)`
- `run(cond_key, label)`，并断言 row 含 `n_tools/block_bytes/elapsed_ms`；
- `main()` 的标签和结果 JSON 结构。

而任务文本只写了“按任务文本计算 full/core/selected；main 报告六项指标”，
没写这些 helper 名/签名。T15 生成了 `run(cond)` 等另一套内部接口，测试报：

```text
FAILED test_main_runs_three_conditions_without_model
TypeError: fake_run() missing 1 required positional argument: 'label'
```

## 根因

1. 验收测试是白盒测试，依赖参考实现的内部函数名和调用签名；
2. 任务说明只给行为目标，没有把测试会调用的接口写成契约；
3. 结果把“任务语义/接口未定义”暴露成了模型失败，不能直接当作能力结论。

## 解决

**已缓解**：在 `docs/TOOL_PRUNING_RECHECK.md` 第 7 节补写 helper API、row
字段、main 标签和结果文件结构；后续 T15 任务文本携带同一契约。最新一次 T15
重跑在初始 questioner 阶段遇到非法 JSON（尚未进入实现），R2 对照仍未完成。
未把测试改成黑盒；如果不希望暴露内部实现，应改为只测公开行为。

## 预防

- [ ] 任务文本必须列出验收测试直接调用的所有函数名/签名/字段；否则就不是
      一个封闭任务。
- [ ] 优先黑盒验收；白盒 helper 测试必须作为明确公开契约的一部分。
- [ ] 对照失败先分账：任务接口/测试、compiler、executor、模型实现。
- [x] 文档契约已补；待重跑验证。
- [ ] 门禁候选：任务启动前用参考测试和任务文本做一次接口清单核对。

## 现场

`docs/TOOL_PRUNING_RECHECK.md` 第 7 节（2026-12-21 契约）、
`agent-pap/tests/test_tool_prune_recheck.py:45-55`、
`/tmp/agent-pap-r2-t15h.log`（实验记录，不在仓库）
相关：ERR-041、ERR-043

**2026-12-26 复核补充**：契约 commit 是 `2b57d80`；后续 T15 已到 T1 通过、
T2 因标签/格式失败，R2 仍未验收。原“最新一次只到 questioner 阶段”已过期。
