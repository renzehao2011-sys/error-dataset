# ERR-053：T30 把 README 测试数改成 492，实际是 490，门禁立刻变红

- **日期**：2026-12-22 ｜ **级别**：S3 ｜ **状态**：Fixed
- **模块**：agent-pap 文档门禁 / `README.md`、`tools/lint_counts.py`
- **分类**：通用 / 实验与文档

## 现象（贴原文，别总结）

T30 提交 `fddf9d2` 把 README 三处测试数改为 492，声称“对齐当前 492”。
实际 `python3 -m pytest tests --collect-only -q` 为 `490 tests collected`；
`test_lint_counts.py::test_current_docs_consistent` 报：

```
README.md:45 说 492 测试数，实际 490
```

## 根因

1. 改数字前没有跑 `tools/lint_counts.py`，把手工估计/另一口径当成实际收集数；
2. 新加的 envelope 回归测试使总数在后续变更后变为 493，旧数字再次过期；
3. 文档数字的真相源是 `pytest --collect-only`，不是会话记忆。

## 解决

- 本轮先确认当时实际 490，再补 3 条 envelope 测试后实际 493；
- README 三处、TWO_LINES 三处、TODO 当前状态统一为 493；
- `tools/lint_counts.py` 通过，完整 `run.sh` 全绿。

## 预防

- [ ] 改文档测试数/金标数/门禁数前先跑 `tools/lint_counts.py`；
- [ ] 每次加删测试后同步当前状态章节，历史版本段落不改；
- [x] 本轮修到 493 并通过 lint_counts；
- [ ] 门禁候选：把 `lint_counts` 放回默认 `run.sh`（当前已注释，2026-12-18 按用户要求删掉）。

## 现场

`agent-pap/README.md`、`docs/TWO_LINES.md`、`docs/TODO.md`、`tools/lint_counts.py` · commit `82a50c8`
相关：ERR-019
