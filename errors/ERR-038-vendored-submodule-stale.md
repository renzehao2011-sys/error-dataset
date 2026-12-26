# ERR-038：T27 只改了 agent-pap 仓库，T15 用的是 vendored submodule，修复仍未生效

- **日期**：2026-12-21 ｜ **级别**：S2 ｜ **状态**：Fixed
- **模块**：跨仓 submodule / `pap-longrun/vendor/agent-pap`、`docs/CONTRACT.md`
- **分类**：pap-longrun / 集成与依赖

## 现象（贴原文，别总结）

先在外层 agent-pap 仓库补了 per-mandate allowlist（ERR-037）并提交
`67d8e82`，外层测试也通过；但用 T15 跑 R2 任务时仍出现：

```
step T1: failed ... [denied]
FAIL(E_NOT_ALLOWED)
```

检查发现 `pap-longrun/vendor/agent-pap` 仍停在旧 commit `f3d4154`；
T15 的 `import_agent_pap()` 读取的是 vendored 协议和 Worker，而不是同级
`/root/workspace/agent-pap`。把外层 agent-pap 的 protocol 副本 allowlist
临时放开也没用，因为 T15 根本不加载目标副本的协议。

## 根因

1. 修复落在“开发用 agent-pap 仓库”，T15 实际加载的是只读 submodule；
2. 契约里的 reference commit 未随修复更新；
3. 外层测试只验证 agent-pap 自己，没有把“T15 加载的 vendored 路径”
   纳入同一条集成验证。

## 解决

- 将 `pap-longrun/vendor/agent-pap` 子模块同步到 `67d8e82`；
- 更新 `docs/CONTRACT.md` 的 reference commit 为
  `67d8e823853e39b607bc9a5e7c09395151c64427`；
- 重新运行 T15：日志出现 `executor.allow_paths`，不再 `E_NOT_ALLOWED`；
- pap-longrun commit `772696f`。

## 预防

- [ ] 跨仓依赖的修复必须同步“运行时实际加载的那份”（submodule/包），并
      更新契约的 reference commit。
- [ ] 集成测试至少要覆盖 vendored 路径，而不能只测源码仓库。
- [ ] 修 allowlist/协议类问题时，先跑一次真实 T15 小任务确认路径。
- [x] 自动化：契约 smoke + T15 allow-path 集成测试；真实 T15 试跑记录。

## 现场

`pap-longrun/.gitmodules`、`vendor/agent-pap`（旧 `f3d4154` → 新 `67d8e82`）、
`docs/CONTRACT.md:11` · 修复 commit `772696f`
相关：ERR-037、ERR-036

**2026-12-26 复核补充**：T31-d 后 `pap-longrun/vendor/agent-pap` 与
`.gitmodules` 已移除，T15 改用自有 `core/worker`；本条现场只作历史，
当前无需再同步子模块。
