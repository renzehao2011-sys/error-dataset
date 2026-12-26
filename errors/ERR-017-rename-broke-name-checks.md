# ERR-017：重构后所有「按模块名」的装置静默归零，其中一个还是守卫测试

- **日期**：2026-12-06 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：L4 工具质检 / L5 门禁
- **分类**：通用 / 测试与门禁

## 现象（贴原文，别总结）

整理目录（26 个模块从根目录收进 `pap/` 包）后，跑依赖图：

```
生成 docs/DEPENDENCY.md：24 模块，0 条边
```

**退出码 0，没有异常，没有任何警告。** 24 个模块全在，一条依赖都没有。

同一个根因还发生在守卫测试上：

```
python3 -m pytest tests/test_layer_boundary.py -q
3 passed in 0.21s
```

三条全绿。但其中 `test_a_layer_does_not_import_b_layer` 此刻已经不可能失败了。

复现：把任意模块从 `import X` 改成 `from pkg import X`，然后跑依赖图与层边界测试。

## 根因

两处都是同一行取法：

```python
base = node.module.split(".")[0]       # gen_deps.py
mods.add(node.module.split(".")[0])    # test_layer_boundary._imports()
```

`from pap import store` 的 `node.module` 是 `"pap"`，真正的模块名在 `node.names` 里。
于是：

1. **依赖图**：24 个模块全部解析成 `"pap"`，不在 `LAYERS` 里 → 全部丢弃 → **0 条边**
2. **守卫测试**：A 层的 imports 全变成 `{"pap"}`，与 `B_LAYER` 求交集永远为空 →
   断言 `not leaked` **永远成立**

3. **机制缺口**：两处都只判断「有没有报错」，没有判断「有没有产出」。

**最危险的是第 2 条**：它不是红了，是**绿着失效**。
红会被修，绿会被信任。

## 解决

两处都剥前缀，必要时从 `names` 取：

```python
parts = node.module.split(".")
if parts[0] == "pap":
    if len(parts) > 1 and parts[1] in LAYERS: deps.add(parts[1])
    elif node.module == "pap":
        for a in node.names: deps.add(a.name)
```

commit `bf41ed9`。修完：24 模块 / **63 条边**，层边界测试回到真检查。

## 预防

- [ ] **批量改名之后，先看「产出数量」再看「有没有报错」**。
      依赖图 0 条边、扫描器 0 命中、索引 0 条——数量归零就是装置失效的信号。
- [ ] 守卫测试写完后，**故意制造一次违规**，确认它会红。
      「没红过」的守卫等于没有守卫。
- [x] 能自动化吗：给 `gen_deps` 加一条自检——模块数 > 0 而边数 == 0 时 `sys.exit(1)`。

## 现场

`tools/gen_deps.py:29` · `tests/test_layer_boundary.py:24` · commit `bf41ed9`
相关：ERR-008（内部键泄漏）、AI-PAT-003（静默降级）、AI-PAT-007（装置报成功≠装置做了事）

## 影响面

修复前那一次跑出来的 `docs/DEPENDENCY.md` 是**空的**，但文件生成成功、被门禁放行。
如果没在整理后立刻重看这张图，这份「0 条边」的依赖文档会留在仓库里被当成事实引用。

**2026-12-26 复核补充**：目录整理在 `bf41ed9`，自检/守卫防护落在
`368256a`；“24 模块 / 63 条边”未找到旧产物留档，当前依赖图已是 33 模块。
