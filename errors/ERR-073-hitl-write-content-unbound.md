# ERR-073：HITL file.write 审批未绑定写入内容

- **日期**：2027-01-02 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：core worker / HITL（`core/worker.py`、`hitl.py`）
- **分类**：pap-longrun / 执行与验收

## 现象

执行前 HITL 的授权参数只有 `path`；同一路径旧批准可被新内容复用，risk
reviewer 也看不到写入内容的可核验摘要。

## 根因

1. `Worker` 在写文件前传给 authorizer 的参数没有包含内容摘要；
2. 精确授权 hash 只绑定 kind/path 等字段，同路径不同内容得到同一个授权对象；
3. 缺少“批准后内容改变需重新授权”的负向测试。

## 解决

`Worker._authorize_write` 在每次实际写入前传 `content_sha256`（完整写入文本
摘要），HITL 精确授权 hash 绑定内容；shadow 后置记录保留 `content_hash`
（短摘要）+ `task_id`，文档明确区分。commit `b1e84ac`。回归：
`tests/test_hitl.py::test_write_approval_is_bound_to_content_hash`、
`::test_worker_authorize_blocks_write_before_side_effect`。

## 预防

- [x] 审批参数覆盖实际副作用关键维度：路径 + 写入内容 hash
- [x] 同路径新内容必须重新审批，不能复用旧内容批准
- [x] 授权哈希与内容绑定的负向测试

## 现场

`core/worker.py:227-233`（`_authorize_write`）、`core/worker.py:567-568`
（verify authorization） ·
commit `b1e84ac` ·
`tests/test_hitl.py::test_write_approval_is_bound_to_content_hash`
