# ERR-076：规划上下文参数被本地源码变量 context 遮蔽

- **日期**：2027-01-02 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：workflow questioner / planner prompt（`workflow/questioner.py`、`planner_adapter.py`）
- **分类**：pap-longrun / 规划与任务契约

## 现象

`build_questioner_prompt` / `build_initial_prompt` 新增 `context` 参数后，
与函数内既有的源码节选局部变量 `context` 重名；运行时 `dict(context)` 收到
字符串，抛 `ValueError: dictionary update sequence element #0 has length ...`，
prepare 失败。

## 根因

1. 新参数名 `context` 与本地源码上下文变量遮蔽；
2. 调用处把源码节选字符串当作规划 context 传入 `dict()`；
3. 新增结构化 context 的测试未覆盖 prompt builder 真实路径。

## 解决

局部变量改名为 `source_context` / `file_context`；保留旧回调签名兼容，补
结构化上下文测试；commit `7f87620`。回归：
`tests/test_planning_loop.py::test_structured_context_is_passed_to_questioner_and_planner`、
`tests/test_planner_adapter.py::test_initial_prompt_includes_structured_context`。

## 预防

- [x] prompt builder 区分“源码上下文”和“规划上下文”命名
- [x] questioner/planner 结构化 context 回归
- [x] 保留旧回调签名兼容

## 现场

`workflow/questioner.py:115-154`、`planner_adapter.py:266-283` ·
commit `7f87620` ·
`tests/test_planning_loop.py::test_structured_context_is_passed_to_questioner_and_planner`
