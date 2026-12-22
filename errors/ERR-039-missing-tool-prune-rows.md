# ERR-039：README 的四档工具剪枝表有两行找不到原始数据，却被当成单调证据

- **日期**：2026-12-21 ｜ **级别**：S2 ｜ **状态**：Mitigated
- **模块**：agent-pap 工具剪枝实验 / `README.md`、`experiments/results/tool_prune.json`
- **分类**：通用 / 证据与测量

## 现象（贴原文，别总结）

README 的工具剪枝表列出四个条件：

```
12 个         30/30
act + verify  29/30
act + observe 27/30
只有 act      26/30
```

并写“工具越少，结果越差，而且是单调变差”。但仓库里唯一的原始结果
`experiments/results/tool_prune.json` 只包含两组：

```text
全量12: 30/30
选中的（picked == ["act"]）: 26/30
```

没有 `act + verify` / `act + observe` 两行的原始 JSON 或生成脚本；Grep 只
能在 README 和早期文档找到这些数字。

## 根因

1. 早期实验/文档把中间条件写进了 README，但结果文件只保留了最终两组；
2. `tool_prune.py` 当时只有 full/selected 两条件，没有生成中间两行；
3. 文档没有要求“每个数字必须能指向原始文件/脚本”，旧结论在错误集体系
   建立前被当成事实传播。

## 解决

- 在 `README.md` 和 `docs/TOOL_PRUNING_RECHECK.md` 明确标注：中间两行缺
  原始数据/生成脚本，只能算早期记录；
- R2 按当前三条件重新预注册并运行，结果单独写
  `experiments/results/tool_prune_recheck.json`，不覆盖旧文件；
- 新跑 90 calls：full/core/selected 均 30/30（详见 ERR-040 的覆盖边界）；
- 缺原始两行本身无法恢复，因此状态是 Mitigated 而非 Fixed。
- agent-pap commits `2694f2c`/`c3a0a6c`。

## 预防

- [ ] 报告里的每个数字都必须带原始文件/脚本路径；没有原始数据的中间行
      不能进入结论表。
- [ ] 重跑前先预注册条件与输出文件，旧结果不覆盖。
- [ ] 发现旧结果缺证据时，只写“待复核/缺原始数据”，不写“已证伪/单调”。
- [x] 自动化/流程：R2 预注册、独立结果文件和文档补记。
- [ ] 门禁候选：检查 README 中工具剪枝表的每一行都能映射到结果文件。

## 现场

`README.md:162-175`、`docs/TOOL_PRUNING_RECHECK.md`、
`experiments/results/tool_prune.json`（2 条件 60 rows）、
`experiments/results/tool_prune_recheck.json`（3 条件 90 rows）
相关：ERR-040、ERR-041、ERR-026
