# ERR-049：planner 返回非法 JSON 直接让 prepare 失败，没有重试

- **日期**：2026-12-21 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：T15 初始/短程规划 / `planner_adapter.py`
- **分类**：pap-longrun / 规划与任务契约

## 现象（贴原文，别总结）

T15 R2 重跑在 prepare 阶段失败：

```text
prepare failed: invalid planner JSON: Expecting ',' delimiter
```

这是第 2 次 T15 prepare 因模型 planner 输出被格式解析卡住（前一次是
questioner 非 JSON，ERR-046）。

## 根因

1. `make_initial_planner` / `make_short_planner` 只调用模型一次并直接
   `parse_*_plan`；`PlannerOutputError` 没有重试；
2. planner 系统提示虽有“只输出 JSON”，但没有明确禁止 Markdown 代码块、
   尾随逗号、尾随文字等常见破坏格式；
3. 格式错误会直接向上抛到 CLI，任务根本进不了执行。

## 解决

**已修复（2026-12-21）**：
- initial/short planner 都增加最多 4 次尝试；只在最后一次仍失败时抛出；
- 系统提示强化为“单个合法 JSON 对象，不要 Markdown/代码块/尾随文字/尾随
  逗号，字符串双引号必须转义”；
- 补了“第一次坏 JSON、第二次成功”的 initial/short planner 测试。

## 预防

- [ ] 模型输出解析与业务执行分离，解析失败在规划层有限重试并记录；
- [ ] JSON 约束要具体写出禁止项，而不只是“返回 JSON”；
- [ ] 测试覆盖 bad→good 与连续 bad 两条路径。
- [x] 自动化：`tests/test_planner_adapter.py`。

## 现场

`planner_adapter.py`（`make_initial_planner`/`make_short_planner`）、
T15 运行日志 `/tmp/agent-pap-r2-t15p.log` · 相关：ERR-046、ERR-047
