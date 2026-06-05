# Claude 暖纸风 Skills 一键安装脚本 (Windows)
# 双击 "一键安装-双击我.bat" 即可运行本脚本。

$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$skillsDir = Join-Path $env:USERPROFILE ".claude\skills"

function Info($m){ Write-Host "[*] $m" -ForegroundColor Cyan }
function Ok($m){   Write-Host "[OK] $m" -ForegroundColor Green }
function Warn($m){ Write-Host "[!] $m" -ForegroundColor Yellow }
function Err($m){  Write-Host "[X] $m" -ForegroundColor Red }

# ---------- 1. 找 Python ----------
Info "检测 Python ..."
$py = $null
foreach ($c in @("python","py")) {
    $cmd = Get-Command $c -ErrorAction SilentlyContinue
    if ($cmd) {
        try {
            $v = & $c --version 2>&1
            if ($v -match "Python 3") { $py = $c; break }
        } catch {}
    }
}

if (-not $py) {
    Warn "没找到 Python。尝试用 winget 自动安装 ..."
    $wg = Get-Command winget -ErrorAction SilentlyContinue
    if ($wg) {
        try {
            winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
            $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
            foreach ($c in @("python","py")) {
                $cmd = Get-Command $c -ErrorAction SilentlyContinue
                if ($cmd) { $py = $c; break }
            }
        } catch { Warn "winget 安装失败: $_" }
    }
}

if (-not $py) {
    Err "仍未检测到 Python。请先去 https://www.python.org/downloads/ 安装 Python 3.9+（安装时勾选 Add to PATH），然后重新双击本安装包。"
    return
}
Ok "Python 可用: $(& $py --version 2>&1)"

# ---------- 2. 复制技能文件夹 ----------
Info "复制技能到 $skillsDir ..."
New-Item -ItemType Directory -Force $skillsDir | Out-Null
foreach ($name in @("claude-style-pdf","claude-style-ppt")) {
    $src = Join-Path $here $name
    $dst = Join-Path $skillsDir $name
    if (-not (Test-Path $src)) { Warn "源缺失，跳过: $name"; continue }
    if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
    Copy-Item $src $dst -Recurse
    Ok "已放置: $name"
}

# ---------- 3. 装 Python 依赖 ----------
Info "升级 pip ..."
& $py -m pip install --upgrade pip --quiet

Info "安装 claude-style-pdf 依赖 ..."
& $py -m pip install -r (Join-Path $skillsDir "claude-style-pdf\requirements.txt")
Info "安装 Chromium 内核（约 100-150MB，稍等）..."
& $py -m playwright install chromium
Ok "PDF 技能依赖完成"

Info "安装 claude-style-ppt 依赖 ..."
& $py -m pip install -r (Join-Path $skillsDir "claude-style-ppt\requirements.txt")
Ok "PPT 技能依赖完成"

# ---------- 4. 自检 ----------
Info "运行 PDF 自检 ..."
try {
    $sample = Join-Path $skillsDir "claude-style-pdf\examples\sample.md"
    $out = Join-Path $env:TEMP "claude-pdf-selftest.pdf"
    & $py (Join-Path $skillsDir "claude-style-pdf\scripts\build_pdf.py") $sample --output $out -v | Out-Null
    if (Test-Path $out) { Ok "PDF 自检通过 -> $out"; Remove-Item $out -ErrorAction SilentlyContinue }
    else { Warn "PDF 自检未生成文件，请手动检查" }
} catch { Warn "PDF 自检出错: $_" }

# ---------- 完成 ----------
Write-Host ""
Ok "全部完成！两个技能已装到 $skillsDir"
Write-Host ""
Warn "可选：PPT 的 AI 配图需要 Gemini API Key。如需真实配图，设置环境变量后再用："
Write-Host '       setx GEMINI_API_KEY "你的key"' -ForegroundColor DarkGray
Write-Host ""
Write-Host "用法：打开 Claude Code，直接说『用 claude-style-pdf 把这篇做成PDF』即可。" -ForegroundColor White
