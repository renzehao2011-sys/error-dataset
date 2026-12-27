# ERR-023：账本字段恒为 0，三层各自静默丢失

- **日期**：2026-12-06 ｜ **级别**：S0 ｜ **状态**：Fixed（门禁已加）
- **模块**：L2 runner / L3 ledger
- **分类**：通用 / 静默失败与并发

## 现象（贴原文，别总结）

为了让 D15（`step_run.BUDGET` 撞限率）有数据可标定，去跑金标攒 `runs.tokens_out`。
跑完 9 条，查表：

```
$ python3 -c "SELECT note,tokens_out FROM runs WHERE kind='golden' LIMIT 3"
g21_bigfile_tax    0
g21_bigfile_tax    0
g22_access_log     0
```

**全是 0。** 而运行日志显示每条都动了模型、跑了测试、输出了代码。

## 根因

三层**各自独立**的丢失，每层单独看都「没错」：

| 层 | 问题 | 后果 |
|---|---|---|
| 1. 谁来记 | `runner.drive` 是纯执行，账本归调用方；而 `golden/run.py` 和实验脚本**都没记账** | `runs`/`tests` 压根没有新行 |
| 2. 记什么 | `Result` 数据类里**没有** `tokens_in/out` 字段 | 调用方想记也无从取 |
| 3. 传什么 | `call=lambda s,u,m: {"text": llm.call(...)["text"]}` | 只取了 text，token 在中间层被丢掉 |

**为什么没被发现**：

- `runs` 表**有行**（老数据 3 行），看起来「账本在工作」
- 记账代码加上后，行数从 3 涨到 21，更像「好了」
- 唯一破绽是**某一列**全是 0 —— 而没人会去查单列分布

修完第一层之后还有第二层假数（不是 0，是**编的**）：

| 位置 | 值 | 性质 |
|---|---|---|
| `pipeline.py` compile 记录 | `tokens_out=90` | 字面量 |
| `pipeline.py` 全链路 | `tokens_in=900`, `tokens_out=env.tokens[0]` | 前者字面量，后者是**模型自述** |
| `step_run.py` | `600 * units` | 按单位猜的 |

**信封里的 `tokens_used` 是模型自己写的，不是 API 的 `usage`。** 看着像真值，其实不可信。

## 解决

- `Result` 加 `tokens_in/out/turn_tokens`，每次 `llm.call` 后累加
- 两处 `call=` 返回 `llm.call` 的**完整 dict**（不再只取 `["text"]`）
- 金标与实验脚本补记账，标 `kind="golden"` 不与生产 `exec` 混
- 三处假数改成 `res.tokens_in/out`；demo 模式无 `res` 时记 **0**（0 是诚实的「没调模型」）
- 新增门禁 `tools/check_ledger_honesty.py`：AST 扫 `record_run`，
  调模型的记录 `tokens_out` 只能来自 `Result.tokens_out`

## 预防

- [x] **凡「账本有数据」的说法，必须带「且某列非零」**。行数增长不等于数据有效。
- [x] 门禁 `check_ledger_honesty.py`（反向验证过：把真值改回 `600` → 报错）
- [ ] 每次新增记账字段，先查一遍该列的分布（`SELECT COUNT(*) WHERE col>0`）

相关：ERR-019（`verify(threshold=0.97)` 从未生效）同一族 —— **不是没实现，是实现了但值是空的**。

## 现场

`pap/runner.py`（`Result`/`drive`）、`golden/run.py`、`pap/pipeline.py`、
`pap/step_run.py`、`tools/check_ledger_honesty.py`

**2026-12-26 复核补充**：`Result` 真值记账与门禁真实；但“三处假数全部改成
`res.tokens_*`”不严谨：`pipeline.py` 的 compile 估算仍硬编码，只是被
`NO_MODEL_KINDS` 按“不调模型”豁免。
