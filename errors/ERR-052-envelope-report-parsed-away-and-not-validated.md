# ERR-052：四条报告字段能被 emit 写出，但 parse 丢弃、emit/check 也不校验四段齐全

- **日期**：2026-12-22 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：agent-pap 输出优化 / `pap/envelope.py`、`tests/test_envelope_report.py`
- **分类**：agent-pap / 协议与执行

## 现象（贴原文，别总结）

`Envelope` 数据类有 `scope/function/boundary/cost` 字段，`emit()` 也能写出四行
（`test_present_report_renders_four_lines` 通过），但 `parse()` 返回的 `Envelope`
四字段永远是空串；`emit()` 对只写 `scope: only` 的信封也照常通过；`check()`
不校验分区顺序，`NOTE/META/DELTA` 乱序也通过。原 `test_report_keys_parseable`
只测试了正则可以匹配键名，没有测试 roundtrip。

## 根因

1. `parse()` 构造 `Envelope` 时只填路由字段，漏传报告四键；
2. 协议要求“写了必须四段齐全”，但这条规则只在独立的 `check_report()` 存在，
   `emit()/check()` 都没有调用；
3. `check()` 依赖 `split_zones()` 的 dict，只检查 set 相等，不检查顺序。

## 解决

- `parse()` 回填四键；
- `check()` 先校验 headers 顺序，再在 META 解析后调用 `check_report(meta)`；
- 新增 3 条测试：报告 roundtrip、部分报告被 emit/check 拒绝、乱序分区被拒绝；
- 全量测试当时 493 passed；后续第二轮补 NOTE/代码块测试后 495 passed，system 字节未变。

## 预防

- [ ] 字段有 emit 路径就必须有 parse roundtrip 测试；
- [ ] 协议“齐全/顺序”规则必须在唯一校验入口执行，不能只放辅助函数；
- [x] 新增回归测试；
- [ ] 门禁候选：检查所有 dataclass 可选字段的 roundtrip。

## 现场

`agent-pap/pap/envelope.py:125-150,218-233`、`tests/test_envelope_report.py:64-110` · commits `82a50c8` / `406a098`
相关：ERR-015、ERR-051
