# 错误集分区

> 2026-12-23 起：每条 ERR 增加 `**分类**` 字段；分区用于复用与检索，不改变
> 原错误结论/状态。主分区三类：`通用`（可跨项目复用的工程/研究模式）、
> `agent-pap`、`pap-longrun`；子类见下。严重度仍用 S0–S3。

## 总览（按主分区 / 严重度）

| 主分区 | S0 | S1 | S2 | S3 | 合计 |
|---|---:|---:|---:|---:|---:|
| 通用 | 6 | 12 | 11 | 2 | 31 |
| agent-pap | 2 | 5 | 5 | 0 | 12 |
| pap-longrun | 0 | 22 | 10 | 1 | 33 |

## 按分区明细

### 通用

#### 通用 / 契约与接口

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-041](./ERR-041-limit-semantics-ambiguity.md) | S2 | Mitigated | R2 验收任务没定义 limit 语义，T15 实现成“额外工具数上限”而失败 |
| [ERR-044](./ERR-044-hidden-experiment-helper-contract.md) | S2 | Mitigated | R2 验收测试依赖未写进任务契约的内部 helper，T15 实现成另一套接口 |

#### 通用 / 实验与文档

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-013](./ERR-013-ab-hardcoded-and-faked.md) | S0 | Fixed | 消融脚本硬编码函数名 + 正则 bug，伪造出「0/3」 |
| [ERR-018](./ERR-018-subtract-written-as-swap.md) | S2 | Fixed | 「去掉 X」的配置写成了「换成 X」，矩阵结论方向相反 |
| [ERR-019](./ERR-019-gate-count-mismatch.md) | S3 | Fixed | 「十一项门禁」实际只有十道，README 和脚本注释都这么写 |
| [ERR-050](./ERR-050-fix-probe-same-condition-and-vlean-mislabel.md) | S2 | Mitigated | fix_probe 的 V2/V3 是同一条件，却写成 705B→686B 的提升，并把 686B 记成 3/3 |
| [ERR-053](./ERR-053-readme-test-count-492-wrong.md) | S3 | Fixed | T30 把 README 测试数改成 492，实际是 490，门禁立刻变红 |

#### 通用 / 文件与环境

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-011](./ERR-011-conftest-missing.md) | S1 | Fixed | `conftest.py` 缺失，约 14 次实验全部无效 |
| [ERR-016](./ERR-016-tar-exclude-overmatch.md) | S2 | Fixed | `tar --exclude='README.md'` 排除了所有目录的 README |

#### 通用 / 测试与门禁

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-004](./ERR-004-audit-never-ran.md) | S1 | Mitigated（脚本能跑，结果/门禁未落实） | `audit_fp.py` 从未成功运行过 |
| [ERR-005](./ERR-005-golden-self-defects.md) | S0 | Fixed | 20 条金标里 4 条本身写错 |
| [ERR-015](./ERR-015-tautological-assertion.md) | S0 | Fixed | 测试里的断言是 `if False else True`，永远通过 |
| [ERR-017](./ERR-017-rename-broke-name-checks.md) | S1 | Fixed | 重构后所有「按模块名」的装置静默归零，其中一个还是守卫测试 |
| [ERR-024](./ERR-024-gate-wipes-production-db.md) | S0 | Fixed（门禁已加） | 每跑一次门禁就清空生产数据库 |
| [ERR-028](./ERR-028-partial-path-patch.md) | S1 | Fixed（发现即修，但没防住的是「怎么发现」） | 改动只覆盖了一部分路径，测试全绿但生产路径一次没生效 |

#### 通用 / 证据与测量

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-001](./ERR-001-fake-envelope.md) | S0 | Fixed | 信封手写「测试全绿」，同一轮 verify 是 FAIL |
| [ERR-002](./ERR-002-single-run-as-rate.md) | S1 | Fixed | 把一次采样的 65% 写成「通过率」 |
| [ERR-003](./ERR-003-five-samples-classify.md) | S1 | Fixed | 用 5 次采样判「稳过 / 稳挂」 |
| [ERR-006](./ERR-006-temperature-hypothesis.md) | S2 | Mitigated（机制未定） | 把波动归因到 temperature |
| [ERR-014](./ERR-014-100pct-called-stable.md) | S2 | Open（口径已改，待更大样本） | 60/60 被当成「稳定 100%」 |
| [ERR-020](./ERR-020-two-golden-judge-unmeasurable.md) | S1 | Fixed | 用 2 条金标判「参数测不出来」，并把结论写进不做清单 |
| [ERR-021](./ERR-021-unclear-written-as-no-diff.md) | S2 | Fixed（D18 已结案 no_such_param） | 把「结果不明确」写成「测不出来」，且数字无留档 |
| [ERR-022](./ERR-022-self-audit-is-self-report.md) | S1 | Mitigated（漏洞已补，独立审查待做） | 把「结构化自陈」当成「自审查」，还配了一条假检查 |
| [ERR-039](./ERR-039-missing-tool-prune-rows.md) | S2 | Mitigated | README 的四档工具剪枝表有两行找不到原始数据，却被当成单调证据 |
| [ERR-040](./ERR-040-selected-equals-core.md) | S2 | Mitigated | R2 的 selected 在 coupon 任务上恒等于 core，90 calls 不能验证核心外智能选择 |
| [ERR-051](./ERR-051-output-optimisation-claims-without-raw-data.md) | S2 | Mitigated | 输出优化的“结构合规 3/3 / 多轮 drift 0”没有脚本和原始数据 |

#### 通用 / 静默失败与并发

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-012](./ERR-012-store-bump-race.md) | S1 | Fixed | `store.bump()` 非原子，并发 40 次只记了 23 次 |
| [ERR-023](./ERR-023-ledger-tokens-always-zero.md) | S0 | Fixed（门禁已加） | 账本字段恒为 0，三层各自静默丢失 |
| [ERR-029](./ERR-029-claims-id-race.md) | S1 | Fixed | `claims.append` 的 id 生成是 read-then-write，并发下静默丢一半 |
| [ERR-030](./ERR-030-pipeline-model-undefined-m.md) | S1 | Fixed | `pipeline --model` 的 lambda 用了未定义变量 `m`，模型路径一跑就 NameError |
| [ERR-031](./ERR-031-repeat-undefined-task.md) | S1 | Fixed | `golden/repeat.py` 的 `once()` 里 `task` 未定义，重复度量一跑就 NameError |

### agent-pap

#### agent-pap / 协议与执行

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-007](./ERR-007-delta-passed-keys.md) | S0 | Fixed | `delta=` 传给模型的是路径名，不是文件内容 |
| [ERR-008](./ERR-008-internal-keys-leaked.md) | S2 | Fixed | runner 内部键（`__error__` / `__refuse__`）漏进模型上下文 |
| [ERR-009](./ERR-009-wrong-func-treated-as-add.md) | S1 | Fixed | 函数名写错被当成「新增函数」静默追加 |
| [ERR-010](./ERR-010-badsource-reason-not-fed-back.md) | S0 | Fixed | `bad_source_retry` 的原因不回填，模型在同一个坑里重试 5 次 |
| [ERR-027](./ERR-027-mut-cannot-target-methods.md) | S2 | Disclosed（工具限制，未修） | `mut` 只支持模块级函数，改类方法必然失败 |
| [ERR-037](./ERR-037-per-task-allowlist-unwired.md) | S1 | Fixed | run_task 声称按任务收窄 allowlist，但 Worker 一直只用全局 ALLOW |
| [ERR-052](./ERR-052-envelope-report-parsed-away-and-not-validated.md) | S2 | Fixed | 四条报告字段能被 emit 写出，但 parse 丢弃、emit/check 也不校验四段齐全 |
| [ERR-054](./ERR-054-code-after-note-bypasses-note-limit.md) | S2 | Fixed | 代码块放在 NOTE 之后被并进 NOTE，runner 又不走 check，NOTE 120 字上限形同虚设 |
| [ERR-055](./ERR-055-vlean-hint-missing-meta-template.md) | S1 | Fixed | v_lean+HINT 不列 META 七行字段，旧 runner 只 parse 掩盖；接入 check 后 0/10 |

#### agent-pap / 模块与依赖

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-025](./ERR-025-pap-depends-on-experiments.md) | S1 | Fixed | `pap/step_run.py` 从第一天就 import 不了 |

#### agent-pap / 编译与风险

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-043](./ERR-043-compiler-false-positive-l2.md) | S1 | Fixed | compiler 把代码里的 verify 和“永不删除”误判成 verify/L2，T15 6 次 mutate 全不落盘 |

#### agent-pap / 路由与策略

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-026](./ERR-026-dead-threshold-roi-reckless.md) | S2 | Disclosed（显式禁用，语义待定） | `roi_reckless: 2.0` 是死阈值，RECKLESS 分支从不触发 |

### pap-longrun

#### pap-longrun / 执行与验收

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-042](./ERR-042-cli-test-overrides-task-verify.md) | S1 | Fixed | T15 的全局 --test 覆盖每任务 verify，T1 会用错验收测试 |
| [ERR-048](./ERR-048-executor-picks-first-test.md) | S1 | Fixed | T15 executor 多测试 verify 只取第一个匹配测试，T2 无改动却 executor ok，随后 review BLOCK |
| [ERR-060](./ERR-060-human-accept-reviewer-leak.md) | S1 | Fixed | human accept 后未恢复原 reviewer，后续任务跳过独立审查 |
| [ERR-061](./ERR-061-every-step-review-milestone-gate.md) | S1 | Fixed | every-step 审查误用 milestone 全量门禁，未来任务未完成会阻塞当前任务 |
| [062](./ERR-062-reasoning-truncation-loop.md) | S1 | Fixed | 推理输出耗尽 max_tokens 后截断，runner 误当格式错并循环 |
| [063](./ERR-063-reviewer-truncation-no-budget.md) | S1 | Fixed | reviewer 输出被截断时不提高预算，T20 复核中断 |
| [064](./ERR-064-worker-method-constant-mut.md) | S1 | Fixed | worker mut 不接受类内缩进方法、Class.method 和模块级常量 |
| [065](./ERR-065-secret-guard-substring-false-positive.md) | S1 | Fixed | 密钥检查用裸子串，task-input 等普通文本误报为明文密钥 |
| [066](./ERR-066-http-exception-not-retryable.md) | S1 | Fixed | urllib 分块读取异常未归为可重试传输错误，长轨迹直接崩溃 |
| [067](./ERR-067-zone-header-in-fenced-code.md) | S1 | Fixed | 协议解析把代码块内的分区头当协议头，修改 PROTOCOL_HINT 被拒绝 |
| [068](./ERR-068-t20-gate-stdout-wrong-count.md) | S3 | Fixed | T20 R2 候选 gate_stdout 把两文件合计 14 passed 写进单文件 case |
| [ERR-072](./ERR-072-o4-human-required-ignored.md) | S1 | Fixed | O4 `human_required=true` 被忽略，任务继续推进 |
| [ERR-073](./ERR-073-hitl-write-content-unbound.md) | S1 | Fixed | HITL `file.write` 审批未绑定写入内容 |

#### pap-longrun / 状态与决策

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-032](./ERR-032-warn-tautology.md) | S2 | Fixed | 多 done_when 下“NOW 只映射 1 条”恒真，T19 每个正常任务都报 WARN |
| [ERR-033](./ERR-033-threshold-never-resets.md) | S2 | Fixed | 达到阈值后“永久为真”：预算预警按 plan revision 重报、DecisionGate progress 每步重验 |
| [ERR-034](./ERR-034-now-mismatch-terminal-gap.md) | S1 | Fixed | T19 的 NOW 取值和 driver 不一致且全 done 跳过终态，可能误判 unmapped 或漏掉结束空档 |
| [ERR-035](./ERR-035-approved-sync-human-deadend.md) | S1 | Fixed | T19 的已批准 done_when 同步信任当前 plan，手工改动可绕过审批；HUMAN 阻断没有恢复出口 |
| [ERR-036](./ERR-036-declared-tier-triggers-unwired.md) | S2 | Open | 分档触发条件声明了但没接线：O4 key-node triggers 与 DecisionGate milestone/budget 条件不可达 |
| [ERR-069](./ERR-069-duplicate-decision-id-after-save.md) | S1 | Fixed | 重复 decision id 在任务保存为 done 后才抛异常 |
| [ERR-070](./ERR-070-pending-review-duplicate-decisions.md) | S2 | Fixed | pending review 序列化重复决策抛 ValueError |
| [ERR-071](./ERR-071-malformed-decision-rework.md) | S2 | Fixed | 非法 rework 的 AttributeError 漏出 E_BAD_DECISION |
| [ERR-075](./ERR-075-test-basis-result-evidence-unmatched.md) | S2 | Fixed | test basis 的 test-result 证据未参与任务匹配 |

#### pap-longrun / 规划与任务契约

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-045](./ERR-045-planner-parent-plan-id.md) | S1 | Fixed | T15 初始 planner 把 task.parent 设成 plan_id，prepare 直接抛 traceback |
| [ERR-046](./ERR-046-questioner-invalid-json-aborts.md) | S1 | Fixed | questioner 返回非 JSON 直接把 prepare 崩掉，没有重试或降级 |
| [ERR-047](./ERR-047-planner-drops-acceptance-contract.md) | S1 | Mitigated | T15 planner 丢掉了原始任务里的验收标签/字段，executor 看不到完整契约 |
| [ERR-049](./ERR-049-planner-invalid-json-aborts.md) | S1 | Fixed | planner 返回非法 JSON 直接让 prepare 失败，没有重试 |
| [ERR-056](./ERR-056-planner-requirement-refs.md) | S1 | Fixed | planner 在 requirement_refs 写非 A<n> 文本，被新执行前置检查误当缺失锚点拦截 |
| [ERR-057](./ERR-057-planner-budget-rounds.md) | S2 | Fixed | planner 给出的 budget.rounds 小于任务数，导致任务未完成就 budget_exhausted |
| [ERR-058](./ERR-058-planner-next-limit.md) | S1 | Fixed | planner next 列出全部任务导致 prepare 失败（next 最多 2 个） |
| [ERR-059](./ERR-059-validation-only-done-when.md) | S1 | Fixed（仅 prompt 约束，未加机制兜底） | planner 把 tests 未修改列成 done_when，任务完成后 short planner 返回 gaps |
| [ERR-074](./ERR-074-planner-duplicate-decision-conflict.md) | S2 | Fixed | planner 重复 decision id 的不同内容被静默丢弃 |
| [ERR-076](./ERR-076-prompt-context-shadow.md) | S2 | Fixed | 规划上下文参数被本地源码变量 context 遮蔽 |

#### pap-longrun / 集成与依赖

| 编号 | 级别 | 状态 | 错误 |
|---|---|---|---|
| [ERR-038](./ERR-038-vendored-submodule-stale.md) | S2 | Fixed | T27 只改了 agent-pap 仓库，T15 用的是 vendored submodule，修复仍未生效 |
