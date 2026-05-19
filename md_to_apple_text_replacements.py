#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
将 Markdown 表格转换为 Apple 文本替换可导入的 .plist 文件。

支持的表格格式：

| shortcut | phrase | 分类 |
|---|---|---|
| i-yx | yourname@example.com | 个人信息 |
| r-sd | 收到，我稍后确认一下。 | 回复模板 |

用法：

python3 md_to_apple_text_replacements.py input.md output.plist
"""

import sys
import re
import plistlib
from pathlib import Path


def is_markdown_table_separator(line: str) -> bool:
    """
    判断是否为 Markdown 表格分隔行，例如：
    |---|---|---|
    |:---|:---:|---:|
    """
    line = line.strip()
    if not line.startswith("|"):
        return False

    cells = split_markdown_row(line)
    if not cells:
        return False

    for cell in cells:
        cell = cell.strip()
        if not re.fullmatch(r":?-{3,}:?", cell):
            return False

    return True


def split_markdown_row(line: str):
    """
    简单拆分 Markdown 表格行。

    说明：
    - 支持普通的 | 分隔表格；
    - 会去掉首尾空白；
    - 会去掉行首和行尾的 |；
    - 不处理复杂转义表格场景。
    """
    line = line.strip()

    if not line.startswith("|"):
        return []

    if line.startswith("|"):
        line = line[1:]

    if line.endswith("|"):
        line = line[:-1]

    return [cell.strip() for cell in line.split("|")]


def normalize_header(cell: str) -> str:
    """
    统一表头名称，便于识别。
    """
    return cell.strip().lower()


def extract_entries_from_markdown(md_text: str):
    """
    从 Markdown 文本中提取 Apple 文本替换条目。

    只处理包含 shortcut 和 phrase 两列表头的 Markdown 表格。
    """
    lines = md_text.splitlines()
    entries = []

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        if not line.startswith("|"):
            i += 1
            continue

        header_cells = split_markdown_row(line)
        normalized_headers = [normalize_header(cell) for cell in header_cells]

        if "shortcut" not in normalized_headers or "phrase" not in normalized_headers:
            i += 1
            continue

        shortcut_index = normalized_headers.index("shortcut")
        phrase_index = normalized_headers.index("phrase")

        # 下一行通常是 |---|---|---|
        if i + 1 < len(lines) and is_markdown_table_separator(lines[i + 1]):
            i += 2
        else:
            i += 1

        while i < len(lines):
            row_line = lines[i].strip()

            if not row_line.startswith("|"):
                break

            if is_markdown_table_separator(row_line):
                i += 1
                continue

            row_cells = split_markdown_row(row_line)

            max_required_index = max(shortcut_index, phrase_index)
            if len(row_cells) <= max_required_index:
                i += 1
                continue

            shortcut = row_cells[shortcut_index].strip()
            phrase = row_cells[phrase_index].strip()

            # 去掉 Markdown 行内代码标记，例如 `i-yx`
            shortcut = strip_inline_code(shortcut)
            phrase = strip_inline_code(phrase)

            if shortcut and phrase:
                entries.append({
                    "shortcut": shortcut,
                    "phrase": phrase,
                })

            i += 1

        continue

    return entries


def strip_inline_code(text: str) -> str:
    """
    去掉 Markdown 行内代码符号。
    例如：
    `i-yx` -> i-yx
    """
    text = text.strip()
    if len(text) >= 2 and text.startswith("`") and text.endswith("`"):
        return text[1:-1].strip()
    return text


def deduplicate_entries(entries):
    """
    按 shortcut 去重。

    如果同一个 shortcut 出现多次：
    - 保留第一次出现的；
    - 后续重复项忽略。
    """
    seen = set()
    result = []
    duplicates = []

    for item in entries:
        shortcut = item["shortcut"]

        if shortcut in seen:
            duplicates.append(shortcut)
            continue

        seen.add(shortcut)
        result.append(item)

    return result, duplicates


def build_apple_plist(entries):
    """
    构建 Apple 文本替换 plist 数据结构。

    Apple 文本替换通常使用如下结构：

    [
        {
            "phrase": "完整短语",
            "shortcut": "短码"
        }
    ]
    """
    plist_items = []

    for item in entries:
        plist_items.append({
            "phrase": item["phrase"],
            "shortcut": item["shortcut"],
        })

    return plist_items


def main():
    if len(sys.argv) != 3:
        print("用法：python3 md_to_apple_text_replacements.py input.md output.plist")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    if not input_path.exists():
        print(f"错误：找不到输入文件：{input_path}")
        sys.exit(1)

    md_text = input_path.read_text(encoding="utf-8")

    entries = extract_entries_from_markdown(md_text)
    entries, duplicates = deduplicate_entries(entries)

    if not entries:
        print("没有找到可导入的条目。请确认 Markdown 表格中包含 shortcut 和 phrase 两列。")
        sys.exit(1)

    plist_data = build_apple_plist(entries)

    with output_path.open("wb") as f:
        plistlib.dump(
            plist_data,
            f,
            fmt=plistlib.FMT_XML,
            sort_keys=False
        )

    print(f"转换完成：{output_path}")
    print(f"成功导出条目数：{len(entries)}")

    if duplicates:
        print("以下 shortcut 重复，已自动忽略后续重复项：")
        for shortcut in duplicates:
            print(f"- {shortcut}")


if __name__ == "__main__":
    main()
