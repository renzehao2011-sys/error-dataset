# ERR-005：20 条金标里 4 条本身写错

- **日期**：2026-11-29 ｜ **级别**：S0 ｜ **状态**：Fixed
- **模块**：golden/
- **分类**：通用 / 测试与门禁

## 现象
| 条 | 错在哪 |
|---|---|
| g11 | 断言算错：sorted 后应 35，写成 20 |
| g04 | `return int(total)` 已转好 float，**起始就通过** |
| g02 | base 已实现 pct 分支，任务就是加 pct |
| g16 | docstring 残留「参数」二字，断言直接过 |

## 根因
1. 金标由 AI 生成后没跑「起始状态」验证
2. 断言由人肉心算，没执行
3. 机制缺口：**没有「起始必须挂」的门禁**

## 解决
写 `tools/check_base_state.py`：起始直接通过就报错。第一次抓出 3/20，修完 0/20，并加 `tests/test_golden_health.py` 守卫。

## 预防
- [ ] 新增金标前，先跑起始状态确认它**会挂**
- [ ] 断言必须真跑一次，不心算
- [x] 自动化：`check_base_state.py` + `test_golden_health.py`（已接进 run.sh）

## 现场
`tools/check_base_state.py` · 相关：AI-PAT-002
