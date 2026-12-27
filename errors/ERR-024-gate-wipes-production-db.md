# ERR-024：每跑一次门禁就清空生产数据库

- **日期**：2026-12-06 ｜ **级别**：S0 ｜ **状态**：Fixed（门禁已加）
- **模块**：L5 pipeline / 门禁
- **分类**：通用 / 测试与门禁

## 现象（贴原文，别总结）

D16 标定需要 40+ step 的真实数据。跑了 42 次金标攒到：

```
step=42  tests=44  runs=45
```

跑完**两次** `run.sh` 之后再看：

```
step=6  tests=8  runs=9
```

## 根因

`run.sh` 第 5 行是门禁的一部分：

```sh
python3 -m pap.pipeline --demo
```

而 `pipeline.run_once()` 开头：

```python
db = ROOT / "app.db"
if db.exists():
    db.unlink()          # demo 每次干净起跑
```

**demo 的清库逻辑和生产库是同一个文件。** 每跑一次门禁，`app.db` 就被删掉重建。

注释写着「demo 每次干净起跑；**真实运行不删库**」——但当时没有任何「真实运行」路径：
所有入口（含 `--model`）都走 `run_once`，都删。

## 为什么没被发现

- 门禁一直是绿的，**没人想过门禁有副作用**
- `step=6` 这种小数字看起来只是「数据少」，不像「数据被清了」
- 42 → 6 之前没记住准确数值，只记得「四十多步」

**又一个「干净的结果掩盖真实故障」**：门禁通过、程序正常退出、账本里也有行，
只有把两次的 `step` 摆在一起对比才看得出来。

## 解决

- `pipeline` 支持 `PAP_DB` 指定库文件、`PAP_KEEP_DB=1` 保留现有数据
- `run.sh` 顶部 `export PAP_DB=demo.db`，demo 走独立库
- 新增门禁 `tools/check_db_side_effect.py`：跑一次 demo，生产库的
  `step`/`tests`/`runs` 必须一个都不变

用 `export` 而非命令前缀 `PAP_DB=demo.db python3 ...`：
`lint_numbers.check_gate_count` 靠「行首是 python3」数门禁条数，写前缀会少数一条。

## 预防

- [x] 门禁 `check_db_side_effect.py`（反向验证过）
- [x] **验证「破坏性检查」必须在隔离副本里做**。为验证这道检查会红，
      我在真实库上删掉 `PAP_DB` 跑了一遍 —— 又清空一次（86→0）。
      改成 `cp -r . /tmp/iso/proj` 再验证，输出「生产库 step 被改变：77 → 0」，真实库没被碰。
- [x] 检查器第一版在空库上崩了（`meta` 无 `step` → `fetchone()` 返回 `None` 就下标访问）。
      **崩溃也算红，但形状不对**：它该报「step 被改变」，不是自己挂掉。

## 现场

`run.sh`、`pap/pipeline.py`（`run_once` 删除 `app.db`）、`tools/check_db_side_effect.py`
