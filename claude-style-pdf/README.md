# claude-style-pdf

把 Markdown 转成视觉上忠实于 Claude.ai 调性的**暖纸风 PDF**。与 `claude-style-ppt` 同一套设计语言。

- **暖纸风**：温润米色底 `#F4EEE1`、赭红 `#A6645A`、全衬线（思源宋体 + Source Serif Pro）、克制无装饰。
- **作者写 Markdown**：frontmatter 填元信息，正文写 Markdown，少量 `:::` 块指令（callout/pullquote/figure/divider），主题 CSS 负责好看。
- **真 SVG**：波浪强调、封面年轮、线性图标都是矢量。
- **引擎**：Playwright / Chromium 无头打印（全保真、Windows 零原生依赖、无弹窗）。

## 用法

```bash
pip install -r requirements.txt
playwright install chromium
python scripts/build_pdf.py examples/sample.md --output sample.pdf -v
```

详见 `SKILL.md`。
