# claude-style-ppt

一个 Claude Code Skill：用一句话、一份大纲或一篇文档，生成视觉上忠实于 **Claude.ai 暖纸调性**的**可编辑 .pptx** 演示文稿。支持联网生图配图。

## 它是什么

- **可编辑**：产物是真正的 .pptx，在 PowerPoint / WPS 里能改文字、换图、调主题色——不是导出的图片。
- **Claude 风**：温润米色纸底 `#F4EEE1`、陶土橘 `#D97757`、全衬线排版、克制无装饰。改主题色/字体时全文档同步。
- **块组装**：12 个可复用幻灯片块自由组合，而非固定模板。
- **自动配图**：Nano Banana(Gemini) 生图为主，Unsplash 图库兜底，无密钥时用占位图。

## 用法

直接对 Claude 说：

> 帮我做一份关于「宋代美学」的 PPT
> 把这份大纲做成幻灯片：……
> 用这篇文章做个演示：……

Claude 会识别输入、生成大纲（超过 8 页会先让你确认）、写正文、配图，最后导出 .pptx。

### 命令行（可选，手动调用）

```bash
# 校验 deck.json
python scripts/build_ppt.py deck.json --validate

# 快速预览（不出图，秒出）
python scripts/build_ppt.py deck.json --output out.pptx --skip-images

# 完整生成（含配图）
python scripts/build_ppt.py deck.json --output out.pptx -v

# 查看所有可用块
python scripts/inspect_blocks.py

# 重新生成母版（改了 tokens.py 后）
python scripts/gen_master.py

# 单图测试
python scripts/gen_image.py --prompt "a quiet reading nook" --keywords "reading book" --size portrait --output test.png
```

## 安装依赖

```bash
pip install -r requirements.txt
```

依赖：python-pptx、Pillow、google-genai、requests、jsonschema、PyYAML。

## 配置生图密钥（可选）

不配也能用——配图会是占位图，PPT 正常生成。要 AI 配图：

**方式一（推荐）：环境变量**

```powershell
# Windows PowerShell
setx GEMINI_API_KEY "你的密钥"
setx UNSPLASH_ACCESS_KEY "你的Unsplash密钥"   # 可选兜底
```

**方式二：配置文件**

首次运行会在 `%APPDATA%\claude-style-ppt\providers.yaml` 生成模板，编辑填入密钥即可。

- Gemini 密钥申请：https://aistudio.google.com/apikey
- Unsplash 密钥申请：https://unsplash.com/developers
- 中国大陆访问 Gemini 受限时，在 providers.yaml 的 `base_url` 填中转地址。

## 字体（影响调性）

为最佳效果，请安装：

- **思源宋体 Source Han Serif SC**：https://github.com/adobe-fonts/source-han-serif/releases
- **Source Serif Pro**：https://github.com/adobe-fonts/source-serif/releases

缺字体时会回退到系统衬线体（如宋体），仍能生成，但纸质感有损。

## 目录结构

```
claude-style-ppt/
├── SKILL.md              # Claude 的工作流指南
├── scripts/             # build_ppt / gen_master / gen_image / config / 校验
├── blocks/              # 12 个幻灯片块 + _shared(tokens/primitives/master.pptx)
├── config/              # style_tokens / image_style / providers.example
├── schemas/             # deck.json 的 JSON Schema
├── examples/            # 3 个参考组合 deck.json
└── tests/               # pytest
```

## 设计文档

完整设计与决策见 `docs/superpowers/specs/2026-05-31-claude-style-ppt-design.md`。

## 当前范围（v1）

12 个块：2 封面 / 1 章节分隔 / 3 文字 / 3 图文 / 1 对比 / 1 数字 / 1 结尾。
v2 候选：图表、时间线、暗色主题、HTML 预览、更多块。
