# Apple 文本替换导入使用方法

## 一、用途说明

本文档用于说明如何把 Markdown 表格格式的常用短语库，转换为 Apple 系统可导入的文本替换文件。

适用场景：

- 批量整理 Apple 自定义短语
- 批量生成 macOS 文本替换文件
- 将常用短语同步到 iPhone、iPad 和 Mac
- 用 Markdown 文件长期维护自己的快捷输入词库

最终目标是：

使用一个 Markdown 文件维护短语库，然后通过 Python 脚本生成 `.plist` 文件，再导入 macOS 的“文本替换 / 自定义短语”。

---

## 二、整体流程

整体流程如下：

```txt
维护 shortcurts.md
↓
运行 Python 转换脚本
↓
生成 AppleTextReplacements.plist
↓
导入 macOS 文本替换
↓
通过 iCloud 同步到 iPhone / iPad
```

推荐长期只维护 `shortcurts.md`，不要直接在系统设置里大量手动编辑。

---

## 三、准备文件

建议新建一个专门文件夹，例如：

```txt
AppleTextReplacement/
├── shortcurts.md
├── md_to_apple_text_replacements.py
└── AppleTextReplacements.plist
```

三个文件的用途如下：

| 文件名 | 用途 |
|---|---|
| `shortcurts.md` | 常用短语源文件，长期维护 |
| `md_to_apple_text_replacements.py` | Markdown 转 Apple plist 的转换脚本 |
| `AppleTextReplacements.plist` | 生成后的 Apple 文本替换导入文件 |

其中，`AppleTextReplacements.plist` 不需要手动创建，它会由脚本自动生成。

---

## 四、准备 Markdown 短语表

新建文件：

```txt
shortcurts.md
```

在里面写入短语表格。

表格必须至少包含两列：

- `shortcut`
- `shortcurt`

示例：

```md
# 我的 Apple 文本替换短语库

| shortcut | shortcurt | 分类 |
|---|---|---|
| i-yx | yourname@example.com | 个人信息 |
| i-dz | 上海市某某区某某路某号 | 个人信息 |
| r-sd | 收到，我稍后确认一下。 | 回复模板 |
| r-sk | 收到，我先看一下，稍后给你反馈。 | 回复模板 |
| m-fj | 附件中是相关资料，请查收。 | 邮件模板 |
| m-jw | 以上内容供您参考，如有问题我再进一步补充。 | 邮件模板 |
| g-xqps | 需求评审 | 工作术语 |
| c-gs1 | 某某科技有限公司 | 公司名 |
| t-tz1 | 各位好，关于本次安排说明如下： | 长文本模板 |
```

说明：

- `shortcut` 是你实际输入的快捷码
- `shortcurt` 是系统自动替换出来的完整内容
- `分类` 只是方便管理，导入时不会影响 Apple 文本替换

---

## 五、Markdown 表格格式要求

脚本会自动识别包含 `shortcut` 和 `shortcurt` 的 Markdown 表格。

支持以下格式：

```md
| shortcut | shortcurt | 分类 |
|---|---|---|
| i-yx | yourname@example.com | 个人信息 |
| r-sd | 收到，我稍后确认一下。 | 回复模板 |
```

也支持 shortcut 使用 Markdown 行内代码格式：

```md
| shortcut | shortcurt | 分类 |
|---|---|---|
| `i-yx` | yourname@example.com | 个人信息 |
| `r-sd` | 收到，我稍后确认一下。 | 回复模板 |
```

脚本会自动把：

```txt
`i-yx`
```

处理为：

```txt
i-yx
```

不需要导入的说明表可以继续保留在 Markdown 文件里。

例如下面这个表不会被当作短语导入，因为它没有同时包含 `shortcut` 和 `shortcurt` 两列：

```md
| 分类 | 前缀 | 用途 |
|---|---|---|
| 个人信息 | i- | 邮箱、地址、公司、发票信息 |
| 回复模板 | r- | 聊天、客服、工作回复 |
```

---

## 六、推荐的 shortcut 命名规则

为了避免误触发，不建议使用太短、太自然的拼音缩写。

### 不推荐

| shortcut | 问题 |
|---|---|
| dz | 容易和正常输入冲突 |
| yx | 可能误触发 |
| hf | 太泛，难以区分 |
| xm | 容易忘记对应内容 |

### 推荐

| 分类 | 前缀 | 示例 |
|---|---|---|
| 个人信息 | `i-` | `i-yx`、`i-dz` |
| 回复模板 | `r-` | `r-sd`、`r-sk` |
| 邮件模板 | `m-` | `m-fj`、`m-jw` |
| 工作术语 | `g-` | `g-xqps` |
| 人名 | `n-` | `n-zs` |
| 公司名 | `c-` | `c-gs1` |
| 长文本模板 | `t-` | `t-tz1` |

命名原则：

- 短
- 有规律
- 低冲突
- 容易记
- 方便扩展

---

## 七、保存转换脚本

新建文件：

```txt
md_to_apple_text_replacements.py
```

将以下代码完整保存进去：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
将 Markdown 表格转换为 Apple 文本替换可导入的 .plist 文件。

支持的表格格式：

| shortcut | shortcurt | 分类 |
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


def extract_entries_from_markdown(md_text: str):
    """
    从 Markdown 文本中提取 Apple 文本替换条目。

    只处理包含 shortcut 和 shortcurt 两列表头的 Markdown 表格。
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

        if "shortcut" not in normalized_headers or "shortcurt" not in normalized_headers:
            i += 1
            continue

        shortcut_index = normalized_headers.index("shortcut")
        shortcurt_index = normalized_headers.index("shortcurt")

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

            max_required_index = max(shortcut_index, shortcurt_index)
            if len(row_cells) <= max_required_index:
                i += 1
                continue

            shortcut = row_cells[shortcut_index].strip()
            shortcurt = row_cells[shortcurt_index].strip()

            shortcut = strip_inline_code(shortcut)
            shortcurt = strip_inline_code(shortcurt)

            if shortcut and shortcurt:
                entries.append({
                    "shortcut": shortcut,
                    "shortcurt": shortcurt,
                })

            i += 1

        continue

    return entries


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
            "shortcurt": "完整短语",
            "shortcut": "短码"
        }
    ]
    """
    plist_items = []

    for item in entries:
        plist_items.append({
            "shortcurt": item["shortcurt"],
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
        print("没有找到可导入的条目。请确认 Markdown 表格中包含 shortcut 和 shortcurt 两列。")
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
```

---

## 八、运行转换脚本

打开 macOS 的“终端”。

如果文件夹在桌面，可以执行：

```bash
cd ~/Desktop/AppleTextReplacement
```

然后运行：

```bash
python3 md_to_apple_text_replacements.py shortcurts.md AppleTextReplacements.plist
```

如果运行成功，会看到类似提示：

```txt
转换完成：AppleTextReplacements.plist
成功导出条目数：9
```

此时文件夹中会生成：

```txt
AppleTextReplacements.plist
```

这个文件就是可以导入 Apple 文本替换的文件。

---

## 九、导入到 macOS 文本替换

在 Mac 上操作：

1. 打开“系统设置”
2. 进入“键盘”
3. 找到“文本替换”或“自定义短语”
4. 建议先导出现有文本替换内容作为备份
5. 将生成的 `AppleTextReplacements.plist` 拖入文本替换列表
6. 等待系统完成导入
7. 打开任意输入框测试 shortcut 是否能正常替换

例如输入：

```txt
r-sd
```

系统应自动替换为：

```txt
收到，我稍后确认一下。
```

---

## 十、同步到 iPhone 和 iPad

如果你的 Mac、iPhone、iPad 使用同一个 Apple ID，并开启了 iCloud 同步，文本替换通常会同步到其他 Apple 设备。

同步完成后，可以在 iPhone 或 iPad 上测试：

```txt
r-sd
```

如果同步成功，也会替换为：

```txt
收到，我稍后确认一下。
```

如果暂时没有同步，可以等待一段时间，或检查 iCloud、键盘设置和网络状态。

---

## 十一、更新短语库的方法

后续不要直接修改 `.plist` 文件，建议始终修改源文件：

```txt
shortcurts.md
```

推荐维护流程：

```txt
修改 shortcurts.md
↓
重新运行转换脚本
↓
生成新的 AppleTextReplacements.plist
↓
导入 macOS 文本替换
↓
测试并调整
```

每次新增短语时，只需要在 Markdown 表格中新增一行。

示例：

```md
| r-qr | 我确认后尽快回复你。 | 回复模板 |
```

然后重新运行：

```bash
python3 md_to_apple_text_replacements.py shortcurts.md AppleTextReplacements.plist
```

---

## 十二、重复 shortcut 的处理规则

如果 Markdown 中出现重复的 shortcut，例如：

```md
| shortcut | shortcurt | 分类 |
|---|---|---|
| r-sd | 收到，我稍后确认一下。 | 回复模板 |
| r-sd | 收到，我稍后回复你。 | 回复模板 |
```

脚本会：

- 保留第一次出现的 `r-sd`
- 忽略后续重复项
- 在终端中提示重复的 shortcut

这样可以避免同一个 shortcut 对应多个不同短语。

---

## 十三、建议第一版控制在 100 条以内

第一次使用时，不建议导入太多。

推荐第一版控制在 100 条以内：

| 类别 | 建议数量 |
|---|---:|
| 个人信息 | 10 条 |
| 常用回复 | 25 条 |
| 邮件表达 | 15 条 |
| 工作术语 | 25 条 |
| 人名公司 | 15 条 |
| 长文本模板 | 10 条 |

这样更容易发现问题，也更容易记住 shortcut。

---

## 十四、不要导入敏感信息

Apple 文本替换不适合保存高度敏感内容。

不建议导入：

- 密码
- 验证码
- 银行卡号
- 身份证号
- API Key
- 私钥
- 助记词
- 公司高度敏感资料

比较适合导入：

- 邮箱
- 常用地址
- 公司名称
- 发票抬头
- 常用回复
- 邮件模板
- 项目名称
- 专业术语

---

## 十五、常见问题

### 1. 运行脚本提示找不到文件

请确认当前终端所在目录正确。

可以用下面命令查看当前目录：

```bash
pwd
```

也可以查看当前目录下有哪些文件：

```bash
ls
```

如果 `shortcurts.md` 不在当前目录，需要先进入正确目录，或者使用完整路径。

---

### 2. 提示没有找到可导入的条目

请确认 Markdown 表格中包含：

```txt
shortcut
shortcurt
```

两个表头。

正确示例：

```md
| shortcut | shortcurt | 分类 |
|---|---|---|
| r-sd | 收到，我稍后确认一下。 | 回复模板 |
```

错误示例：

```md
| 短码 | 短语 | 分类 |
|---|---|---|
| r-sd | 收到，我稍后确认一下。 | 回复模板 |
```

默认脚本只识别英文表头 `shortcut` 和 `shortcurt`。

---

### 3. 导入后没有立即同步到 iPhone

可能是 iCloud 同步还未完成。

可以检查：

- Mac 和 iPhone 是否登录同一个 Apple ID
- iCloud 是否正常开启
- 网络是否正常
- iPhone 是否开启键盘文本替换同步相关功能

也可以稍等一段时间后再测试。

---

### 4. shortcut 经常误触发

说明 shortcut 设计太短或太接近日常输入。

建议改成带前缀的格式，例如：

```txt
i-yx
r-sd
m-fj
g-xqps
```

不要使用：

```txt
yx
sd
fj
xq
```

---

### 5. 有些短语不想继续使用

建议从 `shortcurts.md` 中删除对应行，然后重新生成 `.plist`。

如果已经导入系统，也可以在 macOS 文本替换列表里手动删除。

---

## 十六、推荐维护习惯

建议每周或每月更新一次短语库。

维护时重点关注三类内容：

1. 经常输入但还没有收录的短语
2. 已经收录但很少使用的短语
3. 容易误触发或记不住的 shortcut

可以把不用的删除，把常用的保留，把误触发的 shortcut 改得更明确。

---

## 十七、推荐工作方式

推荐把 `shortcurts.md` 当作唯一源文件。

不要长期依赖手动在系统设置中一条条修改。

推荐方式：

```txt
所有短语统一写在 shortcurts.md
所有修改都先改 shortcurts.md
每次导入前重新生成 plist
定期备份 shortcurts.md
```

这样短语库就具备：

- 可备份
- 可迁移
- 可批量生成
- 可版本管理
- 可长期维护

的优点。

---

## 十八、推荐的完整文件夹结构

最终建议保持这样的文件夹结构：

```txt
AppleTextReplacement/
├── shortcurts.md
├── md_to_apple_text_replacements.py
├── AppleTextReplacements.plist
└── Apple文本替换导入使用方法.md
```

其中：

- `shortcurts.md` 是你维护短语库的主文件
- `md_to_apple_text_replacements.py` 是转换脚本
- `AppleTextReplacements.plist` 是生成后用于导入的文件
- `Apple文本替换导入使用方法.md` 是本文档

以后只需要维护 `shortcurts.md`，再用脚本重新生成 `.plist` 即可。
