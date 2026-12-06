# ERR-004：`audit_fp.py` 从未成功运行过

- **日期**：2026-11-27 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：L5 实验脚本

## 现象
PLAN.md 把「自审假阳性」标为已完成。脚本存在，`results/` 里**没有任何它的输出**。

## 根因
1. `import audit` 从仓根跑时 sys.path 不含仓根 → 一次都没跑通
2. 「文件存在」被当成了「功能完成」
3. 机制缺口：**没进 run.sh 的东西等于不存在**

## 解决
修 sys.path + 接进 `run.sh` + 结果存 `results/audit_fp.json`。修完实测假阳性 0/14、漏报 0/5。

## 预防
- [ ] 任何「已完成」的脚本，必须能在 run.sh 里跑出产物
- [x] 自动化：`run.sh` 串起全部检查（已做）

## 现场
`experiments/audit_fp.py` · `run.sh`
