# ERR-042：T15 的全局 --test 覆盖每任务 verify，T1 会用错验收测试

- **日期**：2026-12-21 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：T15 executor/CLI / `pap-longrun/agent_pap_executor.py`、`t15_cli.py`
- **分类**：pap-longrun / 执行与验收

## 现象（贴原文，别总结）

R2 对照任务有 3 个任务：T1 的 `verify` 是
`pytest tests/test_select_tools.py -q`，T2/T3 的 `verify` 是
`pytest tests/test_tool_prune_recheck.py -q`。运行 T15 时如果命令行传了：

```bash
python3 t15_cli.py ... --test tests/test_tool_prune_recheck.py
```

executor 对每个任务都使用全局 `test_path`，T1 修改 `pap/select_tools.py`
后实际跑的是 `tests/test_tool_prune_recheck.py`，而不是 T1 的
`tests/test_select_tools.py`。T1 因而反复 E_MAX_TURNS/E1，T2/T3 没机会执行；
去掉 `--test` 后 T1 能正确实现 `select_with_core` 并通过自己的测试。

## 根因

1. `t15_cli --test` 是单值，传给 `make_agent_pap_executor` 后对所有任务生效；
2. executor 优先用显式 `test_path`，只在为空时才从 `task.verify`/`title`
   推导；多任务 plan 每个任务可以有不同 `verify`，但该入口没有冲突检测；
3. 我们构造 R2 任务时把单任务验证参数当成整轮参数传了，T15 没有告警。

## 解决

**当时尚未修复**（后续修复见文末）：本次已改为不传 `--test`，让 executor 按各任务 verify 推导测试；
T15 侧应增加：多任务计划下禁止/警告全局 `--test` 与 task.verify 冲突，
或让 `--test` 只作用于单任务入口；并补多任务不同 verify 的集成测试。

## 预防

- [ ] CLI 参数如果会覆盖任务级字段，必须检测“多任务/冲突”并拒绝或警告。
- [ ] 验收测试应断言每个任务执行的是自己 `verify` 指定的文件；至少造两个
      不同 test_path 的任务做集成测试。
- [ ] 失败时先检查“用错测试文件” vs 模型不会做；不要把全局参数造成的失败
      当模型缺陷。
- [ ] 门禁候选：`t15_cli --test` 与多任务 plan 同时使用时，若任务 verify
      不一致则报错退出。

## 现场

`agent_pap_executor.py:77-90`（test_path 优先）、`t15_cli.py:48`（--test）·
R2 对照日志 `/tmp/agent-pap-r2-t15d.log` 与 `/tmp/agent-pap-r2-t15f.log`
相关：ERR-041


**后续修复（2026-12-21）**：`t15_cli` 在 prepare 后检查全局 `--test` 与每个
任务的 verify；冲突则返回 2；`agent_pap_executor` 在 executor 内也拒绝静态
test_path 与 task.verify 冲突（ValueError）。新增 CLI/executor 回归测试。

**2026-12-26 复核补充**：T31-d 后 `agent_pap_executor.py` 已删除；当前冲突
检查在 `core/executor.py`（以及 `t15_cli.py`），修复行为已迁移。
