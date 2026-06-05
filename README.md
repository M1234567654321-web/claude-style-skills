<div align="center">

# 🎨 Claude 暖纸风格 Skills

**让 Claude Code 一句话生成「Claude.ai 同款暖纸风」的 PDF 与 PPT**

把笔记、文章、文档，变成温润米色底、赭红/陶土橘点缀、全衬线排版的精致成品。

[![License: MIT](https://img.shields.io/badge/License-MIT-A6645A.svg)](LICENSE)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-F4EEE1)
![Python](https://img.shields.io/badge/python-3.9%2B-D97757)
![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-A6645A)

如果它帮到了你，**点个 ⭐ Star** 是对作者最大的鼓励！

</div>

---

## ✨ 这是什么

两个开箱即用的 **Claude Code 技能（Skill）**，共用同一套设计语言 —— 温润米色纸底 `#F4EEE1`、赭红 `#A6645A` / 陶土橘 `#D97757`、思源宋体 + Source Serif Pro 全衬线排版、克制无装饰。视觉上忠实还原 **Claude.ai 的纸感调性**。

| 技能 | 干什么 | 产物 |
|---|---|---|
| 📄 **claude-style-pdf** | Markdown → 暖纸风 PDF | 高保真 PDF（纯本地渲染、不联网、无弹窗） |
| 📊 **claude-style-ppt** | 一句话 / 大纲 / 文档 → 演示文稿 | **真正可编辑的 .pptx**（PowerPoint / WPS 里能改字换图调色） |

装好之后，你只需要对 Claude Code 说一句话：

> 「用 claude-style-pdf 把这篇笔记做成 PDF」
> 「用 claude-style-ppt 帮我做一份关于宋代美学的演示」

剩下的它全包了 —— 识别输入、生成大纲、写正文、配图、导出成品。

---

## 👀 效果预览

> 下面这套 PDF 与 PPT，就是用本仓库的两个 skill **生成它们自己的项目介绍**得到的 —— 一句需求，成品如下。
> 想看完整版：[📄 示例 PDF](docs/sample.pdf) · [📊 示例 PPTX](docs/sample.pptx)（可下载，PPT 在 PowerPoint / WPS 里能直接编辑）。

### 📊 claude-style-ppt 生成的演示（16:9 可编辑 .pptx）

| | |
|:--:|:--:|
| ![PPT 封面](docs/preview-ppt-cover.png) | ![PPT 卡片页](docs/preview-ppt-cards.png) |
| ![PPT 图标要点](docs/preview-ppt-points.png) | ![PPT 数字页](docs/preview-ppt-stat.png) |

### 📄 claude-style-pdf 生成的文档（暖纸风 PDF）

| | |
|:--:|:--:|
| ![PDF 封面](docs/preview-pdf-cover.png) | ![PDF 正文](docs/preview-pdf-content.png) |

---

## 🌟 为什么你会喜欢它

- **不是模板，是设计语言**：颜色、字体、间距、SVG 装饰成体系，改一处主题色全文档同步，不会有「套模板」的廉价感。
- **PPT 真的能编辑**：产物是原生 `.pptx`，不是导出的图片 —— 文字、配图、主题色都能在 PowerPoint / WPS 里继续改。
- **PDF 全本地、零打扰**：Playwright / Chromium 无头打印，不联网、无弹窗，Windows 上零原生依赖。
- **块组装而非死模板**：PPT 提供 12 个可复用幻灯片块（封面 / 分隔 / 文字 / 图文 / 对比 / 数字 / 结尾）自由组合。
- **AI 自动配图**：PPT 支持 Nano Banana(Gemini) 生图，Unsplash 兜底，没有密钥也能用占位图正常生成。
- **真小白也能用**：不会命令行？直接让 Claude Code「帮我装好这两个技能的依赖」，它替你跑安装命令。

---

## 🚀 快速开始（一键安装）

> 前提：电脑装了 [Python 3.9+](https://www.python.org)（安装时记得勾选 *Add to PATH*）。

1. **下载本仓库**（绿色 `Code` 按钮 → `Download ZIP`，或 `git clone`）并解压。
2. 一键安装：
   - **Windows**：双击 **`一键安装-双击我.bat`**
   - **macOS / Linux**：终端运行 `bash install.sh`

脚本会自动：检测 Python → 把两个技能复制到 `~/.claude/skills/` → 安装全部 Python 依赖 + Chromium 内核 → 跑一次 PDF 自检确认可用。

完整步骤、手动安装、常见问题见 **[INSTALL.md](INSTALL.md)**。

---

## 🎯 怎么用

装好后，直接对 **Claude Code** 说话即可：

```
用 claude-style-pdf 把这篇文章做成 PDF
把这份大纲做成幻灯片：……
用这篇文章给我做个演示：……
```

也支持命令行手动调用（可选）：

```bash
# PDF：把示例 Markdown 渲染成 PDF
cd ~/.claude/skills/claude-style-pdf
python scripts/build_pdf.py examples/sample.md --output sample.pdf -v

# PPT：快速预览（不出图，秒出）
cd ~/.claude/skills/claude-style-ppt
python scripts/build_ppt.py examples/deck_book_share.json --output out.pptx --skip-images
```

---

## 🔑 可选：AI 配图密钥（仅 PPT）

不配也能用，配图位置会是占位图，PPT 照常生成。想要真图就设环境变量：

```powershell
# Windows PowerShell
setx GEMINI_API_KEY "你的密钥"
setx UNSPLASH_ACCESS_KEY "你的Unsplash密钥"   # 可选兜底
```

- Gemini 密钥：https://aistudio.google.com/apikey
- Unsplash 密钥：https://unsplash.com/developers
- 中国大陆访问 Gemini 受限时，可在 `providers.yaml` 的 `base_url` 填中转地址。

---

## 🔤 推荐字体（影响还原度）

为最佳纸质排版，建议安装：

- **思源宋体 Source Han Serif SC** — https://github.com/adobe-fonts/source-han-serif/releases
- **Source Serif Pro** — https://github.com/adobe-fonts/source-serif/releases

缺字体不报错，会自动回退到系统衬线体，只是纸感稍有损失。

---

## 📁 目录结构

```
.
├── claude-style-pdf/      # Markdown → 暖纸风 PDF 技能
├── claude-style-ppt/      # 文档/大纲 → 可编辑 .pptx 技能
├── INSTALL.md             # 详细安装说明 + 常见问题
├── install.ps1 / .sh      # 安装脚本
└── 一键安装-双击我.bat     # Windows 一键安装
```

每个技能文件夹内的 `SKILL.md` / `README.md` 有更详细的用法与设计说明。

---

## ❓ 常见问题

| 现象 | 原因 / 解决 |
|---|---|
| 双击 bat 闪退 | 多半没装 Python，装好后重双击 |
| PDF 报 `playwright` 错误 | 补跑一次 `playwright install chromium` |
| PDF 字体不是宋体 | 没装思源宋体，属正常回退 |
| PPT 配图是占位框 | 没配 `GEMINI_API_KEY`，属正常 |
| Claude Code 看不到技能 | 文件夹要放在 `~/.claude/skills/<名字>/` 下 |

---

## 🤝 贡献 & 反馈

欢迎提 Issue 反馈问题、PR 贡献新的幻灯片块或主题。觉得好用的话，别忘了 **点个 ⭐ Star** 让更多人看到！

## 📜 License

[MIT](LICENSE) © 2026
