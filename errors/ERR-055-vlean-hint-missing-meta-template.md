# ERR-055：v_lean+HINT 不列 META 七行字段，旧 runner 只 parse 掩盖；接入 check 后 0/10

- **日期**：2026-12-22 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：agent-pap 输出协议 / `pap/run_task.py`、`pap/runner.py`
- **分类**：agent-pap / 协议与执行

## 现象（贴原文，别总结）

T15/`run_task` 的当前生产路径是 `slot=v_lean` + 调用方在 user 末尾追加
`run_task.HINT`。但 `HINT` 只写“逐字照抄 META 七行”，**没有列出七行是哪七行**；
`v_lean` system 也不带 ENVELOPE 模板。真实模型输出了：

```
=== META ===
slot: v_lean
mandate_id: mnt_dfb676d8
issuer: ME
intent: mutate
risk: L1
scope: readwrite src/coupon.py
accept: exit_code == 0
```

旧的 `runner.invalid_envelope` 只调用 `E.parse()`（任意 META 字段都能 parse 成默认
字段），因此这类输出被放行，之前的 `v_lean+HINT 15/15` 实际没有验证 META 字段
正确。第二轮给 runner 接入 `E.check()` 后，`r1b_multiturn_drift` 变成
10/10 `E_UNPARSABLE`，check 0/10，报
`ValueError("META 顺序错：期望 s，得到 'slot: v_lean'")`。
旧结果保留在 `experiments/results/r1b_multiturn_drift_precheck.json`。

## 根因

1. v_lean 不带 ENVELOPE/TOOLS 是设计，但调用方 HINT 只靠“照抄七行”的口头约定，
   没有把模板/字段清单放进 user；
2. runner 长期只 parse 不 check，错误字段被默认值吞掉，缺陷被掩盖；
3. 回归测试没有检查“生产 HINT 是否真的给出了七行字段名”。

## 解决

- 2026-12-22 第二轮已让 `runner.invalid_envelope()` 走 `E.check()`；本轮发现其暴露；
- `run_task.HINT` 改为直接嵌入 `E.ENV_SPEC["literal_template"]`（七行字段名、
  顺序、宽度），并明确 NOTE≤120、代码块不算 NOTE；
- 新增 `tests/test_run_task.py::test_hint_carries_literal_meta_fields`；
- 重新跑 `r1b_multiturn_drift`（结果见 `experiments/results/r1b_multiturn_drift.json`）；
- 相关 commit：`93fbf29`（预注册）、`231932a`（修复与重跑）。
- 状态 Fixed。

## 预防

- [ ] “逐字照抄”必须同时给出可照抄的模板；不能假设 system 会带；
- [ ] 校验器只放宽时，必须有一条“非法字段必须被拒”的测试，否则旧绿不是证据；
- [ ] 改动默认槽组合（v_lean 无 ENVELOPE）时，检查所有调用方 HINT 是否补齐；
- [x] HINT 模板 + 回归测试 + 重跑多轮 drift；
- [ ] 门禁候选：检查 run_task.HINT 的七行字段与实际 Envelope 字段一致。

## 现场

`agent-pap/pap/run_task.py:34-45`、`pap/runner.py:159-183`、
`experiments/r1b_multiturn_drift.py`、`experiments/results/r1b_multiturn_drift_precheck.json`
相关：ERR-052、ERR-054
