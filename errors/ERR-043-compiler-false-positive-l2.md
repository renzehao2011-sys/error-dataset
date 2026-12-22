# ERR-043：compiler 把代码里的 verify 和“永不删除”误判成 verify/L2，T15 6 次 mutate 全不落盘

- **日期**：2026-12-21 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：agent-pap compiler / `pap/compiler.py`、T15 executor
- **分类**：agent-pap / 编译与风险

## 现象（贴原文，别总结）

T15 跑 R2 的 T1 时，计划标题/判据包含：

```text
select_with_core(task, tools, limit=None, core=("observe","act","verify"))
核心工具永不删除
```

agent-pap 编译器实际给出：

```text
intent=verify  risk=L2
```

`Worker.act` 对 L2 返回 `applied=False`（`reason="L2 需人工点头"`），但
runner 不处理这个 reason，仍记录 `Turn(kind="mutate", applied=False)`；
T15 连续 6 次 `mutate` 后 `E_MAX_TURNS/E1`，而目标文件没有 diff，
`source.history` 的 pre==post。

## 根因

1. `_intent` 直接做子串匹配 `"verify"`，把函数参数签名
   `core=("observe","act","verify")` 当成了用户要求“验证”；
2. `_risk` 直接做子串匹配 `"删除"`，把否定句“永不删除”误判成 L2 危险动作；
3. runner 对 L2 的 `applied=False` 没有立即反馈/中止，只反复 mutate，把
   误分类伪装成“模型不会改”。

## 解决

- `_intent` 先剥掉反引号/引号内的 code literals，再用英文单词边界匹配
  `verify`；
- `_risk` 对紧邻否定短语（永不/不要/不得/禁止/勿/无需/不需要/不用）做排除，
  真删除/转账等仍判 L2；
- 新增 `tests/test_compiler_risk_false_positive.py`：代码引号 verify 不改
  intent、否定删除不判 L2、真实删除仍 L2；
- agent-pap commit `dccb751`，并同步 pap-longrun 的 vendored submodule；
- 修复后 T15 的 T1 能 `mutate` 并通过 `tests/test_select_tools.py`。
- 后续又发现“未被修改或删除”这类句内否定仍被误判；已改为按标点分句检查
  否定前缀，真实删除仍 L2（commit `045f32b`）。

## 预防

- [ ] 意图/风险分类不能对代码标识符和引号字符串做裸子串匹配；先把代码
      字面量剥离或使用边界/上下文。
- [ ] 否定句要显式测试；不能把“永不删除”判成“删除”。
- [ ] 危险等级拒绝写入时，runner 要立即把原因反馈/中止，不能继续录 mutate
      让调用方误以为模型在改。
- [x] 自动化：`tests/test_compiler_risk_false_positive.py`。
- [ ] 门禁候选：对真实任务文本（含函数签名/否定句）做 compiler 回归样例。

## 现场

`pap/compiler.py:80-103`（`_intent`/`_risk`）、
`tests/test_compiler_risk_false_positive.py`、
`pap/runner.py:515-657`（mutate 记录）· 修复 commit `dccb751`
相关：ERR-041、ERR-042
