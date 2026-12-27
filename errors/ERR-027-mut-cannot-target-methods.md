# ERR-027：`mut` 只支持模块级函数，改类方法必然失败

- **日期**：2026-12-07 ｜ **级别**：S2 ｜ **状态**：Disclosed（工具限制，未修）
- **模块**：L2 executor `replace_function`
- **分类**：agent-pap / 协议与执行

## 现象（贴原文，别总结）

造 near-miss 金标 g25 时，把 bug 放在 `Circle.perimeter()`（类方法），
任务写「改 `src/shapes.py` 的 `Circle.perimeter`」。

跑 3 次，全部 `E_MAX_TURNS`，轨迹：

```
['observe','observe','no_code','mutate','no_code','mutate','no_code','mutate',
 'no_code','mutate','no_code','no_code','mutate','no_code','mutate']
['observe','observe','observe','no_code','mutate','wrong_func_name','mutate',
 'no_code','mutate','no_code','mutate','wrong_func_name','mutate']
```

13–14 轮全烧在 `no_code` / `wrong_func_name` 交替上。

## 根因

`executor._find_function` 实际用 `ast.walk`，能找到嵌套 `def`；问题不在
AST 查找，而在调用前的目标名/def 名校验：

`runner.py` 从 `- mut: 路径#/Circle.perimeter` 取目标名 `Circle.perimeter`，
再取代码块顶层 `def` 名（代码块里只能写 `def perimeter(self):`，顶层名
是 `perimeter`），二者不相等 → `wrong_func_name`；且目标解析没有把
`Class.method` 映射到类内方法的逻辑（裸方法名还会命中第一个同名方法）。

模型退而求其次写「整份重写」也不行 —— 175 行超过 `BIG_FILE_LINES` 的整份重写限制，
于是变成 `no_code`。

**两个限制叠加，模型无路可走。**

## 为什么没早发现

26 条金标里**没有一条**的 bug 在类方法上。所有既有任务都是模块级函数。
工具的限制从来没被触发过 —— 直到有人（我）造了一条类方法的题。

## 解决

**没有修工具**，而是把金标改成模块级函数（`total_perimeter()`）。

理由：修 `Class.method` 目标解析/消歧需要改 runner/executor + 测试，
而当前 26 条金标全是模块级函数，**没有真实需求**。

但限制必须写下来，否则下次又会踩。

## 预防

- [x] 本文档记录限制
- [ ] 造金标时，bug 必须放在**模块级函数**里
- [ ] 若将来真要支持方法：在 mut 目标解析/runner def 名校验中支持
      `Class.method`，处理「同名方法在多个类里」的歧义，并补真实
      `Circle.perimeter` 复现测试
- [ ] 任务描述里出现 `对象.方法` 形式时，工具应当**明确拒绝并说明**，
      而不是让模型烧 13 轮才发现

最后一条是关键：现在失败信息是 `wrong_func_name`，模型不知道是「名字写错」
还是「这里不支持方法」。**报错信息应该区分这两种情况。**

## 现场

`pap/executor.py`（`_find_function`）、`pap/runner.py`（目标名/顶层 def 校验）、
`golden/cases/g25_base_override.json`（修后已改为模块级 `total_perimeter`；
第一版类方法 g25 记录见 `docs/PARAM_SENSITIVITY.md` D23）

**2026-12-26 复核更正**：原条目把根因归为 `_find_function` 只遍历
`tree.body`；当前与 `pap.archive-20261204` 代码均使用 `ast.walk`。
类方法目标不支持的限制本身成立，但根因应改为上述目标名/顶层 def 比较。
