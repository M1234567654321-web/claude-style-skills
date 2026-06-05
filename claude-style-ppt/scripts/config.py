"""配置与密钥管理。

- 用户配置目录：Windows %APPDATA%\\claude-style-ppt\\，否则 ~/.config/claude-style-ppt/
- 首次运行从 providers.example.yaml 拷贝一份
- 密钥三级优先级：环境变量 > providers.yaml 的 api_key > None（调用方负责降级/报错）
- redact()：打印前脱敏
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Any, Optional

import yaml

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "config" / "providers.example.yaml"
IMAGE_STYLE = ROOT / "config" / "image_style.yaml"


def user_config_dir() -> Path:
    appdata = os.environ.get("APPDATA")
    if appdata:
        base = Path(appdata)
    else:
        base = Path.home() / ".config"
    return base / "claude-style-ppt"


def user_cache_dir() -> Path:
    local = os.environ.get("LOCALAPPDATA")
    if local:
        base = Path(local)
    else:
        base = Path.home() / ".cache"
    return base / "claude-style-ppt"


def ensure_user_config() -> tuple[Path, bool]:
    """确保 providers.yaml 存在。返回 (路径, 是否本次新建)。"""
    cfg_dir = user_config_dir()
    cfg_dir.mkdir(parents=True, exist_ok=True)
    target = cfg_dir / "providers.yaml"
    created = False
    if not target.exists():
        shutil.copy(str(EXAMPLE), str(target))
        created = True
    return target, created


def load_providers() -> dict[str, Any]:
    target, _ = ensure_user_config()
    with open(target, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_image_style() -> dict[str, Any]:
    with open(IMAGE_STYLE, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def get_api_key(section: dict[str, Any]) -> Optional[str]:
    """按优先级取密钥：env > yaml api_key > None。"""
    env_name = section.get("api_key_env")
    if env_name and os.environ.get(env_name):
        return os.environ[env_name]
    key = section.get("api_key")
    if key:
        return key
    return None


_SECRET_KEYS = {"api_key", "GEMINI_API_KEY", "UNSPLASH_ACCESS_KEY"}


def redact(obj: Any) -> Any:
    """递归把疑似密钥替换为 ***（用于安全打印）。"""
    if isinstance(obj, dict):
        return {
            k: ("***" if k in _SECRET_KEYS and v else redact(v))
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [redact(x) for x in obj]
    return obj


def setup_hint() -> str:
    cfg = user_config_dir() / "providers.yaml"
    if os.name == "nt":
        opener = f'notepad "{cfg}"'
    else:
        opener = f'nano "{cfg}"'
    return (
        f"未检测到生图密钥。配图将使用占位图。\n"
        f"如需 AI 配图：\n"
        f"  1. 申请 Gemini 密钥: https://aistudio.google.com/apikey\n"
        f"  2. (可选) Unsplash 密钥: https://unsplash.com/developers\n"
        f"  3. 编辑配置: {opener}\n"
        f"     或设置环境变量 GEMINI_API_KEY / UNSPLASH_ACCESS_KEY"
    )
