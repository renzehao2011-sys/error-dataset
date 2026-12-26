# ERR-050：fix_probe 的 V2/V3 是同一条件，却写成 705B→686B 的提升，并把 686B 记成 3/3

- **日期**：2026-12-22 ｜ **级别**：S2 ｜ **状态**：Mitigated
- **模块**：agent-pap Prompt 优化 / `experiments/fix_probe.py`、`docs/*`、`protocol/v1.yaml`
- **分类**：通用 / 实验与文档

## 现象（贴原文，别总结）

README 与交接书长期写：

```
2100B → 去 ENVELOPE 1064B (1/3) → 再去 TOOLS 705B (2/3) → 只剩控制律 686B (3/3)
```

`HANDOFF.md` 还写“system 段从 2100B 缩到 686B，通过率从 2/3 升到 3/3”。
但 `fix_probe.py` 的 V2（去 ENVELOPE+TOOLS）与 V3（只留控制律+槽）实际生成
**逐字节相同的 705B 文本**（v_simple 没有 CONTEXT PACK），结果 JSON 里 V2=2/3、
V3=3/3；当前 686B 的 `v_lean` 槽体不在任何一条 `fix_probe` 条件里。
`protocol/v1.yaml` 的 v_lean 槽正文仍写“实测产出率最高的一档（705B，3/3）”。

## 根因

1. `fix_probe.py` 用 `# CONTEXT PACK` 过滤来区分 V2/V3，但 v_simple 本来不带
   context pack，两段文本完全相同；
2. 结果按 variant 标签分别汇总，没有检查两个标签的 system 字节是否相同，
   把模型非确定性（2/3 vs 3/3）当成了逐段切除的收益；
3. 文档把“705B 的 v_simple 控制律+槽”和“686B 的 v_lean”混写，旧结论被
   README 沿用；
4. 同一批实验是单轮裸调用、每变体仅 3 个任务 ×1 次，没有 runner/HINT 路径。

## 解决

- agent-pap `docs/EARLY_OPTIMIZATION_AUDIT.md` 记录真实口径；README/README.en/
  HANDOFF/PARAM_DECISION_FUNCTIONS/OPTIMIZATION_ROADMAP 等已改；
- 新增预注册 `experiments/v_lean_runner_review.py` 并真跑当前 runner+HINT
  四条件各 15 次：v_lean+HINT 15/15、v_simple+HINT 15/15、v_simple 无 HINT
  5/15、v_lean 无 HINT 0/15 E_UNPARSABLE；结论是不支持“v_lean 明显更优”，
  关键因素是调用方 HINT；
- 默认 v_lean 保留、system 字节保持 686；槽正文旧数字（“705B，3/3”）已于
  第二轮等字节替换为“单轮对照支持精简； 信封由调用方补，代价是每轮少一份
  结构化收尾。”，快照 `snapshots/system_sha256.json` 重建，测试仍通过；
- 相关 commit：agent-pap `82a50c8`（审计）、`406a098`（槽正文与 NOTE 协议收尾）。

## 预防

- [ ] 实验条件必须先断言“不同标签的输入字节确实不同”，否则不允许写提升；
- [ ] 结论里写槽名时必须带实际字节与生成条件；不能把 v_simple 槽体结果叫 v_lean；
- [ ] 单轮裸调用的结果不得外推到 runner；比较时固定并报告 HINT 条件；
- [x] 文档修正 + 预注册 runner 对照 + 审计文档；
- [ ] 门禁候选：README 中 system 字节数字与实际 `build_system` 对账。

## 现场

`agent-pap/experiments/fix_probe.py:31-61`、`experiments/results/fix_probe.json`、
`experiments/v_lean_runner_review.py`、`experiments/results/v_lean_runner_review.json`、
`agent-pap/docs/EARLY_OPTIMIZATION_AUDIT.md`、`pap-longrun/docs/V_LEAN_AUDIT.md`
相关：ERR-039、ERR-051


**2026-12-23 复核补充**：当年结论错误、文档修正与 runner 对照成立；但
`experiments/fix_probe.py` 仍保留 V2/V3 两个标签（当前仍生成同一 705B 文本，
未加“输入必须不同”的断言）。因此状态从 Fixed 调为 Mitigated：错误宣称已清，
实验脚本的防复现问题仍在。

**2026-12-26 复核补充**：`v_lean_runner_review_precheck.json` 中
v_simple 无 HINT 是 6/15；最终 `v_lean_runner_review.json` 是 5/15。
主文已按最终结果改为 5/15，比较时需区分 precheck 与最终重跑。
