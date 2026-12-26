# ERR-011：`conftest.py` 缺失，约 14 次实验全部无效

- **日期**：2026-11-30 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：experiments/
- **分类**：通用 / 文件与环境

## 现象
`ModuleNotFoundError: No module named 'coupon'` —— `experiments/ladder_l1.py` 跑不起来。
在此之前产生的约 14 次结果全部作废。

## 根因
1. `ladder_l1.py` 给每个临时工作区写 `d/conftest.py` 把 `src/` 加进
   `sys.path`；一次 `pkill` 连带漏写/杀掉补丁，临时工作区没有 conftest，
   测试 import 失败
2. 实验脚本开跑前没有验证临时工作区能 import，模型改得再对也过不了
3. 机制缺口：**实验装置的写入结果/依赖前置没有检查**

## 解决
补回 `experiments/ladder_l1.py` 临时工作区 `d/conftest.py` 的写入，重跑全部实验
（当前仓库没有 `experiments/conftest.py`；原记录的该路径不实）

## 预防
- [ ] 新写实验脚本，第一件事是「空跑一次确认能 import」
- [ ] 结果文件带脚本 sha，脚本变了旧结果自动失效

## 现场
`experiments/ladder_l1.py:43-48` · `docs/archive/STATE.md:164-166`
