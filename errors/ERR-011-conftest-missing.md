# ERR-011：`conftest.py` 缺失，约 14 次实验全部无效

- **日期**：2026-11-30 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：experiments/
- **分类**：通用 / 文件与环境

## 现象
`ModuleNotFoundError: No module named 'coupon'` —— `experiments/ladder_l1.py` 跑不起来。
在此之前产生的约 14 次结果全部作废。

## 根因
1. 实验脚本直接 `import coupon`，依赖 pytest 的 rootdir 注入
2. 没有 conftest.py 就没有那个注入
3. 机制缺口：**实验脚本的依赖前置没有检查**

## 解决
补 `experiments/conftest.py`，重跑全部实验

## 预防
- [ ] 新写实验脚本，第一件事是「空跑一次确认能 import」
- [ ] 结果文件带脚本 sha，脚本变了旧结果自动失效

## 现场
`experiments/conftest.py`
