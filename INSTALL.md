# Claude 暖纸风格 Skills 安装说明

本压缩包含两个 Claude Code 技能：

- **claude-style-pdf** — Markdown → 暖纸风 PDF
- **claude-style-ppt** — 场景采访 → 大纲 → 可编辑 .pptx

两者共用同一套设计语言（米色底 `#F4EEE1`、赭红 `#A6645A`、思源宋体 + Source Serif Pro）。

---

## 🚀 最省心：一键安装

**解压整个压缩包后**：

- **Windows**：双击 **`一键安装-双击我.bat`**
- **macOS / Linux**：终端里运行 `bash install.sh`

脚本会自动完成：
1. 检测 Python（Windows 下若没有，会尝试用 winget 自动安装）
2. 把两个技能文件夹复制到 `~/.claude/skills/`
3. 安装全部 Python 依赖 + Chromium 内核
4. 跑一次 PDF 自检确认可用

> ⚠️ 脚本无法替你做的两件事：
> 1. 若机器完全没有 Python 且 winget 也装不上 → 需你手动去 https://www.python.org 装 Python 3.9+（勾选 *Add to PATH*）后重跑。
> 2. **PPT 的 AI 配图**需要你自己的 **Gemini API Key**（见下文），脚本不会替你填；不填则用占位图。

下面是**手动安装**步骤（脚本失败时备用，或想了解原理时看）。

---

## 一、它是什么

每个技能就是**一个普通文件夹**，不是 .exe，也不是 npm 包。
“安装”=把文件夹放进 Claude Code 的技能目录，再装好 Python 依赖。

## 二、第 1 步：放置技能文件夹

把 `claude-style-pdf`、`claude-style-ppt` 两个文件夹**整个**复制到：

- **Windows**：`C:\Users\<你的用户名>\.claude\skills\`
- **macOS / Linux**：`~/.claude/skills/`

放好后应是：
```
~/.claude/skills/claude-style-pdf/
~/.claude/skills/claude-style-ppt/
```

## 三、第 2 步：装 Python 依赖

前提：电脑已装 **Python 3.9+**（`python --version` 能跑）。

### claude-style-pdf
```bash
cd ~/.claude/skills/claude-style-pdf
pip install -r requirements.txt
playwright install chromium
```
依赖：`markdown` · `jinja2` · `pyyaml` · `playwright`（+ Chromium 内核约 100–150MB）。PDF 渲染纯本地、不联网、无弹窗。

### claude-style-ppt
```bash
cd ~/.claude/skills/claude-style-ppt
pip install -r requirements.txt
```
依赖：`python-pptx` · `Pillow` · `google-genai` · `requests` · `jsonschema` · `PyYAML`。

> ⚠️ **AI 配图需要 Gemini API Key**。没有也能生成 PPT，只是配图位置用占位图。要真图就设环境变量：
> ```bash
> # Windows (PowerShell)
> setx GEMINI_API_KEY "你的key"
> # macOS / Linux
> export GEMINI_API_KEY="你的key"
> ```

## 四、第 3 步：（推荐）装中文字体

最佳排版建议装 **思源宋体**（Source Han Serif SC）+ **Source Serif Pro / 4**。缺字体不报错，会自动回退，只是不够还原。

---

## 五、验证安装

```bash
cd ~/.claude/skills/claude-style-pdf
python scripts/build_pdf.py examples/sample.md --output test.pdf -v
```
看到 `"ok": true` 并生成 `test.pdf` 即成功。

## 六、怎么用

放好并装好依赖后，直接对 **Claude Code** 说：
- “用 claude-style-pdf 把这篇笔记做成 PDF”
- “用 claude-style-ppt 帮我做一份关于 XX 的演示”

不熟命令行也行——直接让 Claude Code “帮我装好这两个技能的依赖”，它会替你跑安装命令。

## 七、常见问题

| 现象 | 原因 / 解决 |
|---|---|
| 双击 bat 闪退 | 多半没装 Python；按提示装好后重双击 |
| PDF 报 `playwright` 错误 | 没跑 `playwright install chromium`，补跑一次 |
| PDF 字体不是宋体 | 没装思源宋体，属正常回退 |
| PPT 配图是占位框 | 没配 `GEMINI_API_KEY`，属正常 |
| 命令 `python` 不存在 | 没装 Python，去 python.org 安装 |
| Claude Code 看不到技能 | 文件夹没放在 `~/.claude/skills/<名字>/` 下 |

---

每个技能文件夹内的 `SKILL.md` / `README.md` 有更详细用法。
