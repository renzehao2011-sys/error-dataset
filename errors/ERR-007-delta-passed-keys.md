# ERR-007：`delta=` 传给模型的是路径名，不是文件内容

- **日期**：2026-12-04 ｜ **级别**：S0 ｜ **状态**：Fixed
- **模块**：L2 runner
- **分类**：agent-pap / 协议与执行

## 现象
g12 连续 0/3，模型在代码块里自己写破了：

```
# 无法给出完整函数：/stack 源码未观察（obs 只有 exists/lines/sha）。
```

它写的分支名是 `flat` / `ship`，而真实代码里是 `amount` / `threshold`。**它在凭印象猜。**

## 根因
```python
expand[target] = o.text              # 存了正文
ctx_delta["delta"] = list(expand)    # ← list(dict) 拿到的是【键】
```
1. `list(expand)` = `['src/coupon.py']`，路径名不是内容
2. `_should_detail()` 的设计是对的（第二次 observe 给全文），**链上每一步都对，除了最后一步把值丢了**
3. 机制缺口：**没有任何测试断言「delta 里必须是正文」**

## 解决
`ctx_delta["delta"] = [expand[k] for k in expand]`，commit `4fe2cb5`

## 预防
- [ ] 传递 dict 的「值集合」时，禁止用 `list(d)`，写 `[d[k] for k in d]`
- [x] 自动化：`tests/test_context_hygiene.py::test_delta_carries_body_not_key`

## 现场
`runner.py:187` · 相关：ERR-008、AI-PAT-003

## 影响面
g12：0/3（9–16 轮）→ 3/3（3–4 轮）。
**所有 >40 行的文件都受影响**——之前 90% 的基线是在「模型看不到正文」条件下测的。
