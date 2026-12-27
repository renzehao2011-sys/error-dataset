# ERR-047：T15 planner 丢掉了原始任务里的验收标签/字段，executor 看不到完整契约

- **日期**：2026-12-21 ｜ **级别**：S1 ｜ **状态**：Mitigated
- **模块**：T15 初始规划 / planner_adapter、t15_driver
- **分类**：pap-longrun / 规划与任务契约

## 现象（贴原文，别总结）

原始 R2 任务文本明确要求：

- 三条件标签为 `full` / `核心3` / `选中(含核心)`；
- `run(cond_key,label)` 行字段包含 `n_tools/block_bytes/elapsed_ms`；
- `condition_tools` / `condition_block` / `main()` 的精确接口。

T15 生成了 T1/T2/T3 后，T2 的 `done_when` 只剩：

```text
experiments/tool_prune.py 提供 condition_tools(...)、condition_block(...)、
run(cond_key, label) 与 main()。
```

标签和 schema 细节都不在任务里。T2 的实现最终用了 `剪枝` / `核心+补` 等
不同标签，测试失败：

```text
FAILED test_main_runs_three_conditions_without_model
assert calls == ["全量12", "核心3", "选中(含核心)"]
          ['全量12', '剪枝', '核心+补']
```

T1 已能通过（select_with_core 实现正确），但 T2 无法看到原始任务的完整
验收契约。

## 根因

1. planner 把原任务压缩成多个 task，task 的 `done_when` 是模型摘要，没有
   强制保留原任务里“测试会检查的精确标签/字段/接口”；
2. `T15Driver` 执行时只把 `task.title` + `task.done_when` 传给 executor，
   没有把原始任务文本或完整验收契约带上；
3. 缺少“原任务验收项 → task.done_when”覆盖检查；模型一摘要，细节就丢。

## 解决

**当时尚未修复（后续实现见文末）**。建议：
- planner prompt 要求每个 task.done_when 逐项保留原任务相关验收字段/标签，
  或把原始任务文本/要求引用随 StepRequest 传给 executor；
- prepare 时检查原任务中的显式验收字段是否至少被某个 task.done_when
  覆盖，缺失则重规划/报错；
- 用本 R2 任务做真实回归，确认 T2 能得到完整 label/schema 契约。

## 预防

- [ ] 规划压缩不能丢掉验收测试依赖的精确字段；对任务输入做
      “验收关键字覆盖”检查。
- [ ] 对照失败时区分“planner 丢需求”与“模型不会实现”；
- [ ] 为 planner 增加回归：原任务包含精确 API/标签，生成的 done_when 必须覆盖。
- [ ] 门禁候选：prepare 后检查原始验收清单与任务 done_when 的覆盖情况。

## 现场

T15 运行日志 `/tmp/agent-pap-r2-t15n.log`（planner 输出的 T2 done_when 与
测试失败）· `planner_adapter.py`/`t15_driver.py:683`（executor 请求构造）
相关：ERR-044、ERR-041、ERR-046


**后续实现（2026-12-21）**：plan.events 保存原始任务，StepRequest 的
`source_task` 传入 executor；planner prompt 要求保留精确验收字段，并增加
initial/short planner 的无效 JSON 一次重试。仍待真实 T15 R2 跑通验证。
