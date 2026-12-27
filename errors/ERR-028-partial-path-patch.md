# ERR-028：改动只覆盖了一部分路径，测试全绿但生产路径一次没生效

- **日期**：2026-12-09 ｜ **级别**：S1 ｜ **状态**：Fixed（发现即修，但没防住的是「怎么发现」）
- **模块**：L2 runner `drive()` / 调用方
- **分类**：通用 / 测试与门禁

## 现象（贴原文，别总结）

做 T18（ROI 判据加「代码是否在变」）时，给 `Result` 加了 `code_hash`，
在 `runner.drive()` **函数末尾**算好再返回。

单元测试全绿。`pipeline --demo` 也绿（走 else 分支，用的是别处算的 hash）。

然后真跑一次 `run_task`：

```
[3] turns=2/8 [observe,mutate] fmt_err=0 abort=-
[4] verify PASS(1.000)
PASS  PASS(1.000)  2 轮 / 9.9s / 1173 token 出
```

**成功了。** 查库：

```
tests 行: 1
  PASS(1.000)    inf=1 hash=NULL
```

`code_hash` 是 **NULL** —— T18 在真实路径上一次都没生效。

## 根因

`drive()` 有 **12 处 `return res`**，不是一处：

| 位置 | 何时走 |
|---|---|
| PASS 分支 | **成功时** —— 最常见的情况 |
| 各种 abort | E_MAX_TURNS / E_BAD_SOURCE / E_PASSE / E_BIG_REWRITE … |
| 函数末尾 | 只有「跑完全部轮次还没结论」才走 |

我把「算 code_hash」加在了**函数末尾**那处。而正常成功路径走的是 PASS 分支的提前 return。

**所以：所有成功的运行都没有 code_hash。**

## 为什么测试没抓到

1. **单元测试**测的是 `_code_hash()` 函数本身，不测它有没有被调用
2. **`pipeline --demo`** 走 else 分支（确定性路径），那里 `record_test` 用的是 `act.get("hash")`，
   根本没走 `res.code_hash` —— 刚好绕开了 bug
3. **只有真跑 `run_task`（走 `--model` 的 runner 路径）才会暴露**

也就是说：**两条路径只有一条被测试覆盖，而坏的那条是主路径。**

## 修法

```python
def _finish(root: Path, res: "Result") -> "Result":
    res.code_hash = _code_hash(root, res.mutations)
    return res
```

把 12 处 `return res` **全部**换成 `return _finish(root, res)`。

不是「在末尾加一行」，是「让每条出口都经过同一个收尾」。

## 同一轮踩的另外两个（同族，一并记）

### 坑 A：批量替换没看上下文

`pipeline.py` 的 `if model:` 分支和 `else:` 分支都有 `record_test`。
我用字符串替换把两处都改成 `code_hash=res.code_hash` ——
但 **`else` 分支没有 `res` 变量**（那是 model 分支的），直接 `UnboundLocalError`。

**教训**：替换前要看这次替换会命中几处、每处的局部变量是否都存在。

### 坑 B：一行数据返回 False 是过度推断

`code_changing()` 在第一版里：只要最近窗口有非空 hash，就返回
`len(set(hashes)) >= 2`。结果**只有 1 行数据时返回 False** ——
那等于宣称「代码没变」，而我们只观察过一次。

改成 `len(rows) < 2 → None`（判不了），与「没变」区分开。

**这和 ERR-002（一次采样当通过率）是同一族：把「没观察到」说成「观察到的是否」。**

## 预防

- [x] 改 `drive()` 这类多出口函数时，先 `grep -c "return res"` 看有几处
- [x] 收尾逻辑用 `_finish()` 包装，而不是在每个出口手动加
- [x] 新增字段必须有**真跑一次**的验证，不能只有单元测试和 demo
- [x] 出口回归：`tests/test_runner_py_mut.py::test_success_path_returns_code_hash`
      —— 用注入的 call 跑一次最小任务（不调真模型），PASS 后断言 code_hash 非空

## 与既有错误的关系

- **ERR-023**（账本字段恒为 0）：同为「字段存在但值是空/假」，只是那次的漏洞在**调用方没记账**，
  这次在**运行器只在一个出口记**
- **ERR-019**（门禁写了但从未生效）：同为「代码看起来做了，实际没跑」
- **ERR-002**（一次采样当通过率）：坑 B 同族

**这四条的共同形状：代码的存在 ≠ 代码的执行。**

## 现场

`pap/runner.py`（`drive()`）、`pap/pipeline.py`、
`tests/test_runner_py_mut.py::test_success_path_returns_code_hash`
