"""列出所有已注册 block 及其字段（供 Claude 选块 / 人工核对）。

用法：
    python scripts/inspect_blocks.py            # 人类可读
    python scripts/inspect_blocks.py --json     # 机器可读
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import block_registry  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    described = block_registry.REGISTRY.describe()
    if args.json:
        print(json.dumps(described, ensure_ascii=False, indent=2))
        return 0

    print(f"已注册 {len(described)} 个 block：\n")
    for b in described:
        print(f"● {b['id']}")
        print(f"    {b['description']}")
        req = [k for k, v in b["fields"].items() if v.get("required")]
        opt = [k for k, v in b["fields"].items() if not v.get("required")]
        print(f"    必填: {', '.join(req) or '（无）'}")
        if opt:
            print(f"    可选: {', '.join(opt)}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
