# ERR-029：`claims.append` 的 id 生成是 read-then-write，并发下静默丢一半

- **日期**：2026-12-10 ｜ **级别**：S1 ｜ **状态**：Fixed
- **模块**：L3 claims
- **分类**：通用 / 静默失败与并发

## 现象（贴原文，别总结）

修好 `experiments/concurrency_check.py` 之后第一次真跑：

```
[1] 两进程并发 append: rc=[1, 0] claims=20/40 丢=20 重复组=0 step=21
    stderr: ['sqlite3.IntegrityError: UNIQUE constraint failed: claims.id']
```

**两个进程各 append 20 次，只进去 20 条。** 一个进程全程报错退出，
而**调用方拿不到任何信号** —— `append()` 抛的异常在子进程里，父进程只看到 rc=1。

## 根因

```python
cur = conn.execute("SELECT COUNT(*) c FROM claims").fetchone()["c"]
cid = f"c_{cur + 1:03d}"
conn.execute("INSERT INTO claims(id, ...) VALUES(?, ...)", (cid, ...))
```

read-then-write：
1. A 读 count=20 → 生成 `c_021`
2. B 也读 count=20 → 也生成 `c_021`
3. 一个 INSERT 成功，另一个 `UNIQUE constraint failed`

**和 ERR-012（`store.bump` 的竞态）是完全同族的错误**，而且同一个作者同一天修的
`store.bump`，却漏了 `claims.append` —— 因为两处写法不同（一个是 `UPDATE val=val+1`，
一个是拼字符串 id），看不出是同一类。

## 为什么没早发现

`experiments/concurrency_check.py` 的预防项在 ERR-012 里标了 `[x]`（已做），
但：

1. **它从来没进任何门禁** —— 不在 `run.sh` 里，只靠人想起来才跑
2. **它本身是坏的** —— `import claims as C, store` 在 26 个模块收进 `pap/` 包之后
   就失效了（`ModuleNotFoundError`），而没人跑过所以没人发现
3. 修 import 之后还有第二个 bug：`root = __file__.parent` 指向 `experiments/`
   而不是项目根，子进程 `from pap import ...` 找不到

**三层叠加：检查没接入 → 接入前已坏 → 坏了没人知道。**

## 解决

```python
for _ in range(8):
    cur = conn.execute("SELECT COUNT(*) c FROM claims").fetchone()["c"]
    cid = f"c_{cur + 1:03d}"
    try:
        conn.execute("INSERT ...", (...))
        conn.commit()
        return cid
    except sqlite3.IntegrityError:
        conn.rollback()
        continue
raise RuntimeError("claims.append: 连续 8 次主键冲突")
```

撞了重读重试。8 次是上界——撞到这个数说明有不只并发的问题，应当报错而不是无限重试。

修完实测：`rc=[0, 0] claims=40/40 丢=0 重复组=0 step=40`。

## 预防

- [x] `experiments/concurrency_check.py` 修好（import + root），**并接入 run.sh 作为第 18 道门禁**
- [x] 判据写死：`lost == 0 and dup_groups == 0 and all(rc == 0)`
- [ ] 更根本的：任何 `SELECT COUNT(*) + 1` 生成 id 的地方都要审一遍。
      **当前还有别处这么写吗？** `grep -rn "COUNT(\*).*+ 1" pap/ tools/` 需要定期扫

## 与既有错误的关系

| 错误 | 共同形状 |
|---|---|
| ERR-012 | 同一族竞态（`store.bump`），当时修了但没推广到 `claims` |
| ERR-019 | 检查写了但从未生效（`concurrency_check` 没进 run.sh） |
| ERR-023 | 修了一处，另一处的同类问题还在 |
| ERR-028 | 代码存在 ≠ 代码执行 |

**共同教训：修一个 bug 时，先问「还有谁跟它长得一样」。**
`store.bump` 和 `claims.append` 是同一天同一个人的同一种错，
但如果只看「这次改的地方对不对」，就永远发现不了第二处。

## 现场

`pap/claims.py`、`experiments/concurrency_check.py`、`tests/test_claims.py`、`run.sh`
