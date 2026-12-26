# ERR-048：T15 executor 多测试 verify 只取第一个匹配测试，T2 无改动却 executor ok，随后 review BLOCK

- **日期**：2026-12-21 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：T15 executor / `pap-longrun/agent_pap_executor.py`
- **分类**：pap-longrun / 执行与验收

## 现象（贴原文，别总结）

T2 的 verify 同时列了两份测试：

```text
python -m py_compile experiments/tool_prune.py && pytest -q tests/test_select_tools.py tests/test_tool_prune_recheck.py
```

executor 推断测试时按出现顺序取第一个测试文件 `tests/test_select_tools.py`；
它已在 T1 后通过。T2 未修改 `experiments/tool_prune.py`，executor 仍返回 ok，
随后 O4 审查因 `tool-prune-pytest` gate fail 给出 BLOCK：

```text
gate.results[tool-prune-pytest]:exit_code=1,4 failed 10 passed
experiments/tool_prune.py: 未出现在节点产物清单中；证据内容仍是旧版
```

## 根因

1. `agent_pap_executor` 从 `verify/done_when/title` 用正则取所有 `.py`，
   只看 `"test" in name`，然后 `tests[0]`；没有区分多测试哪个对应本任务；
2. verify 中的回归测试（select_tools）先通过，掩盖了本任务目标测试失败；
3. 失败没有在 executor 内部暴露，直到 O4 review 才以 BLOCK 形式出现。

## 解决

**旧修复（2026-12-21；后续已改为全量运行，见文末）**：当多个测试文件候选时，按任务 title 中的路径/符号
token 给测试文件名打分，选与本任务更相关的文件；新增回归测试：

```text
test_executor_selects_matching_test_from_multiple_verify_paths
```

（若任务确实要求多个测试全跑，更好的后续方案是支持显式多测试集合；当前
修复先避免“对错误测试通过后误报 ok”。）

## 预防

- [ ] 从任务 verify 解析测试路径时不要默认取第一个；多候选要有明确选择规则
      或执行全部，并记录实际跑的是哪些。
- [ ] executor 成功后仍应让 gate 覆盖完整 verify；不要把 O4 review 当第一道
      发现“没改文件”的防线。
- [ ] 门禁候选：多 test 路径 + 任务标题指向另一个模块时，必须选对目标测试。
- [x] 自动化：旧多候选测试用例已随 T31-d 删除；当前由
      `tests/test_core_executor.py::test_executor_runs_all_task_tests_not_just_first`
      守护。

## 现场

`agent_pap_executor.py` test_path 推断（`tests[0]`）、
`tests/test_agent_pap_executor.py`；
T15 日志 `/tmp/agent-pap-r2-t15q.log`、review artifact
`reviews/R-T2-*` · 相关：ERR-042、ERR-047

**2026-12-26 复核补充**：T31-d 后 `agent_pap_executor.py` 已删除；当前
`core/executor.py` 会跑任务 verify 的全部测试，不再按 title 选第一个。
