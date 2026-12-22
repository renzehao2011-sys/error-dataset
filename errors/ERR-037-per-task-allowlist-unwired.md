# ERR-037：run_task 声称按任务收窄 allowlist，但 Worker 一直只用全局 ALLOW

- **日期**：2026-12-21 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：agent-pap 任务级 allowlist / `pap/executor.py`、`pap/run_task.py`
- **分类**：agent-pap / 协议与执行

## 现象（贴原文，别总结）

`run_task.resolve_paths` 的说明写着“决定 allowlist 里放哪些文件”，优先级是
命令行 `--paths` > 任务点名的文件 > 全部源码；测试也断言任务点名时
`resolve_paths` 只返回那个文件。

但 `executor.Worker._allowed` 实际写的是：

```python
if not any(fnmatch.fnmatch(rel, p) for p in ALLOW):
    return False
```

它从不读取 `mandate["allowlist"]`。在 agent-pap 旧版本副本上跑 R2 时，
任务要改 `experiments/tool_prune.py`，T15 已显式传 `--allow-path`，仍得到：

```
step T1: failed ... denied
FAIL(E_NOT_ALLOWED)
```

## 根因

1. `resolve_paths` 产出的任务级 allowlist 只在返回值和日志里，没有写入
   `mandate["allowlist"]`；
2. `Worker` 只认模块级协议 `ALLOW`，所以 `src/` 之外的真实项目路径即使
   被任务显式指定也会拒绝；
3. 现有 `test_run_task.py` 只直测纯函数 `resolve_paths`，没有测“paths 真的
   传到 Worker 的写操作”；测试给了假安全感。

## 解决

- `pap/executor.Worker._allowed` 优先读取 `mandate.get("allowlist")`；没有
  该字段才回退协议 `ALLOW`；
- denylist 仍永远优先；
- `pap/run_task.main` 把解析后的 `paths` 写入 `mandate["allowlist"]`；
- T15 通过显式 `--allow-path` 把父仓协议 allowlist 与额外路径合并后传入；
- 新增 `tests/test_allowlist_scope.py`（mandate allowlist 生效、denylist 优先）
  和 T15 侧透传测试。agent-pap commit `67d8e82`，pap-longrun commit `164e876`。

## 预防

- [ ] 参数/配置“写进说明和纯函数测试”不等于接到真实执行路径；必须测从
      输入到 Worker 写/拒绝的端到端行为。
- [ ] 对 allowlist/权限类改动，至少测“允许路径成功”和“路径外/denylist 拒绝”。
- [x] 自动化：`tests/test_allowlist_scope.py`、
      `tests/test_run_task.py`、T15 的 executor/runtime/CLI 测试。
- [ ] 门禁候选：真实项目任务必须使用任务级 allowlist 跑一次小任务，确认
      不再依赖全局协议路径。

## 现场

`pap/executor.py:92`（`_allowed`）/ `pap/run_task.py:122`（mandate 写入）·
修复 commit `67d8e82`（agent-pap）/ `164e876`（pap-longrun）
相关：ERR-038、ERR-036
