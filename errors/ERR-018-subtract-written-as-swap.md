# ERR-018：「去掉 X」的配置写成了「换成 X」，矩阵结论方向相反

- **日期**：2026-12-06 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：L4 实验脚本
- **分类**：通用 / 实验与文档

## 现象（贴原文，别总结）

段组合扫描第一版跑出来：

```
  full                1943B     +0B   33行  全段（默认，按 carries_*）
  no_tools            3315B  +1372B   60行  去 TOOLS 段
  no_env              2639B   +696B   43行  去 ENVELOPE 段
  no_env_no_tools     2280B   +337B   39行  去 ENVELOPE + TOOLS
```

**名字叫「去 TOOLS」，字节数反而比「全段」多了 1372B。**

三行「减法」全部变大，无一例外。

复现：`python3 experiments/section_sweep.py`

## 根因

配置写的是：

```python
("no_tools", "去 TOOLS 段",
 {"sections": ("control_law", "slot", "envelope", "context_pack")}),
```

基准槽 `v_project` 的默认段是 `control_law + slot + envelope + tools`（**没有 context_pack**）。
我按「减掉 tools」的思路列 sections，却顺手把 `context_pack` 写了进去。
实际效果是**换了一段**（拿掉 tools，塞进 1372B 的 context_pack），不是去掉一段。

1. 我把 `sections` 当成「要保留什么的声明式白名单」，但下笔时按「减掉什么」在想
2. 这两种心智模型混在一行里，**配置本身读起来完全正常**
3. 机制缺口：脚本不校验「减法组必须 ≤ 基准组」

## 解决

按基准槽的实际段集合重写，只做减不做换：

```python
("no_tools", "去 TOOLS", {"sections": ("control_law", "slot", "envelope")}),
("no_env",   "去 ENVELOPE", {"sections": ("control_law", "slot", "tools")}),
```

另开一组 `CTX_SLOT="v_rich"` 单独测 `context_pack`（它只出现在富槽）。
commit `ee5dbdf`。

修后：

| 配置 | 字节 | 相对 full |
|---|---|---|
| full | 1943 | +0 |
| 去 TOOLS | 1584 | −359 |
| 去 ENVELOPE | 908 | **−1035** |
| 去 ENVELOPE + TOOLS | 549 | −1394 |

## 预防

- [ ] **实验脚本里，减法的结果必须比基准小 —— 写成断言，不靠肉眼**：
      `assert kw 含 sections → len(out) <= len(base)`
- [ ] 配置项名字里带「去/减/删」时，sections 必须是**基准段的真子集**，不能引入基准里没有的段
- [x] 能自动化吗：`section_sweep.py` 加 `--selfcheck`，跑前先验「所有减法组都更短」

## 现场

`experiments/section_sweep.py:36` · commit `ee5dbdf`
相关：ERR-013（ab 硬编码把全判「无可应用」）、AI-PAT-002（一次观察当结论）

**2026-12-26 复核补充**：当前“只做减法”的配置、`--selfcheck` 和修后
1943/1584/908/549 数字真实；但第一版 3315/2639/2280 的原始输出未留档，
`ee5dbdf` 只能证明最终脚本落地，不能证明修复前输出；`section_sweep.py`
的 selfcheck 注释把历史 bug 说成 `total - discount` 写成 `total + discount`，
与本条 sections 互换不是同一件事，需要修正。保留为防再犯记录。

## 影响面

这个矩阵只跑了一次就被推翻，**没有结论被引用**。
如果当时没抬头看一眼「去 TOOLS 反而变大」，这张表会进 `PARAM_SENSITIVITY.md`，
变成「段裁剪会让体积增长」这种完全错误的结论——而且它会显得很有数据支撑。
