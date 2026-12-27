#!/usr/bin/env python3
"""Lightweight gate for error-dataset: IDs, required metadata, indexes."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ERRORS = ROOT / "errors"
LEVELS = {"S0", "S1", "S2", "S3"}
STATUSES = ("Open", "Fixed", "Mitigated", "Recurring", "Disclosed")
CATEGORY_PREFIXES = ("通用", "agent-pap", "pap-longrun")


def metadata(text: str, label: str) -> str:
    match = re.search(rf"\*\*{label}\*\*[：:]\s*([^｜|\n]+)", text)
    return match.group(1).strip() if match else ""


def err_ids(index: str) -> list[str]:
    return re.findall(r"^\|\s*(ERR-\d{3})\s*\|", index, re.MULTILINE)


def main() -> int:
    problems: list[str] = []
    files = sorted(ERRORS.glob("ERR-*.md"))
    if not files:
        problems.append("errors/ 下没有 ERR-*.md")
    ids: list[str] = []
    counts: dict[tuple[str, str], int] = {}
    for path in files:
        number = re.match(r"^ERR-(\d{3})-[A-Za-z0-9-]+\.md$", path.name)
        if not number:
            problems.append(f"文件名格式错误：{path.name}")
            continue
        error_id = f"ERR-{number.group(1)}"
        ids.append(error_id)
        text = path.read_text(encoding="utf-8")
        first = text.splitlines()[0] if text else ""
        heading = re.match(r"^#\s+(ERR-\d{3})\s*[：:]\s*(.+)$", first)
        if not heading:
            problems.append(f"{error_id} 标题格式错误")
        elif heading.group(1) != error_id or not heading.group(2).strip():
            problems.append(f"{error_id} 标题编号/标题不匹配：{first}")
        if not re.search(r"\*\*日期\*\*[：:]\s*\d{4}-\d{2}-\d{2}\b", text):
            problems.append(f"{error_id} 缺合法日期")
        level_raw = metadata(text, "级别")
        level = level_raw.strip("*")
        if level not in LEVELS:
            problems.append(f"{error_id} 级别非法：{level!r}")
        elif level != level_raw:
            problems.append(f"{error_id} 级别字段带了多余 Markdown：{level_raw!r}")
        status = metadata(text, "状态")
        if not status.startswith(STATUSES):
            problems.append(f"{error_id} 状态非法：{status!r}")
        if not metadata(text, "模块"):
            problems.append(f"{error_id} 缺模块")
        category = metadata(text, "分类")
        prefix, sep, sub = category.partition(" / ")
        if not category or not sep or prefix not in CATEGORY_PREFIXES or not sub.strip():
            problems.append(f"{error_id} 分类非法：{category!r}")
        if prefix:
            counts[(prefix, level)] = counts.get((prefix, level), 0) + 1
        for section in ("## 现象", "## 根因", "## 预防"):
            if section not in text:
                problems.append(f"{error_id} 缺章节：{section}")
        if not re.search(r"^## 现场\s*$", text, re.MULTILINE):
            problems.append(f"{error_id} 缺章节：## 现场")
        if "## 解决" not in text and "## 修法" not in text:
            problems.append(f"{error_id} 缺章节：## 解决/## 修法")

    if len(ids) != len(set(ids)):
        problems.append("ERR 编号重复")
    expected = [f"ERR-{i:03d}" for i in range(1, len(ids) + 1)]
    if ids != expected:
        problems.append(f"ERR 编号不连续：{ids}")

    errors_index = ERRORS / "README.md"
    if not errors_index.is_file():
        problems.append("缺 errors/README.md")
        index_ids: list[str] = []
    else:
        index_text = errors_index.read_text(encoding="utf-8")
        index_ids = err_ids(index_text)
        if index_ids != ids:
            problems.append("errors/README.md 的 ERR 行与文件列表不同步")
        count = re.search(r"共\s*(\d+)\s*条", index_text)
        if not count or int(count.group(1)) != len(ids):
            problems.append("errors/README.md 的“共 N 条”与文件数不同步")
        for path, error_id in zip(files, ids):
            if path.name not in index_text:
                problems.append(f"errors/README.md 缺文件链接：{path.name}")
        categories = ERRORS / "CATEGORIES.md"
        if not categories.is_file():
            problems.append("缺 errors/CATEGORIES.md")
        else:
            categories_text = categories.read_text(encoding="utf-8")
            for path in files:
                if path.name not in categories_text:
                    problems.append(f"errors/CATEGORIES.md 缺条目：{path.name}")
            summary: dict[str, list[int]] = {}
            for line in categories_text.splitlines():
                match = re.match(
                    r"^\|\s*(通用|agent-pap|pap-longrun)\s*\|\s*"
                    r"(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|",
                    line)
                if match:
                    summary[match.group(1)] = [
                        int(match.group(index)) for index in range(2, 7)]
            for main in CATEGORY_PREFIXES:
                got = summary.get(main)
                if got is None:
                    problems.append(f"errors/CATEGORIES.md 总览缺主分区：{main}")
                    continue
                expected = [counts.get((main, level), 0)
                            for level in ("S0", "S1", "S2", "S3")]
                expected.append(sum(expected))
                if got != expected:
                    problems.append(
                        f"errors/CATEGORIES.md 总览计数不一致：{main} {got} != {expected}")

    top_index = ROOT / "README.md"
    if not top_index.is_file():
        problems.append("缺根 README.md")
    else:
        top_text = top_index.read_text(encoding="utf-8")
        links = dict(re.findall(
            r"\[(\d{3})\]\(\./errors/(ERR-\d{3}-[^)]+\.md)\)", top_text))
        # re.findall returns (number, filename) tuples; the dict is number -> filename.
        top_ids = {f"ERR-{number}" for number in links}
        if top_ids != set(ids):
            problems.append("根 README.md 的 ERR 链接与文件列表不同步")
        err_rows = re.findall(
            r"^\|\s*\[(\d{3})\]\(\./errors/ERR-", top_text, re.MULTILINE)
        if err_rows != sorted(err_rows):
            problems.append("根 README.md 的 ERR 索引行顺序不是 001..N")
        if len(err_rows) != len(ids):
            problems.append("根 README.md 的 ERR 索引行数不是唯一 N 行")
        ai_pat_at = top_text.find("### AI 协作陷阱")
        if ai_pat_at != -1 and re.search(
                r"^\|\s*\[(\d{3})\]\(\./errors/ERR-", top_text[ai_pat_at:],
                re.MULTILINE):
            problems.append("根 README.md 的 ERR 索引行出现在 ERR 表之外")
        for error_id in ids:
            number = error_id[-3:]
            filename = links.get(number)
            if not filename or not (ERRORS / filename).is_file():
                problems.append(f"根 README.md 链接缺失/悬空：{error_id}")

    if problems:
        print("error-dataset lint failed:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print(f"error-dataset lint ok: {len(ids)} entries, index synced")
    return 0


if __name__ == "__main__":
    sys.exit(main())
