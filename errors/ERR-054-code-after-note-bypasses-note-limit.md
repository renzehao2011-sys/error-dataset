# ERR-054：代码块放在 NOTE 之后被并进 NOTE，runner 又不走 check，NOTE 120 字上限形同虚设

- **日期**：2026-12-22 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：agent-pap 输出协议 / `pap/envelope.py`、`pap/runner.py`、`pap/run_task.py`
- **分类**：agent-pap / 协议与执行

## 现象（贴原文，别总结）

`run_task.HINT` 与 `pipeline.py` 的格式提示都要求：

```
按三区给：META / DELTA / NOTE；代码块放在 NOTE 之后。
```

但 `split_zones()` 会把 NOTE 后的所有行都归进 NOTE；同时 `runner.invalid_envelope()`
只用 `E.parse()` 判格式，不调用 `E.check()`；`run_task.HINT` 本身也没写 NOTE 120
字上限。于是模型把源码紧跟在 NOTE 后时，NOTE 文本被代码撑大，`NOTE ≤120`
在任何真实 runner 路径上都不会被检查。

## 根因

1. 输出协议把代码块设计成 NOTE 后的附录，但分区解析没有“信封外附录”概念；
2. 协议校验只做了 `parse`（读得出）没做 `check`（顺序、NOTE 上限、报告四段齐全）；
3. HINT 只说“代码块放 NOTE 后”，没说代码块不算 NOTE；两个模块对 NOTE 的定义不同。

## 解决

- `split_zones()` 遇到 NOTE 区内的 Markdown 代码围栏（`^```）就结束 NOTE，后续
  内容作为信封外代码附录；
- `run_task.HINT` / `pipeline.fmt_hint` 明确“代码块不算 NOTE 内容；NOTE 不超过 120 字”；
- `runner.invalid_envelope()` 在 parse 后调用 `E.check()`（保留 E_EMPTY_OK 优先）；
- 新增测试：代码块在 NOTE 后不污染 note 且 `invalid_envelope` 通过；超长 NOTE
  被 `E.check` 拒绝；
- 全量测试当时 495 passed（第三轮补 HINT 测试后 496）；v_lean 槽正文等字节改写仍 686B，快照重建；
- commit `406a098`。

## 预防

- [ ] 同一概念（NOTE）在 prompt、parser、校验器三处必须写同一套定义；
- [ ] “模型被要求输出 X”后必须验证 X 真的被检查，不能只 parse；
- [ ] 加输出格式要求时同时加一条模型输出端到端的回归；
- [x] 解析器/提示/校验器同步修复 + 2 条回归测试；
- [ ] 门禁候选：对每个格式要求断言有对应的 check 分支。

## 现场

`agent-pap/pap/envelope.py:242-263`、`pap/runner.py:159-183`、`pap/run_task.py:34-43`、
`pap/pipeline.py:157-162`、`tests/test_envelope.py:118-137`
相关：ERR-052、ERR-015
