# ERR-025：`pap/step_run.py` 从第一天就 import 不了

- **日期**：2026-12-06 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：L5 step_run / 分层
- **分类**：agent-pap / 模块与依赖

## 现象（贴原文，别总结）

做 T11 调参页面时，需要读 `step_run.BUDGET` 的默认值：

```python
from pap import step_run
```

```
ModuleNotFoundError: No module named 'ab'
```

`pap/step_run.py` 第 18 行：

```python
import ab
```

而 `ab.py` 在 **`experiments/`** 下。

**这个模块从第一天就跑不起来。**

## 根因

依赖方向错了一层：`pap/`（核心包）依赖 `experiments/`（实验目录）。

**为什么一年没被发现**：

只有 `experiments/*.py` import 它：

```
experiments/ablation.py:31:      from pap import step_run as S
experiments/accept_probe.py:25:  from pap import step_run as S
experiments/attribution.py:30:   from pap import step_run as S
```

而那些脚本自己会 `sys.path.insert(0, 'experiments')` —— **于是 `import ab` 恰好成功**。

从 experiment 里跑一切正常，从 `pap` 里跑立刻炸。**「在某个上下文里能跑」掩盖了「作为包模块不可用」。**

顺带发现 `ab._call` 是**自己重写的一份 API 调用**（urllib 直连），
和 `pap/llm.py` 的 `call` 重复 —— 后者还有重试 3 次和密钥自检（`startup_self_check`）。

## 解决

- `step_run` 改用 `llm.call`，删掉 `import ab`
- 新增两条测试：
  - `test_pap_never_imports_experiments` —— pap 不许依赖 experiments/ 下的模块
  - `test_all_pap_modules_importable` —— **每个 pap 模块都要能 import**

第二条是关键：`import ab` 这种错误**静态检查抓不到**（`ab` 确实是个合法名字），
只有真 import 才会炸。这条测试就是那个「真 import」。

## 预防

- [x] `test_all_pap_modules_importable`（遍历 `pap/*.py` 逐个 import）
- [x] `test_pap_never_imports_experiments`
- [ ] **凡「模块 X 可用」的结论，先问：从包的入口 import 它，能成功吗？**
      「实验脚本里能跑」不等于「模块本身可用」。

## 现场

`pap/step_run.py`（原 `import ab`）、`experiments/ab.py`、`tests/test_line_boundary.py`
