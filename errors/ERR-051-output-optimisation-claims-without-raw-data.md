# ERR-051：输出优化的“结构合规 3/3 / 多轮 drift 0”没有脚本和原始数据

- **日期**：2026-12-22 ｜ **级别**：S2 ｜ **状态**：Mitigated
- **模块**：agent-pap 输出优化 / `README.md`、`experiments/output_ab.py`
- **分类**：通用 / 证据与测量

## 现象（贴原文，别总结）

README 第二节的“实测”表写：

```
输出长度    长了 33.5%
结构合规    3/3
多轮 drift  0
```

仓库里唯一的输出 A/B 证据 `experiments/results/output_ab.json` 只有 6 任务 ×5 次
的 tokens_out、chars、note_chars、code、pass；没有结构合规字段，没有多轮运行，
也没有任何生成 `drift` 的脚本。`output_ab.py` 的 B 条件只是把信封模板拼在单轮
user 末尾，未走 `envelope.parse/check`。

## 根因

1. 输出侧 A/B 只记录了 token 与 PASS，结构合规/多轮 drift 是早期自述，没有
   落盘脚本或 JSON；
2. README 把机制单元测试（三区/封顶）和真实测量的收益混在同一张表；
3. 实验产出与文档没有强制“每个数字指向原始文件”的检查（同 ERR-039 形状）。

## 解决

- README/README.en 的输出表改为只列可追溯的 tokens 中位与 PASS，并明确
  “结构合规 / 多轮 drift”无归档证据；
- `docs/EARLY_NEGATIVE_RECHECK.md` R1 标注复查范围和缺口；
- `experiments/cache_probe.py` 等输出路径统一到 `experiments/results/`（同批审计）；
- 2026-12-22 第二轮补 `experiments/r1_output_recheck.py`：60 calls，
  A/B tokens 中位 1544/1676（+8.6%）、PASS 13/30 vs 14/30；B 的 parse/check
  28/30、NOTE 最大 60；旧 +33.5% 与“结构合规 3/3”未复现；
- 状态 Mitigated：单轮结构合规已有 R1 新原始数据；2026-12-22 后续 R1b 多轮 drift 已跑 31 calls 并落盘（`r1b_multiturn_drift.json`）。旧 +33.5% 与“结构合规 3/3”未复现，README 仍保留旧口径行但已标注为旧结果。

## 预防

- [ ] 机制有单测 ≠ 真实收益有测量；收益数字必须单独有 runner 结果文件；
- [ ] 单轮输出 A/B 不得写成“多轮 drift”；
- [ ] 新增输出模块结论时同时提交脚本 + 原始 JSON（或明确写未测）；
- [x] 文档修正 + 审计文档；
- [ ] 门禁候选：检查 README 结论表每一行都能映射到 results JSON。

## 现场

`agent-pap/README.md:109-123`、`experiments/output_ab.py`、
`experiments/results/output_ab.json`、`docs/EARLY_OPTIMIZATION_AUDIT.md` · commits `82a50c8` / `912ac7a`
相关：ERR-039、ERR-050
