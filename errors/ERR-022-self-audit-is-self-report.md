# ERR-022：把「结构化自陈」当成「自审查」，还配了一条假检查

- **日期**：2026-12-06 ｜ **级别**：S1 ｜ **状态**：Mitigated（漏洞已补，独立审查待做）
- **模块**：L3 audit / L4 门禁
- **分类**：通用 / 证据与测量

## 现象（贴原文，别总结）

用户指出：自审查应该是**每个任务动态返回可信度 → 开子 agent 审查 → 关键决策前抽检**。

而 README 写的是：

```
| 自审查 | ✅ 已实现 | audit 七问 + verify + reviews 归档 |
```

核查时又发现 `tools/profile_check.py` 里这条：

```python
("生成/审核隔离", (ROOT / "pap/runner.py").exists()),
```

**文件存在和「隔离」没有任何关系**，但它一直显示 `✓ 生成/审核隔离`。

再往下查，`audit.self_audit()` 做的是：

- 模型自己写 `G` / `DONE` / `CLAIMS` 到 `PROGRESS.md`
- 脚本按七条断言核对**这份自陈的内部一致性**

**生成和审核在同一个 agent 里，零隔离。**

复现：`python3 tools/profile_check.py` 看「红线自查」那几行。

## 根因

1. **概念混淆：自陈 ≠ 自审查。**
   七问检查的是「你写的这份报告自洽吗」，不是「你干的活对吗」。
   模型完全可以通过**少写**来缩小被查面积。

2. **少写确实能绕过**（实测）：
   ```python
   fake = "G: 把税基改成商品实付+运费\nNOW: 完成\n"
   # 不写任何 DONE、不写任何 CLAIMS
   ```
   输出：`audit PROCEED score=0.86 | C2_evidence=EMPTY ...`
   **判 PROCEED。** 因为动作判定写的是 `checks["C2_evidence"] == "FAIL"`，
   而空集得到的是 `"EMPTY"` —— 两个字符串不相等，于是落到 `else: PROCEED`。

   **空集永远 PASS**，这是审查机制的结构性漏洞。

3. **机制缺口：能力状态伪装成红线检查。**
   「生成/审核隔离」本该是 `False`（没做），但写成了「文件存在吗」，
   于是永远是 `True`。**这类假检查比没有检查更坏**——它占着一个 ✓ 的位置。

## 解决

- `audit`：`C2_evidence == "EMPTY"` 且 `NOW` 声称完成 → `ASK_ME`（不再 `PROCEED`）。
  区分「还在做」（DONE 空是正常）和「说做完了」（没证据）。
- `profile_check`：「生成/审核隔离」如实标 `False`；并把输出拆成两节：
  **红线自查（缺一即红）** 与 **能力状态（仅供参考，不影响退出码）**。
  门禁管的是「有没有越档 / 破红线」，不是「某个能力做完了没有」。
- README 第十节重写：自审查标 ❌，并说明现在只有「结构化自陈」。
- `T14` 补全定义：审查子 agent 是**串行审核者**，不是并行子任务；
  验收要求它读原始证据（diff / 测试结果 / hash），**不读被审者的 `PROGRESS.md`**。

commit 见 `docs/TODO.md` 分叉 F。

## 预防

- [ ] **凡「X 已实现」的结论，先问：用什么证明？** 「文件存在」不是证明，
      「跑通一次并看到产物」才是（同 ERR-017 的装置自检）
- [ ] **空集要当异常处理**：`assert not bad` 在 `bad` 为空时永远成立。
      任何「检查 + 空集」的组合，都要单独定义 `EMPTY` 并决定它的动作
- [ ] **能力清单与红线检查分开**：红线缺一即红；能力没做完只显示，不阻断门禁
- [x] 自动化：`tests/test_audit.py::test_reporting_done_without_evidence_cannot_proceed`
      （只写 G 和完成、不写 DONE → 不得 PROCEED；反向用例 `test_still_working_with_empty_done_is_fine`）
- [ ] **评审他人（或自己）对某能力的描述时，先要证据再认结论**

## 现场

`pap/audit.py:129` · `tools/profile_check.py:102` · `README.md` 第十节
相关：ERR-015（恒真断言，同属「空集/恒真」家族）、ERR-017（装置报成功≠做了事）、AI-PAT-007

## 影响面

这不是一个数字错了，是**审查机制本身可以被告被审者绕过**。
`audit` 判 `PROCEED` 之后 `runner` 会继续往下走，也就是说：
一个只写了 20 个字的 PROGRESS 文件，可以让整轮七问形同虚设。
