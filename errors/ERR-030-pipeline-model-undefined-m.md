# ERR-030：`pipeline --model` 的 lambda 用了未定义变量 `m`，模型路径一跑就 NameError

- **日期**：2026-12-18 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：L5 pipeline / 真模型入口
- **分类**：通用 / 静默失败与并发

## 现象（贴原文，别总结）

为 ERR-001 补回归测试，用假模型调用 `pipeline.run_once(model="deepseek-flash")`：

```
NameError: name 'm' is not defined. Did you mean: 'm_'?
  File "pap/pipeline.py", line 162, in <lambda>
    ..., u_ + fmt_hint, m)["text"]},
  File "pap/pipeline.py", line 160, in run_once
    res = runner.drive(...)
```

`bash run.sh` 一直是绿的——它只跑 `pipeline --demo`，不经过 `model` 分支。

## 根因

```python
call=lambda s_, u_, m_: {"text": llm.call(model, s_.encode(),
                                          u_ + fmt_hint, m)["text"]},
```

lambda 的参数叫 `m_`，函数体里写的是 `m`。
真模型分支（`if model:`）从未被任何测试执行过；`pipeline --demo` 走 `else` 分支，
所以门禁连绿 14 天（2026-12-04 引入）。

机制缺口：**只有一条分支被门禁覆盖，坏的那条恰恰是主路径。**

## 解决

`m` → `m_`。新增
`tests/test_pipeline_note_truth.py::test_pipeline_note_carries_verdict_not_wishful_success`，
用假模型跑一次 `run_once(model=...)`；该测试同时守住 ERR-001（NOTE 必须来自本轮 verify）。

## 预防

- [ ] 改了分支里的一条路径，确认门禁/测试真的走过它（demo 绿 ≠ model 绿）
- [x] 自动化：`tests/test_pipeline_note_truth.py::test_pipeline_note_carries_verdict_not_wishful_success`
      —— 走真实 `run_once(model=...)` 路径（注入假 call），不是只测 demo

## 现场

`pap/pipeline.py:161-162` · 相关：ERR-025（模块从第一天就 import 不了）、
ERR-028（部分出口未覆盖）、AI-PAT-007（装置报成功）
