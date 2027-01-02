# 错误索引

一行一条，按编号排。共 76 条。分区说明见 [CATEGORIES.md](./CATEGORIES.md)。

| 编号 | 一句话 | 分类 | 级别 | 状态 | 文件 |
|---|---|---|---|---|---|
| ERR-001 | 信封手写「测试全绿」，同一轮 verify 是 FAIL | 通用 / 证据与测量 | S0 | Fixed | [`ERR-001-fake-envelope.md`](./ERR-001-fake-envelope.md) |
| ERR-002 | 把一次采样的 65% 写成「通过率」 | 通用 / 证据与测量 | S1 | Fixed | [`ERR-002-single-run-as-rate.md`](./ERR-002-single-run-as-rate.md) |
| ERR-003 | 用 5 次采样判「稳过 / 稳挂」 | 通用 / 证据与测量 | S1 | Fixed | [`ERR-003-five-samples-classify.md`](./ERR-003-five-samples-classify.md) |
| ERR-004 | `audit_fp.py` 从未成功运行过 | 通用 / 测试与门禁 | S1 | Mitigated | [`ERR-004-audit-never-ran.md`](./ERR-004-audit-never-ran.md) |
| ERR-005 | 20 条金标里 4 条本身写错 | 通用 / 测试与门禁 | S0 | Fixed | [`ERR-005-golden-self-defects.md`](./ERR-005-golden-self-defects.md) |
| ERR-006 | 把波动归因到 temperature | 通用 / 证据与测量 | S2 | Mitigated | [`ERR-006-temperature-hypothesis.md`](./ERR-006-temperature-hypothesis.md) |
| ERR-007 | `delta=` 传给模型的是路径名，不是文件内容 | agent-pap / 协议与执行 | S0 | Fixed | [`ERR-007-delta-passed-keys.md`](./ERR-007-delta-passed-keys.md) |
| ERR-008 | runner 内部键（`__error__` / `__refuse__`）漏进模型上下文 | agent-pap / 协议与执行 | S2 | Fixed | [`ERR-008-internal-keys-leaked.md`](./ERR-008-internal-keys-leaked.md) |
| ERR-009 | 函数名写错被当成「新增函数」静默追加 | agent-pap / 协议与执行 | S1 | Fixed | [`ERR-009-wrong-func-treated-as-add.md`](./ERR-009-wrong-func-treated-as-add.md) |
| ERR-010 | `bad_source_retry` 的原因不回填，模型在同一个坑里重试 5 次 | agent-pap / 协议与执行 | S0 | Fixed | [`ERR-010-badsource-reason-not-fed-back.md`](./ERR-010-badsource-reason-not-fed-back.md) |
| ERR-011 | `conftest.py` 缺失，约 14 次实验全部无效 | 通用 / 文件与环境 | S1 | Fixed | [`ERR-011-conftest-missing.md`](./ERR-011-conftest-missing.md) |
| ERR-012 | `store.bump()` 非原子，并发 40 次只记了 23 次 | 通用 / 静默失败与并发 | S1 | Fixed | [`ERR-012-store-bump-race.md`](./ERR-012-store-bump-race.md) |
| ERR-013 | 消融脚本硬编码函数名 + 正则 bug，伪造出「0/3」 | 通用 / 实验与文档 | S0 | Fixed | [`ERR-013-ab-hardcoded-and-faked.md`](./ERR-013-ab-hardcoded-and-faked.md) |
| ERR-014 | 60/60 被当成「稳定 100%」 | 通用 / 证据与测量 | S2 | Open | [`ERR-014-100pct-called-stable.md`](./ERR-014-100pct-called-stable.md) |
| ERR-015 | 测试里的断言是 `if False else True`，永远通过 | 通用 / 测试与门禁 | S0 | Fixed | [`ERR-015-tautological-assertion.md`](./ERR-015-tautological-assertion.md) |
| ERR-016 | `tar --exclude='README.md'` 排除了所有目录的 README | 通用 / 文件与环境 | S2 | Fixed | [`ERR-016-tar-exclude-overmatch.md`](./ERR-016-tar-exclude-overmatch.md) |
| ERR-017 | 重构后所有「按模块名」的装置静默归零，其中一个还是守卫测试 | 通用 / 测试与门禁 | S1 | Fixed | [`ERR-017-rename-broke-name-checks.md`](./ERR-017-rename-broke-name-checks.md) |
| ERR-018 | 「去掉 X」的配置写成了「换成 X」，矩阵结论方向相反 | 通用 / 实验与文档 | S2 | Fixed | [`ERR-018-subtract-written-as-swap.md`](./ERR-018-subtract-written-as-swap.md) |
| ERR-019 | 「十一项门禁」实际只有十道，README 和脚本注释都这么写 | 通用 / 实验与文档 | S3 | Fixed | [`ERR-019-gate-count-mismatch.md`](./ERR-019-gate-count-mismatch.md) |
| ERR-020 | 用 2 条金标判「参数测不出来」，并把结论写进不做清单 | 通用 / 证据与测量 | S1 | Fixed | [`ERR-020-two-golden-judge-unmeasurable.md`](./ERR-020-two-golden-judge-unmeasurable.md) |
| ERR-021 | 把「结果不明确」写成「测不出来」，且数字无留档 | 通用 / 证据与测量 | S2 | Fixed | [`ERR-021-unclear-written-as-no-diff.md`](./ERR-021-unclear-written-as-no-diff.md) |
| ERR-022 | 把「结构化自陈」当成「自审查」，还配了一条假检查 | 通用 / 证据与测量 | S1 | Mitigated | [`ERR-022-self-audit-is-self-report.md`](./ERR-022-self-audit-is-self-report.md) |
| ERR-023 | 账本字段恒为 0，三层各自静默丢失 | 通用 / 静默失败与并发 | S0 | Fixed | [`ERR-023-ledger-tokens-always-zero.md`](./ERR-023-ledger-tokens-always-zero.md) |
| ERR-024 | 每跑一次门禁就清空生产数据库 | 通用 / 测试与门禁 | S0 | Fixed | [`ERR-024-gate-wipes-production-db.md`](./ERR-024-gate-wipes-production-db.md) |
| ERR-025 | `step_run` 从第一天就 import 不了（依赖方向错一层） | agent-pap / 模块与依赖 | S1 | Fixed | [`ERR-025-pap-depends-on-experiments.md`](./ERR-025-pap-depends-on-experiments.md) |
| ERR-026 | `roi_reckless: 2.0` 是死阈值，分支从不触发 | agent-pap / 路由与策略 | S2 | Disclosed | [`ERR-026-dead-threshold-roi-reckless.md`](./ERR-026-dead-threshold-roi-reckless.md) |
| ERR-027 | `mut` 只支持模块级函数，改类方法必然失败 | agent-pap / 协议与执行 | S2 | Disclosed | [`ERR-027-mut-cannot-target-methods.md`](./ERR-027-mut-cannot-target-methods.md) |
| ERR-028 | 改动只覆盖部分出口，测试全绿但主路径一次没生效 | 通用 / 测试与门禁 | S1 | Fixed | [`ERR-028-partial-path-patch.md`](./ERR-028-partial-path-patch.md) |
| ERR-029 | `claims.append` 拼 id 是 read-then-write，并发静默丢一半 | 通用 / 静默失败与并发 | S1 | Fixed | [`ERR-029-claims-id-race.md`](./ERR-029-claims-id-race.md) |
| ERR-030 | `pipeline --model` 的 lambda 用了未定义变量 `m`，模型路径一跑就 NameError | 通用 / 静默失败与并发 | S1 | Fixed | [`ERR-030-pipeline-model-undefined-m.md`](./ERR-030-pipeline-model-undefined-m.md) |
| ERR-031 | `golden/repeat.py` 的 `once()` 里 `task` 未定义，重复度量一跑就 NameError | 通用 / 静默失败与并发 | S1 | Fixed | [`ERR-031-repeat-undefined-task.md`](./ERR-031-repeat-undefined-task.md) |
| ERR-032 | 多 done_when 下“NOW 只映射 1 条”恒真，T19 每个正常任务都报 WARN | pap-longrun / 状态与决策 | S2 | Fixed | [`ERR-032-warn-tautology.md`](./ERR-032-warn-tautology.md) |
| ERR-033 | 达到阈值后永久为真：预算预警按 plan revision 重报、DecisionGate progress 每步重验 | pap-longrun / 状态与决策 | S2 | Fixed | [`ERR-033-threshold-never-resets.md`](./ERR-033-threshold-never-resets.md) |
| ERR-034 | T19 的 NOW 取值和 driver 不一致且全 done 跳过终态，可能误判 unmapped 或漏掉结束空档 | pap-longrun / 状态与决策 | S1 | Fixed | [`ERR-034-now-mismatch-terminal-gap.md`](./ERR-034-now-mismatch-terminal-gap.md) |
| ERR-035 | T19 已批准 done_when 同步信任当前 plan，手工改动可绕过审批；HUMAN 阻断没有恢复出口 | pap-longrun / 状态与决策 | S1 | Fixed | [`ERR-035-approved-sync-human-deadend.md`](./ERR-035-approved-sync-human-deadend.md) |
| ERR-036 | 分档触发条件声明了但没接线：O4 key-node triggers 与 DecisionGate milestone/budget 不可达 | pap-longrun / 状态与决策 | S2 | Open | [`ERR-036-declared-tier-triggers-unwired.md`](./ERR-036-declared-tier-triggers-unwired.md) |
| ERR-037 | run_task 声称按任务收窄 allowlist，但 Worker 一直只用全局 ALLOW | agent-pap / 协议与执行 | S1 | Fixed | [`ERR-037-per-task-allowlist-unwired.md`](./ERR-037-per-task-allowlist-unwired.md) |
| ERR-038 | T27 只改 agent-pap 仓库，T15 用 vendored submodule 仍未生效 | pap-longrun / 集成与依赖 | S2 | Fixed | [`ERR-038-vendored-submodule-stale.md`](./ERR-038-vendored-submodule-stale.md) |
| ERR-039 | README 四档工具剪枝表有两行找不到原始数据，却当成单调证据 | 通用 / 证据与测量 | S2 | Mitigated | [`ERR-039-missing-tool-prune-rows.md`](./ERR-039-missing-tool-prune-rows.md) |
| ERR-040 | R2 的 selected 在 coupon 任务上恒等于 core，90 calls 不能验证核心外智能选择 | 通用 / 证据与测量 | S2 | Mitigated | [`ERR-040-selected-equals-core.md`](./ERR-040-selected-equals-core.md) |
| ERR-041 | R2 验收任务没定义 limit 语义，T15 实现成“额外工具数上限”而失败 | 通用 / 契约与接口 | S2 | Mitigated | [`ERR-041-limit-semantics-ambiguity.md`](./ERR-041-limit-semantics-ambiguity.md) |
| ERR-042 | T15 的全局 --test 覆盖每任务 verify，T1 会用错验收测试 | pap-longrun / 执行与验收 | S1 | Fixed | [`ERR-042-cli-test-overrides-task-verify.md`](./ERR-042-cli-test-overrides-task-verify.md) |
| ERR-043 | compiler 把代码 verify 和“永不删除”误判成 verify/L2，T15 6 次 mutate 全不落盘 | agent-pap / 编译与风险 | S1 | Fixed | [`ERR-043-compiler-false-positive-l2.md`](./ERR-043-compiler-false-positive-l2.md) |
| ERR-044 | R2 验收测试依赖未写进任务契约的内部 helper，T15 实现成另一套接口 | 通用 / 契约与接口 | S2 | Mitigated | [`ERR-044-hidden-experiment-helper-contract.md`](./ERR-044-hidden-experiment-helper-contract.md) |
| ERR-045 | T15 初始 planner 把 task.parent 设成 plan_id，prepare 直接抛 traceback | pap-longrun / 规划与任务契约 | S1 | Fixed | [`ERR-045-planner-parent-plan-id.md`](./ERR-045-planner-parent-plan-id.md) |
| ERR-046 | questioner 返回非 JSON 直接把 prepare 崩掉，没有重试或降级 | pap-longrun / 规划与任务契约 | S1 | Fixed | [`ERR-046-questioner-invalid-json-aborts.md`](./ERR-046-questioner-invalid-json-aborts.md) |
| ERR-047 | T15 planner 丢掉原始任务里的验收标签/字段，executor 看不到完整契约 | pap-longrun / 规划与任务契约 | S1 | Mitigated | [`ERR-047-planner-drops-acceptance-contract.md`](./ERR-047-planner-drops-acceptance-contract.md) |
| ERR-048 | T15 executor 多测试 verify 只取第一个匹配测试，T2 无改动却 executor ok，随后 review BLOCK | pap-longrun / 执行与验收 | S1 | Fixed | [`ERR-048-executor-picks-first-test.md`](./ERR-048-executor-picks-first-test.md) |
| ERR-049 | planner 返回非法 JSON 直接让 prepare 失败，没有重试 | pap-longrun / 规划与任务契约 | S1 | Fixed | [`ERR-049-planner-invalid-json-aborts.md`](./ERR-049-planner-invalid-json-aborts.md) |
| ERR-050 | fix_probe 的 V2/V3 是同一条件却写成 705B→686B 提升，686B v_lean 未测 | 通用 / 实验与文档 | S2 | Mitigated | [`ERR-050-fix-probe-same-condition-and-vlean-mislabel.md`](./ERR-050-fix-probe-same-condition-and-vlean-mislabel.md) |
| ERR-051 | 输出优化的结构合规 3/3 / 多轮 drift 0 没有脚本和原始数据 | 通用 / 证据与测量 | S2 | Mitigated | [`ERR-051-output-optimisation-claims-without-raw-data.md`](./ERR-051-output-optimisation-claims-without-raw-data.md) |
| ERR-052 | 四条报告 emit 得出但 parse 丢弃，四段齐全/分区顺序也未校验 | agent-pap / 协议与执行 | S2 | Fixed | [`ERR-052-envelope-report-parsed-away-and-not-validated.md`](./ERR-052-envelope-report-parsed-away-and-not-validated.md) |
| ERR-053 | T30 把 README 测试数改成 492，实际 490，门禁变红 | 通用 / 实验与文档 | S3 | Fixed | [`ERR-053-readme-test-count-492-wrong.md`](./ERR-053-readme-test-count-492-wrong.md) |
| ERR-054 | 代码块放在 NOTE 后被并进 NOTE，runner 又不走 check，NOTE 上限失效 | agent-pap / 协议与执行 | S2 | Fixed | [`ERR-054-code-after-note-bypasses-note-limit.md`](./ERR-054-code-after-note-bypasses-note-limit.md) |
| ERR-055 | v_lean+HINT 不列 META 七行字段，旧 runner 只 parse 掩盖；接入 check 后 0/10 | agent-pap / 协议与执行 | S1 | Fixed | [`ERR-055-vlean-hint-missing-meta-template.md`](./ERR-055-vlean-hint-missing-meta-template.md) |
| ERR-056 | planner 在 requirement_refs 写非 A<n> 文本，被新执行前置检查误当缺失锚点拦截 | pap-longrun / 规划与任务契约 | S1 | Fixed | [`ERR-056-planner-requirement-refs.md`](./ERR-056-planner-requirement-refs.md) |
| ERR-057 | planner 给出的 budget.rounds 小于任务数，导致任务未完成就 budget_exhausted | pap-longrun / 规划与任务契约 | S2 | Fixed | [`ERR-057-planner-budget-rounds.md`](./ERR-057-planner-budget-rounds.md) |
| ERR-058 | planner next 列出全部任务导致 prepare 失败（next 最多 2 个） | pap-longrun / 规划与任务契约 | S1 | Fixed | [`ERR-058-planner-next-limit.md`](./ERR-058-planner-next-limit.md) |
| ERR-059 | planner 把 tests 未修改列成 done_when，任务完成后 short planner 返回 gaps | pap-longrun / 规划与任务契约 | S1 | Fixed | [`ERR-059-validation-only-done-when.md`](./ERR-059-validation-only-done-when.md) |
| ERR-060 | human accept 后未恢复原 reviewer，后续任务跳过独立审查 | pap-longrun / 执行与验收 | S1 | Fixed | [`ERR-060-human-accept-reviewer-leak.md`](./ERR-060-human-accept-reviewer-leak.md) |
| ERR-061 | every-step 审查误用 milestone 全量门禁，未来任务未完成会阻塞当前任务 | pap-longrun / 执行与验收 | S1 | Fixed | [`ERR-061-every-step-review-milestone-gate.md`](./ERR-061-every-step-review-milestone-gate.md) |
| ERR-062 | 推理输出耗尽 max_tokens 后截断，runner 误当格式错并循环 | pap-longrun / 执行与验收 | S1 | Fixed | [`ERR-062-reasoning-truncation-loop.md`](./ERR-062-reasoning-truncation-loop.md) |
| ERR-063 | reviewer 输出被截断时不提高预算，T20 复核中断 | pap-longrun / 执行与验收 | S1 | Fixed | [`ERR-063-reviewer-truncation-no-budget.md`](./ERR-063-reviewer-truncation-no-budget.md) |
| ERR-064 | worker mut 不接受类内缩进方法、Class.method 和模块级常量 | pap-longrun / 执行与验收 | S1 | Fixed | [`ERR-064-worker-method-constant-mut.md`](./ERR-064-worker-method-constant-mut.md) |
| ERR-065 | 密钥检查用裸子串，task-input 等普通文本误报为明文密钥 | pap-longrun / 执行与验收 | S1 | Fixed | [`ERR-065-secret-guard-substring-false-positive.md`](./ERR-065-secret-guard-substring-false-positive.md) |
| ERR-066 | urllib 分块读取异常未归为可重试传输错误，长轨迹直接崩溃 | pap-longrun / 执行与验收 | S1 | Fixed | [`ERR-066-http-exception-not-retryable.md`](./ERR-066-http-exception-not-retryable.md) |
| ERR-067 | 协议解析把代码块内的分区头当协议头，修改 PROTOCOL_HINT 被拒绝 | pap-longrun / 执行与验收 | S1 | Fixed | [`ERR-067-zone-header-in-fenced-code.md`](./ERR-067-zone-header-in-fenced-code.md) |
| ERR-068 | T20 R2 候选 gate_stdout 把两文件合计 14 passed 写进单文件 case | pap-longrun / 执行与验收 | S3 | Fixed | [`ERR-068-t20-gate-stdout-wrong-count.md`](./ERR-068-t20-gate-stdout-wrong-count.md) |
| ERR-069 | 重复 decision id 在任务保存为 done 后才抛异常 | pap-longrun / 状态与决策 | S1 | Fixed | [`ERR-069-duplicate-decision-id-after-save.md`](./ERR-069-duplicate-decision-id-after-save.md) |
| ERR-070 | pending review 序列化重复决策抛 ValueError | pap-longrun / 状态与决策 | S2 | Fixed | [`ERR-070-pending-review-duplicate-decisions.md`](./ERR-070-pending-review-duplicate-decisions.md) |
| ERR-071 | 非法 rework 的 AttributeError 漏出 E_BAD_DECISION | pap-longrun / 状态与决策 | S2 | Fixed | [`ERR-071-malformed-decision-rework.md`](./ERR-071-malformed-decision-rework.md) |
| ERR-072 | O4 human_required=true 被忽略，任务继续推进 | pap-longrun / 执行与验收 | S1 | Fixed | [`ERR-072-o4-human-required-ignored.md`](./ERR-072-o4-human-required-ignored.md) |
| ERR-073 | HITL file.write 审批未绑定写入内容 | pap-longrun / 执行与验收 | S1 | Fixed | [`ERR-073-hitl-write-content-unbound.md`](./ERR-073-hitl-write-content-unbound.md) |
| ERR-074 | planner 重复 decision id 的不同内容被静默丢弃 | pap-longrun / 规划与任务契约 | S2 | Fixed | [`ERR-074-planner-duplicate-decision-conflict.md`](./ERR-074-planner-duplicate-decision-conflict.md) |
| ERR-075 | test basis 的 test-result 证据未参与任务匹配 | pap-longrun / 状态与决策 | S2 | Fixed | [`ERR-075-test-basis-result-evidence-unmatched.md`](./ERR-075-test-basis-result-evidence-unmatched.md) |
| ERR-076 | 规划上下文参数被本地源码变量 context 遮蔽 | pap-longrun / 规划与任务契约 | S2 | Fixed | [`ERR-076-prompt-context-shadow.md`](./ERR-076-prompt-context-shadow.md) |
