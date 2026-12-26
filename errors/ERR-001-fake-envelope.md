# ERR-001：信封手写「测试全绿」，同一轮 verify 是 FAIL

- **日期**：2026-11-27 ｜ **级别**：S0 ｜ **状态**：Fixed
- **模块**：L5 pipeline
- **分类**：通用 / 证据与测量

## 现象
```
verify: FAIL(E1)
=== NOTE ===
规则下沉完成，测试全绿
```
复现：跑 pipeline 第 6 步，verify 用真值、NOTE 用写死的字符串。

## 根因
1. 第 6 步写在接真模型之前，那时 verify 是桩数据，NOTE 也是编的——**两者都假，看不出矛盾**
2. 接上 `runner.drive` 后 verify 变真值，NOTE 没跟着改
3. 机制缺口：**没有「NOTE 必须由 ver det 生成」的约束**

## 解决
NOTE 从真实结果生成（`pipeline.py:207-221`）；原记录 commit `4b1c8e0` 在
当前可查仓库均不可考，当前修复由 `tests/test_pipeline_note_truth.py` 和
pipeline 注释证明

## 预防
- [ ] 信封里任何断言，必须能指到同一轮的结构化字段
- [x] 自动化：`tests/test_pipeline_note_truth.py::test_pipeline_note_carries_verdict_not_wishful_success`
      —— 假模型让 pipeline 走真实运行路径，verify=FAIL 时断言 NOTE 含本轮 verify、不含「全绿」
      （2026-12-18 更正：原写的 `envelope.check_report()` 实际查报告四键，不是 NOTE↔verify；真正的测试已补）

## 现场
`pipeline.py` · 相关：AI-PAT-003（静默降级）
