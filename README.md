# Apple 文本替换工具集

一套用于管理 Apple 系统（macOS / iOS / iPadOS）「文本替换 / 自定义短语」的工具，支持从 Markdown 批量生成 plist，也支持直接在网页中编辑并下载导入文件。

---

## 项目结构

```
keyboardshortcut/
├── README.md                          # 本文档
├── shortcut.md                        # 短语库源文件（Markdown 表格）
├── AppleTextReplacements.plist        # 生成的 Apple 可导入 plist（已加入 .gitignore）
├── md_to_apple_text_replacements.py   # Python 转换脚本（命令行）
├── index.html                         # 网页版生成器（推荐）
├── Apple文本替换导入使用方法.md       # 详细使用教程
└── 苹果自带输入法优化.md              # 输入法优化思路与方案
```

---

## 快速开始（推荐网页版）

最简单的方式是直接打开 `index.html`：

```bash
open index.html
```

### 网页版功能

| 功能 | 说明 |
|---|---|
| 可视化编辑 | 直接输入 shortcut 和 phrase，实时增删改 |
| 批量导入 | 粘贴 Markdown 表格或 CSV 格式，一键解析 |
| 拖拽导入 plist | 把已有的 `.plist` 文件拖进页面，直接加载编辑 |
| 一键下载 | 生成标准 Apple 格式的 `AppleTextReplacements.plist` |
| 自动去重 | 重复的 shortcut 自动保留第一个并提示 |

### 使用步骤

1. **打开网页**
   ```bash
   open index.html
   ```

2. **添加条目**（三种方式）
   - **手动添加**：点击「+ 添加一行」，输入 shortcut 和 phrase
   - **批量导入**：在「批量导入」区域粘贴 Markdown 表格或 CSV 格式，点击「解析导入」
   - **拖拽导入**：把已有的 `.plist` 文件直接拖进页面

3. **编辑调整**
   - 点击任意条目可直接修改
   - 不需要的条目点击「删除」即可
   - 重复的 shortcut 会自动去重并提示

4. **下载 plist**
   - 点击「下载 .plist 文件」按钮
   - 文件名为 `AppleTextReplacements.plist`

5. **导入系统**
   - 将下载的 `.plist` 文件拖入 macOS「系统设置 → 键盘 → 文本替换」
   - 或通过 iCloud 自动同步到 iPhone / iPad

### 批量导入格式示例

支持 Markdown 表格：

```markdown
| shortcut | phrase | 分类 |
|---|---|---|
| gryx | yourname@example.com | 个人信息 |
| hfsd | 收到，我稍后确认一下。 | 回复模板 |
```

也支持简单分隔格式：

```
gryx | yourname@example.com
hfsd | 收到，我稍后确认一下。
```

---

## 命令行方式（Python 脚本）

如果你更喜欢命令行，可以使用 `md_to_apple_text_replacements.py`：

```bash
python3 md_to_apple_text_replacements.py shortcut.md AppleTextReplacements.plist
```

- 表头必须包含 `shortcut` 和 `phrase`（或兼容旧版的 `shortcurt`）
- 支持行内代码格式（如 `` `gryx` ``）
- 分类列仅用于管理，不影响导入

---

## shortcut 命名建议

目标是**「像打拼音一样顺手」**，shortcut 最好满足：

- 纯字母，不需要切换符号
- 多数在 2 到 4 个字符内
- 能盲打
- 不容易和正常中文拼音冲突

### 推荐方案：双字母类别前缀 + 内容缩写

| 分类 | 前缀 | 含义 | 示例 |
|---|---|---|---|
| 个人信息 | `gr` | 个人 | `gryx`（邮箱）、`grdz`（地址） |
| 回复话术 | `hf` | 回复 | `hfsd`（收到）、`hfqr`（确认） |
| 邮件表达 | `yj` | 邮件 | `yjfj`（附件）、`yjkw`（结尾） |
| 项目/术语 | `xm` | 项目 | `xmxq`（需求）、`xmwt`（问题） |
| 人名 | `rm` | 人名 | `rmzs`（张三） |
| 公司 | `gs` | 公司 | `gsmc`（公司名称） |
| 模板 | `mb` | 模板 | `mbtz`（通知模板） |

### 命名示例

```
gryx   →  yourname@example.com
hfsd   →  收到，我确认一下。
xmwt   →  问题：2.1.2
xmxq   →  需求：2.1.2
```

### 命名原则

**短、有规律、低冲突、容易记、方便扩展、能盲打**。

---

## 注意事项

- **不要导入敏感信息**：密码、银行卡号、身份证号、 API Key 等不适合保存到文本替换
- **第一版建议控制在 100 条以内**，方便测试和记忆
- **定期维护**：建议每月回顾，删除不常用的，补充高频的
- **唯一源文件**：推荐只维护 `shortcut.md` 或网页中的列表，不要同时在系统设置里大量手动编辑

---

## 同步说明

Mac、iPhone、iPad 使用同一 Apple ID 并开启 iCloud 同步后，文本替换会自动同步到所有设备。

---

## 相关文档

- `Apple文本替换导入使用方法.md` — 详细的图文教程，包含常见问题解答
- `苹果自带输入法优化.md` — 输入法优化思路、数据源建议、整理方法论
