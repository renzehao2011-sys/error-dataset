# ERR-016：`tar --exclude='README.md'` 排除了所有目录的 README

- **日期**：2026-12-04 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：迁移脚本（一次性）
- **分类**：通用 / 文件与环境

## 现象
把 pap 迁到 agent-pap 后，4 个子目录的 README 消失了：

```
errors/README.md
experiments/README.md
experiments/results/README.md
golden/README.md
```

而根目录的 README.md 确实是我**想**排除的。

## 根因
```bash
git archive HEAD | tar -x -C dest --exclude='README.md' --exclude='CHANGELOG.md'
```
1. `tar --exclude` 是**模式匹配**，`README.md` 匹配任意路径下的该文件名
2. 我按「路径」的直觉写了「文件名」的规则
3. 机制缺口：**迁移后没有做完整性比对**

## 解决
改用 `--exclude='./README.md'` 锚定根目录，重新导出补回。

commit `6a48d4c`

## 预防
- [ ] 迁移/复制后必须比对：`diff -rq 源 目标`
- [ ] `tar --exclude` 的路径**带 `./` 前缀**才锚定根目录
- [ ] 一次性脚本也要验证结果，不能「跑完就信」

## 现场
一次性迁移命令 · 相关：AI-PAT-003（日志一切正常，结果缺件）

## 为什么记它
这次是**我自己犯的**，而且是在「刚写完一篇关于信息丢失的 README」之后。
说明这类问题不挑人，也不挑时机。
