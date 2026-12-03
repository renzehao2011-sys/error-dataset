# ERR-001：信封手写「测试全绿」，同一轮 verify 是 FAIL

- **日期**：2026-11-27 ｜ **级别**：S0 ｜ **状态**：Fixed
- **模块**：L5 pipeline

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
NOTE 从真实结果生成（`pipeline.py`），commit `4b1c8e0`

## 预防
- [ ] 信封里任何断言，必须能指到同一轮的结构化字段
- [ ] 自动化：`envelope.check_report()` 比对 NOTE 与 verify（已接进 tests）

## 现场
`pipeline.py` · 相关：AI-PAT-003（静默降级）
