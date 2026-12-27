# ERR-019：「十一项门禁」实际只有十道，README 和脚本注释都这么写

- **日期**：2026-12-06 ｜ **级别**：S3 ｜ **状态**：Fixed
- **模块**：L5 门禁 / 文档
- **分类**：通用 / 实验与文档

## 现象（贴原文，别总结）

`run.sh` 第一行注释：

```
# 十一项：自检 → 全链路 → 裁判体检 → 金标体检 → 数字口径 → 档位自检 → 链路审计 → 变异测试 → 全量测试
```

README：

```
## 十一项门禁

| 道 | 检查 | 防什么 |
...
| 10 | `pytest tests -q` | 一切回归 |
```

**表格只有 10 行。**

实际数 `run.sh` 里的命令：

```
1 snapshot_tool --check   2 pipeline --demo   3 gate_selfcheck
4 audit_fp.py             5 check_base_state  6 lint_numbers
7 profile_check.py        8 chain_audit       9 mutation_check
10 pytest
```

10 道。

## 根因

1. 门禁是一道道加的，**数字是加第一道时写下的，之后没人回头数**
2. `tools/lint_numbers.py` 只查「结论数字带不带采样口径」，
   **不查「计数类数字与实际是否一致」**
3. 机制缺口：文档里的结构性断言（几道门禁、几条测试、几个槽）没有任何装置校验

## 解决

- README 标题改为「十道」（run.sh 注释当时未同步，后续才随门禁数更新）
- README 测试数 191 → 218（同一个问题的另一处）
- commit `bf41ed9`

**2026-12-26 复核补充**：`bf41ed9` 的 README 中文标题确实改为“十道”，但当时
`run.sh` 注释仍是“十一项”，`README.en.md` 至今仍是 Nine gates/191 tests；
`check_gate_count` 只检查中文 README 且无单测。当前 `run.sh`/中文 README
已随门禁数变为 19，英文 README 仍过期，需要另修。

**2026-12-27 复核修正**：`README.en.md` 已同步为 19 gates / 496 tests
（agent-pap commit `2f6f4b1`）；`check_gate_count` 仍只检查中文 README 且无单测。

## 预防

- [ ] **凡是「N 项 / N 道 / N 条」这类计数，写的时候顺手 `grep -c` 数一遍**，
      并把这个数写进同一行旁边（`# 数：grep -c '^python3' run.sh`）
- [x] 能自动化吗：`lint_numbers.py` 加一条——从 `run.sh` 数出命令条数，
      与 README「N 项门禁」标题比对，不等就红

## 现场

`run.sh:2` · `README.md:415` · commit `bf41ed9`
相关：ERR-014（100% 当稳定）、AI-PAT-002（一次观察当结论）

## 影响面

不影响任何执行结果，但**它让人对文档的准确性失去校准**。
这类错误攒多了，读者会开始怀疑所有数字——包括那些真的量过的。
