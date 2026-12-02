#!/usr/bin/env python3
"""Advisory colour audit: what colours are hard-coded, and do the pairs pass?

Colour is chosen from the art direction, not from a fixed palette. This script
does not reject a colour. It reports:

  - how many colours each stylesheet hard-codes (hex is less portable than a
    token, but it is a warning, not a failure);
  - the contrast of the semantic pairs in every theme, via colors.mjs.

    python3 scripts/check_colors.py
    python3 scripts/check_colors.py --strict      # warnings fail
    python3 scripts/check_colors.py --no-contrast # source scan only

Exit codes: 0 pass (warnings allowed), 1 with --strict, 2 unreadable.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLORS_CSS = ROOT / "references" / "colors.css"
HEX = re.compile(r"#[0-9a-fA-F]{3,6}\b")


def scan(paths: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for raw in paths:
        path = Path(raw)
        if not path.exists():
            continue
        files = [path] if path.is_file() else [
            p for p in path.rglob("*")
            if p.suffix in {".css", ".html"} and p.resolve() != COLORS_CSS.resolve()
        ]
        for file in files:
            found = HEX.findall(file.read_text(encoding="utf-8", errors="ignore"))
            if found:
                counts[str(file)] = len(found)
    return counts


def contrast_reports() -> list[tuple[str, str, bool]]:
    base = ROOT / "design-system" / "base.css"
    reports = []
    for theme in sorted((ROOT / "design-system" / "themes").glob("*/theme.css")):
        result = subprocess.run(
            ["node", str(ROOT / "scripts" / "colors.mjs"), "--audit", str(base), str(theme)],
            capture_output=True,
            text=True,
        )
        reports.append((theme.parent.name, result.stdout + result.stderr, result.returncode == 0))
    return reports


def main() -> int:
    ap = argparse.ArgumentParser(description="Advisory colour audit.")
    ap.add_argument("paths", nargs="*", default=["design-system", "templates"],
                    help="stylesheets or directories to scan (default: design-system templates)")
    ap.add_argument("--strict", action="store_true", help="warnings fail the run")
    ap.add_argument("--contrast", action="store_true", default=True,
                    help="also audit theme contrast (default: on)")
    ap.add_argument("--no-contrast", dest="contrast", action="store_false")
    args = ap.parse_args()

    if not COLORS_CSS.exists():
        print(f"missing {COLORS_CSS}")
        return 2

    counts = scan(args.paths)
    warnings = 0
    print("hard-coded colours (advisory — tokens and oklch() are preferred)")
    if not counts:
        print("  none")
    for file, number in sorted(counts.items()):
        print(f"  {number:>3}  {file}")
        warnings += number

    if args.contrast:
        print("\ncontrast of semantic pairs, by theme")
        for name, output, ok in contrast_reports():
            print(f"\n{name}")
            for line in output.strip().splitlines():
                print(f"  {line}")
            if not ok:
                warnings += 1

    if warnings:
        print(f"\nWARN  {warnings} advisory finding(s); colour is a design decision, not a gate")
    else:
        print("\nPASS  no advisory colour findings")
    return 1 if warnings and args.strict else 0


if __name__ == "__main__":
    raise SystemExit(main())
