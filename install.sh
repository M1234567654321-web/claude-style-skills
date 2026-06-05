#!/usr/bin/env bash
# Claude 暖纸风 Skills 一键安装脚本 (macOS / Linux)
# 用法：在终端执行  bash install.sh   （或 chmod +x install.sh && ./install.sh）
set -e

HERE="$(cd "$(dirname "$0")" && pwd)"
SKILLS="$HOME/.claude/skills"

info(){ printf "\033[36m[*] %s\033[0m\n" "$1"; }
ok(){   printf "\033[32m[OK] %s\033[0m\n" "$1"; }
warn(){ printf "\033[33m[!] %s\033[0m\n" "$1"; }
err(){  printf "\033[31m[X] %s\033[0m\n" "$1"; }

# 1. 找 Python
info "检测 Python ..."
PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1; then
    if "$c" --version 2>&1 | grep -q "Python 3"; then PY="$c"; break; fi
  fi
done
if [ -z "$PY" ]; then
  err "未检测到 Python 3。请先安装 Python 3.9+：macOS 可用 'brew install python'，Linux 用包管理器，然后重跑本脚本。"
  exit 1
fi
ok "Python 可用: $($PY --version 2>&1)"

# 2. 复制技能
info "复制技能到 $SKILLS ..."
mkdir -p "$SKILLS"
for name in claude-style-pdf claude-style-ppt; do
  if [ ! -d "$HERE/$name" ]; then warn "源缺失，跳过: $name"; continue; fi
  rm -rf "$SKILLS/$name"
  cp -R "$HERE/$name" "$SKILLS/"
  ok "已放置: $name"
done

# 3. 装依赖
info "升级 pip ..."
"$PY" -m pip install --upgrade pip --quiet || true

info "安装 claude-style-pdf 依赖 ..."
"$PY" -m pip install -r "$SKILLS/claude-style-pdf/requirements.txt"
info "安装 Chromium 内核（约 100-150MB）..."
"$PY" -m playwright install chromium
ok "PDF 技能依赖完成"

info "安装 claude-style-ppt 依赖 ..."
"$PY" -m pip install -r "$SKILLS/claude-style-ppt/requirements.txt"
ok "PPT 技能依赖完成"

# 4. 自检
info "运行 PDF 自检 ..."
OUT="/tmp/claude-pdf-selftest.pdf"
if "$PY" "$SKILLS/claude-style-pdf/scripts/build_pdf.py" "$SKILLS/claude-style-pdf/examples/sample.md" --output "$OUT" -v >/dev/null 2>&1 && [ -f "$OUT" ]; then
  ok "PDF 自检通过"; rm -f "$OUT"
else
  warn "PDF 自检未通过，请手动检查"
fi

echo ""
ok "全部完成！两个技能已装到 $SKILLS"
warn "可选：PPT 的 AI 配图需要 Gemini API Key：export GEMINI_API_KEY=\"你的key\""
echo "用法：打开 Claude Code，直接说『用 claude-style-pdf 把这篇做成PDF』即可。"
