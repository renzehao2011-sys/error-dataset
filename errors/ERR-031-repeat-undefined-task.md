# ERR-031：`golden/repeat.py` 的 `once()` 里 `task` 未定义，重复度量一跑就 NameError

- **日期**：2026-12-19 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：金标测量 / `golden/repeat.py`
- **分类**：通用 / 静默失败与并发

## 现象（贴原文，别总结）

写 T21 的运行期守卫测试，调用 `repeat.once(CASE)`（注入假 drive）：

```
NameError: name 'task' is not defined
  File "golden/repeat.py", line 64, in once
    test_path="tests/test_case.py", model=MODEL, max_turns=runner.guard_budget(task), dry_run=False)
```

`golden/run.py` 同名调用写的是 `case["task"]`，所以单条跑没事；
`repeat.py` 是独立的重复度量入口，没人跑过。

## 根因

`once(case)` 的参数只有 `case`，函数体里没有 `task` 变量。
两个金标运行入口（`run.py` / `repeat.py`）各自维护一份 drive 调用，复制后漂移。

机制缺口：**手工测量脚本没有 smoke test，也不在门禁里**；`run.sh` 全绿只证明
金标体检（`check_base_state`）没坏，不证明 `repeat.py` 的 420 次测量路径能跑。

## 解决

`runner.guard_budget(task)` → `runner.guard_budget(case["task"])`。
新增 `tests/test_golden_guard.py::test_golden_repeat_rejects_modified_test`：
用假 drive 走一次 `once()`（同时守住 T21 的测试防篡改）；修复前这个测试会直接炸 NameError。

## 预防

- [ ] 手工测量脚本也要有一条「最小假调用 smoke test」——不用真模型，但必须走到入口
- [x] 自动化：`tests/test_golden_guard.py::test_golden_repeat_rejects_modified_test`
      （`once()` 走注入的 drive，不调真模型；修复前红）

## 现场

`golden/repeat.py:47`（`once`）/ `golden/repeat.py:64-65` · 引入 commit `05841c4`
相关：ERR-030（`pipeline --model` 的同类未执行路径）、ERR-025（模块从第一天就 import 不了）、
AI-PAT-007（装置报成功）
