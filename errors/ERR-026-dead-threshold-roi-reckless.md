# ERR-026：`roi_reckless: 2.0` 是死阈值，RECKLESS 分支从不触发

- **日期**：2026-12-06 ｜ **级别**：S2 ｜ **状态**：Disclosed（显式禁用，语义待定）
- **模块**：L3 audit / protocol
- **分类**：agent-pap / 路由与策略

## 现象（贴原文，别总结）

`protocol/v1.yaml`：

```yaml
roi_anxiety: 0.5
roi_reckless: 2.0
window_steps: 10
```

`audit.py` 的判定：

```python
roi = ledger.test_roi(conn, A["window_steps"])
...
elif roi > A["roi_reckless"]:
    checks["C6_test_roi"] = "RECKLESS"
```

而 `test_roi`：

```python
return row["inf"] / row["total"]
```

**`inf` 与 `total` 都 ≥0 且 `inf ≤ total`，所以 ROI ∈ [0, 1]。**
条件 `roi > 2.0` **恒为 False** —— RECKLESS 分支是死代码。

## 根因

写协议时把 ROI 当成了某种可以 >1 的比率（比如「信息量/成本」），
但实现里它是**占比**。

和 ERR-022 的 `profile_check` 同类：**声明了但从不生效**。
区别是那个是「假通过」，这个是「假分支」——都不会报错，都占着一个位置。

## 解决

**没有改成 0.95，而是显式禁用。**

理由：RECKLESS 的**语义从没定义清楚**。原注释只写「roi={x} 强制补测」，
但 ROI 高意味着「测试每次都在给出新信息」，这恰恰说明测试有效，
为什么反而要「补测」？

语义不明时贸然让它生效，会让 audit 每轮都判 RECKLESS（实测 ROI 常到 0.96），
**比死代码更糟**。

落地：
- `protocol/v1.yaml` 保留 `2.0`，上方注明「ROI ∈ [0,1]，此值恒不可达 = 显式禁用」
- 加断言 `test_roi_is_ratio_never_exceeds_one`：若将来定义了语义并改成可触发的值，
  这条断言会红，提醒同步更新协议说明

## 预防

- [ ] **凡阈值参数，先把被比较量的取值范围写下来**。`roi > 2.0` 这种错误，
      只要在协议里写一行 `# ROI ∈ [0,1]` 就不会犯。
- [ ] 新增/修改协议阈值时，加一条断言守它的可达性。

相关：ERR-019（`threshold=0.97` 从未使用）、ERR-022（假检查）——
本项目的「声明了但不生效」已经出现三次，是本项目最高频的错误形状。

## 现场

`protocol/v1.yaml`（`roi_anxiety` / `roi_reckless`）、`pap/audit.py`（`C6_test_roi`）、
`tests/test_inspect.py::test_roi_is_ratio_never_exceeds_one`
