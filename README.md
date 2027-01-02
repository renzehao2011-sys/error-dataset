# 错误档案

**这里记的都是已经发生、有证据的事。**

- 规范：[`SPEC.md`](./SPEC.md)
- 模板：[`templates/`](./templates/)

## 门禁

```bash
./run.sh
```

检查 ERR 条目的编号/文件格式、日期/级别/状态/模块、必要章节，以及
`README.md` / `errors/README.md` 索引是否同步；不调用任何模型。

## 索引

### 错误（ERR）

- 分区与严重度总览：[errors/CATEGORIES.md](./errors/CATEGORIES.md)

| # | 错误 | 级别 |
|---|---|---|
| [001](./errors/ERR-001-fake-envelope.md) | 信封手写「测试全绿」，verify 是 FAIL | S0 |
| [002](./errors/ERR-002-single-run-as-rate.md) | 一次采样的 65% 写成「通过率」 | S1 |
| [003](./errors/ERR-003-five-samples-classify.md) | 5 次采样判「稳过/稳挂」 | S1 |
| [004](./errors/ERR-004-audit-never-ran.md) | `audit_fp.py` 从未运行过 | S1 |
| [005](./errors/ERR-005-golden-self-defects.md) | 20 条金标里 4 条本身写错 | S0 |
| [006](./errors/ERR-006-temperature-hypothesis.md) | 把波动归因到 temperature | S2 |
| [007](./errors/ERR-007-delta-passed-keys.md) | **`delta=` 传的是路径名不是正文** | S0 |
| [008](./errors/ERR-008-internal-keys-leaked.md) | 内部键漏进模型上下文 | S2 |
| [009](./errors/ERR-009-wrong-func-treated-as-add.md) | 函数名写错被当「新增」静默追加 | S1 |
| [010](./errors/ERR-010-badsource-reason-not-fed-back.md) | 重试不告诉原因，模型盲撞 178 次 | S0 |
| [011](./errors/ERR-011-conftest-missing.md) | `conftest.py` 缺失，14 次实验作废 | S1 |
| [012](./errors/ERR-012-store-bump-race.md) | `bump()` 非原子，40 次记 23 | S1 |
| [013](./errors/ERR-013-ab-hardcoded-and-faked.md) | 消融脚本硬编码，伪造出「0/3」 | S0 |
| [014](./errors/ERR-014-100pct-called-stable.md) | 60/60 被当成「稳定 100%」 | S2 |
| [015](./errors/ERR-015-tautological-assertion.md) | **测试断言是 `if False else True`，永远通过** | S0 |
| [016](./errors/ERR-016-tar-exclude-overmatch.md) | `tar --exclude='README.md'` 排除了所有目录的 README | S2 |
| [017](./errors/ERR-017-rename-broke-name-checks.md) | 重构后所有「按模块名」的装置静默归零 | S1 |
| [018](./errors/ERR-018-subtract-written-as-swap.md) | 「去掉 X」写成了「换成 X」，结论方向相反 | S2 |
| [019](./errors/ERR-019-gate-count-mismatch.md) | 「十一项门禁」实际只有十道 | S3 |
| [020](./errors/ERR-020-two-golden-judge-unmeasurable.md) | 用 2 条金标判「参数测不出来」 | S1 |
| [021](./errors/ERR-021-unclear-written-as-no-diff.md) | 把「结果不明确」写成「测不出来」 | S2 |
| [022](./errors/ERR-022-self-audit-is-self-report.md) | 把「结构化自陈」当「自审查」，还配了假检查 | S1 |
| [023](./errors/ERR-023-ledger-tokens-always-zero.md) | **账本字段恒为 0，三层各自静默丢失** | S0 |
| [024](./errors/ERR-024-gate-wipes-production-db.md) | **每跑一次门禁就清空生产数据库** | S0 |
| [025](./errors/ERR-025-pap-depends-on-experiments.md) | `step_run` 从第一天就 import 不了（依赖方向错一层） | S1 |
| [026](./errors/ERR-026-dead-threshold-roi-reckless.md) | `roi_reckless: 2.0` 是死阈值，分支从不触发 | S2 |
| [027](./errors/ERR-027-mut-cannot-target-methods.md) | `mut` 只支持模块级函数，改类方法必然失败 | S2 |
| [028](./errors/ERR-028-partial-path-patch.md) | 改动只覆盖部分出口，测试全绿但主路径一次没生效 | S1 |
| [029](./errors/ERR-029-claims-id-race.md) | `claims.append` 拼 id 是 read-then-write，并发静默丢一半 | S1 |
| [030](./errors/ERR-030-pipeline-model-undefined-m.md) | `pipeline --model` 的 lambda 用了未定义变量 `m`，模型路径一跑就 NameError | S1 |
| [031](./errors/ERR-031-repeat-undefined-task.md) | `golden/repeat.py` 的 `once()` 里 `task` 未定义，重复度量一跑就 NameError | S1 |
| [032](./errors/ERR-032-warn-tautology.md) | 多 done_when 下“NOW 只映射 1 条”恒真，T19 每个正常任务都报 WARN | S2 |
| [033](./errors/ERR-033-threshold-never-resets.md) | 达到阈值后永久为真：预算预警按 plan revision 重报、DecisionGate progress 每步重验 | S2 |
| [034](./errors/ERR-034-now-mismatch-terminal-gap.md) | T19 的 NOW 取值和 driver 不一致且全 done 跳过终态，可能误判或漏检 | S1 |
| [035](./errors/ERR-035-approved-sync-human-deadend.md) | T19 的 approved 同步信任当前 plan，手工改动绕过审批；HUMAN 无恢复出口 | S1 |
| [036](./errors/ERR-036-declared-tier-triggers-unwired.md) | 分档触发条件声明了但没接线：O4 key-node 与 DecisionGate milestone/budget 不可达 | S2 |
| [037](./errors/ERR-037-per-task-allowlist-unwired.md) | run_task 声称按任务收窄 allowlist，但 Worker 一直只用全局 ALLOW | S1 |
| [038](./errors/ERR-038-vendored-submodule-stale.md) | T27 只改 agent-pap 仓库，T15 用 vendored submodule 仍未生效 | S2 |
| [039](./errors/ERR-039-missing-tool-prune-rows.md) | README 四档工具剪枝表有两行找不到原始数据，却当成单调证据 | S2 |
| [040](./errors/ERR-040-selected-equals-core.md) | R2 的 selected 在 coupon 任务上恒等于 core，90 calls 不能验证核心外智能选择 | S2 |
| [041](./errors/ERR-041-limit-semantics-ambiguity.md) | R2 验收任务没定义 limit 语义，T15 实现成“额外工具数上限”而失败 | S2 |
| [042](./errors/ERR-042-cli-test-overrides-task-verify.md) | T15 的全局 --test 覆盖每任务 verify，T1 会用错验收测试 | S1 |
| [043](./errors/ERR-043-compiler-false-positive-l2.md) | compiler 把代码 verify 和“永不删除”误判成 verify/L2，T15 6 次 mutate 全不落盘 | S1 |
| [044](./errors/ERR-044-hidden-experiment-helper-contract.md) | R2 验收测试依赖未写进任务契约的内部 helper，T15 实现成另一套接口 | S2 |
| [045](./errors/ERR-045-planner-parent-plan-id.md) | T15 初始 planner 把 task.parent 设成 plan_id，prepare 直接抛 traceback | S1 |
| [046](./errors/ERR-046-questioner-invalid-json-aborts.md) | questioner 返回非 JSON 直接把 prepare 崩掉，没有重试或降级 | S1 |
| [047](./errors/ERR-047-planner-drops-acceptance-contract.md) | T15 planner 丢掉原始任务里的验收标签/字段，executor 看不到完整契约 | S1 |
| [048](./errors/ERR-048-executor-picks-first-test.md) | T15 executor 多测试 verify 只取第一个匹配测试，T2 无改动却 executor ok，随后 review BLOCK | S1 |
| [049](./errors/ERR-049-planner-invalid-json-aborts.md) | planner 返回非法 JSON 直接让 prepare 失败，没有重试 | S1 |
| [050](./errors/ERR-050-fix-probe-same-condition-and-vlean-mislabel.md) | fix_probe 的 V2/V3 同条件却写成 705B→686B 提升；686B v_lean 未测 | S2 |
| [051](./errors/ERR-051-output-optimisation-claims-without-raw-data.md) | 输出优化的结构合规/多轮 drift 无脚本和原始数据 | S2 |
| [052](./errors/ERR-052-envelope-report-parsed-away-and-not-validated.md) | 四条报告 parse 丢弃、emit/check 未校验四段齐全与分区顺序 | S2 |
| [053](./errors/ERR-053-readme-test-count-492-wrong.md) | README 测试数误写 492，实际 490，门禁变红 | S3 |
| [054](./errors/ERR-054-code-after-note-bypasses-note-limit.md) | 代码块跟在 NOTE 后被并入 NOTE，runner 不走 check，NOTE 上限失效 | S2 |
| [055](./errors/ERR-055-vlean-hint-missing-meta-template.md) | v_lean+HINT 不列 META 七行字段，旧 parse 放行；接入 check 后 0/10 | S1 |
| [056](./errors/ERR-056-planner-requirement-refs.md) | planner 在 requirement_refs 写非 A<n> 文本，被新执行前置检查误当缺失锚点拦截 | S1 |
| [057](./errors/ERR-057-planner-budget-rounds.md) | planner 给出的 budget.rounds 小于任务数，导致任务未完成就 budget_exhausted | S2 |
| [058](./errors/ERR-058-planner-next-limit.md) | planner next 列出全部任务导致 prepare 失败（next 最多 2 个） | S1 |
| [059](./errors/ERR-059-validation-only-done-when.md) | planner 把 tests 未修改列成 done_when，任务完成后 short planner 返回 gaps | S1 |
| [060](./errors/ERR-060-human-accept-reviewer-leak.md) | human accept 后未恢复原 reviewer，后续任务跳过独立审查 | S1 |
| [061](./errors/ERR-061-every-step-review-milestone-gate.md) | every-step 审查误用 milestone 全量门禁，未来任务未完成会阻塞当前任务 | S1 |
| [062](./errors/ERR-062-reasoning-truncation-loop.md) | 推理输出耗尽 max_tokens 后截断，runner 误当格式错并循环 | S1 |
| [063](./errors/ERR-063-reviewer-truncation-no-budget.md) | reviewer 输出被截断时不提高预算，T20 复核中断 | S1 |
| [064](./errors/ERR-064-worker-method-constant-mut.md) | worker mut 不接受类内缩进方法、Class.method 和模块级常量 | S1 |
| [065](./errors/ERR-065-secret-guard-substring-false-positive.md) | 密钥检查用裸子串，task-input 等普通文本误报为明文密钥 | S1 |
| [066](./errors/ERR-066-http-exception-not-retryable.md) | urllib 分块读取异常未归为可重试传输错误，长轨迹直接崩溃 | S1 |
| [067](./errors/ERR-067-zone-header-in-fenced-code.md) | 协议解析把代码块内的分区头当协议头，修改 PROTOCOL_HINT 被拒绝 | S1 |
| [068](./errors/ERR-068-t20-gate-stdout-wrong-count.md) | T20 R2 候选 gate_stdout 把两文件合计 14 passed 写进单文件 case | S3 |
| [069](./errors/ERR-069-duplicate-decision-id-after-save.md) | 重复 decision id 在任务保存为 done 后才抛异常 | S1 |
| [070](./errors/ERR-070-pending-review-duplicate-decisions.md) | pending review 序列化重复决策抛 ValueError | S2 |
| [071](./errors/ERR-071-malformed-decision-rework.md) | 非法 rework 的 AttributeError 漏出 E_BAD_DECISION | S2 |
| [072](./errors/ERR-072-o4-human-required-ignored.md) | O4 human_required=true 被忽略，任务继续推进 | S1 |
| [073](./errors/ERR-073-hitl-write-content-unbound.md) | HITL file.write 审批未绑定写入内容 | S1 |
| [074](./errors/ERR-074-planner-duplicate-decision-conflict.md) | planner 重复 decision id 的不同内容被静默丢弃 | S2 |
| [075](./errors/ERR-075-test-basis-result-evidence-unmatched.md) | test basis 的 test-result 证据未参与任务匹配 | S2 |
| [076](./errors/ERR-076-prompt-context-shadow.md) | 规划上下文参数被本地源码变量 context 遮蔽 | S2 |

### AI 协作陷阱（AI-PAT）

| # | 模式 | 级别 |
|---|---|---|
| [001](./ai-patterns/AI-PAT-001-cannot-means-incapable.md) | **把「代码写错」说成「能力不行/无法实现」** | 致命 |
| [002](./ai-patterns/AI-PAT-002-one-observation-as-conclusion.md) | 把一次观测当成结论 | 严重 |
| [003](./ai-patterns/AI-PAT-003-silent-degradation.md) | 改了但没改对，日志却一切正常 | 致命 |
| [006](./ai-patterns/AI-PAT-006-skip-requirements.md) | **跳过需求分析，直接给「简化版方案」** | 致命 |
| [007](./ai-patterns/AI-PAT-007-tool-reports-success-without-output.md) | 装置「报成功」不等于装置「做了事」——产出数量才是证据 | 致命 |

### 决策（ADR）

| # | 决策 |
|---|---|
| [001](./decisions/ADR-001-single-file-records.md) | 错误记录用单文件不用目录 |
| [002](./decisions/ADR-002-compress-four-templates.md) | 四份长模板压成一份规范 |
| [003](./decisions/ADR-003-mutation-testing.md) | 金标通过之外，还要测「测试能不能抓住错误」 |

## 一条最重要的

**「能力不行」是本项目出现频率最高、代价最大的误判。**
四次「模型做不到」，四次都是链路上丢了信息（见 AI-PAT-001）。

判据只有一条：**能不能指出「改了哪一行会让它变成能」？**
指得出 → 是 bug。指不出且有不做的证据 → 才可能是边界。
