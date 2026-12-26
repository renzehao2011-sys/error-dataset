# ERR-015：测试里的断言是 `if False else True`，永远通过

- **日期**：2026-12-04 ｜ **级别**：**S0** ｜ **状态**：Fixed
- **模块**：tests/
- **分类**：通用 / 测试与门禁

## 现象
GitHub 上的 `pap/tests/test_runner.py:174`：

```python
assert "observe_loop" in kinds
assert obs.obs_rounds if False else True     # ← 恒真
```

第二行等价于 `assert True`。**它不检验任何东西。**

而这个文件的用途，恰恰是验证「同一目标最多观察 2 次」这条硬上限。

## 根因
1. 断言写成了「条件表达式」而非「比较」，`if False` 分支被永久短路
2. 写的时候可能是想先占位，之后忘了回来
3. **没有任何机制检查「断言能不能红」**
4. CI 全绿——因为恒真断言永远绿，绿本身就是最好的掩护

## 危害
这是本项目唯一一条**发生在测试层**的静默降级（AI-PAT-003 第五例）：

- 前四例还能靠「结果不符合预期」反推
- 这一例**连反推的仪器都是假的**
- 绿色的测试是最后一道防线，它自己在说谎
- 覆盖率、CI 状态、测试数量**全都在为它背书**

## 解决
改成真断言：

```python
# 第 3 次请求同一文件起改为 observe_refused（不再执行 observe）
assert "observe_refused" in kinds, kinds
# 关键判据：同一目标最多只观察 2 次
assert sum(1 for t in res.turns if t.kind == "observe") <= 2, kinds
```

commit `c9698c8`（pap）· 同步到 AgentCacheBoost `pap/tests/test_runner.py`
（2026-12-26 复核更正：原引 `9deae00` 只是 docs 提交）

## 预防
- [ ] **新增/修改任何断言，故意破坏被测代码一次，确认它变红**
- [ ] 禁止 `if False` / `or True` / `assert True` / `except: pass` 出现在 tests/
- [ ] 扫描：`grep -rnE 'if False|or True|assert True|except: *pass' tests/`
      —— **注意区分**：造测试样本的 `write_text("assert True")` 是合法的，
      要查的是**自己的断言语句**
- [ ] 自动化：可加进 run.sh 作为 lint 步骤

## 现场
`pap/tests/test_runner.py:173-177` · 相关：AI-PAT-003（第 5 例）
