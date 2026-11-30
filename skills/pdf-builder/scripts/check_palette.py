#!/usr/bin/env python3
"""Fail if a stylesheet or cover script uses a colour outside the palette.

The canonical palette is references/color-palette.css. White (#fff/#ffffff) is
allowed as paper. Everything else must be one of the palette tokens.

    python3 scripts/check_palette.py design-system templates examples
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PALETTE = ROOT / "references" / "color-palette.css"
WHITE = {"#ffffff", "#fff"}


def palette() -> set[str]:
    values = re.findall(r"#[0-9a-fA-F]{6}", PALETTE.read_text(encoding="utf-8"))
    return {value.lower() for value in values}


def main() -> int:
    ap = argparse.ArgumentParser(description="Check colours against the palette.")
    ap.add_argument("paths", nargs="*", default=["design-system", "templates", "examples"])
    args = ap.parse_args()

    allowed = palette() | WHITE
    violations = 0
    for raw in args.paths:
        path = Path(raw)
        if not path.exists():
            continue
        files = [path] if path.is_file() else [
            p for p in path.rglob("*") if p.suffix in {".css", ".html", ".py", ".mjs", ".js", ".json"}
        ]
        for file in files:
            if file.resolve() == PALETTE.resolve():
                continue
            text = file.read_text(encoding="utf-8", errors="ignore")
            for line_no, line in enumerate(text.splitlines(), 1):
                for value in re.findall(r"#[0-9a-fA-F]{6}\b", line):
                    if value.lower() not in allowed:
                        print(f"{file}:{line_no}: {value} is not in the palette")
                        violations += 1

    if violations:
        print(f"\nFAIL  {violations} colour(s) outside references/color-palette.css")
        return 1
    print("PASS  all colours are in references/color-palette.css (plus white paper)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
