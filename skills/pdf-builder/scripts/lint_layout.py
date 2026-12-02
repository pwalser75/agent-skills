#!/usr/bin/env python3
"""Layout lint: emptiness, widows, overflow and stranded headings.

    python3 lint_layout.py document.pdf
    python3 lint_layout.py document.pdf --json --strict
    python3 lint_layout.py document.pdf --page 4 --headings

Uses poppler's `pdftotext -bbox-layout` for word boxes, so it needs no Python
packages. It looks at the shape of the page, not the words:

  empty     a page whose text stops well above the bottom margin
  widow     a block whose last line carries a single word
  overflow  a word that falls outside the page box (clipped in print)
  heading   a large line stranded in the bottom fifth of a page

Exit codes: 0 pass, 1 warnings with --strict or any overflow, 2 unreadable.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

NS = "{http://www.w3.org/1999/xhtml}"
MM = 72 / 25.4
PROFILES = {
    "house": {"gap": 35.0, "empty": 28.0, "headings": False},
    "expressive": {"gap": 70.0, "empty": 80.0, "headings": False},
    "strict": {"gap": 25.0, "empty": 15.0, "headings": True},
}


def text_boxes(pdf: Path) -> list[dict]:
    with tempfile.NamedTemporaryFile(suffix=".xml", delete=False) as handle:
        out = Path(handle.name)
    try:
        result = subprocess.run(
            ["pdftotext", "-bbox-layout", str(pdf), str(out)],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "pdftotext failed")
        root = ET.parse(out).getroot()
    finally:
        out.unlink(missing_ok=True)

    pages = []
    for page in root.iter(f"{NS}page"):
        width = float(page.get("width"))
        height = float(page.get("height"))
        blocks = []
        for block in page.iter(f"{NS}block"):
            lines = []
            for line in block.iter(f"{NS}line"):
                words = [
                    {
                        "text": (word.text or ""),
                        "x0": float(word.get("xMin")),
                        "y0": float(word.get("yMin")),
                        "x1": float(word.get("xMax")),
                        "y1": float(word.get("yMax")),
                    }
                    for word in line.iter(f"{NS}word")
                ]
                if words:
                    lines.append(
                        {
                            "words": words,
                            "text": " ".join(w["text"] for w in words),
                            "x0": float(line.get("xMin")),
                            "y0": float(line.get("yMin")),
                            "x1": float(line.get("xMax")),
                            "y1": float(line.get("yMax")),
                        }
                    )
            if lines:
                blocks.append(lines)
        pages.append({"width": width, "height": height, "blocks": blocks})
    return pages


def body_size(pages: list[dict]) -> float:
    heights = [line["y1"] - line["y0"] for page in pages for block in page["blocks"] for line in block]
    return statistics.median(heights) if heights else 9.0


def analyse(pdf: Path, args) -> dict:
    pages = text_boxes(pdf)
    if not pages:
        raise RuntimeError("no pages")
    size = body_size(pages)
    footer_zone = args.footer_zone * MM

    def is_furniture(line: dict, height: float) -> bool:
        if line["y0"] >= height - footer_zone:
            return True
        # A bare folio can sit just above the reserved footer zone.
        if len(line["words"]) == 1 and line["y0"] >= height * 0.9:
            token = re.sub(r"[^0-9ivxlcdm]", "", line["text"].lower())
            if token and token == line["text"].strip().lower():
                return True
        return False

    issues: list[dict] = []
    metrics: list[dict] = []
    wanted = set(args.page or [])

    def add(severity: str, kind: str, page: int, description: str, klass: str = "taste"):
        if wanted and page not in wanted:
            return
        if kind in args.ignore:
            return
        issues.append(
            {"severity": severity, "class": klass, "type": kind, "page": page, "description": description}
        )

    for number, page in enumerate(pages, start=1):
        if wanted and number not in wanted:
            continue
        width, height = page["width"], page["height"]
        lines = [line for block in page["blocks"] for line in block]
        content = [line for line in lines if not is_furniture(line, height)]
        if not content:
            metrics.append({"page": number, "empty_mm": round(height / MM, 1), "fill": 0.0})
            continue

        top = min(line["y0"] for line in content)
        bottom = max(line["y1"] for line in content)
        empty_mm = (height - footer_zone - bottom) / MM
        fill = (bottom - top) / (height - footer_zone)
        ordered = sorted(content, key=lambda line: line["y0"])
        max_gap = 0.0
        gap_after = ""
        for previous, following in zip(ordered, ordered[1:]):
            gap = (following["y0"] - previous["y1"]) / MM
            if gap > max_gap:
                max_gap, gap_after = gap, previous["text"][:40]
        metrics.append(
            {
                "page": number,
                "fill": round(fill, 3),
                "empty_mm": round(empty_mm, 1),
                "max_gap_mm": round(max_gap, 1),
                "text_top_mm": round(top / MM, 1),
                "text_bottom_mm": round(bottom / MM, 1),
            }
        )

        # A mid-page void is the failure the bottom-gap test misses: content
        # resumes below, but the page has a hole in it.
        if (
            number not in (1, len(pages))
            and number not in args.allow_empty
            and max_gap > args.gap
        ):
            add("warning", "gap", number, f"{max_gap:.0f} mm gap after “{gap_after}”", "taste")

        # Emptiness. Page 1 is a cover or masthead; the last page is allowed to
        # end early. Everything between should use its page.
        if (
            number not in (1, len(pages))
            and number not in args.allow_empty
            and empty_mm > args.empty_zone * 25.4
        ):
            add(
                "warning",
                "empty",
                number,
                f"{empty_mm:.0f} mm empty at the bottom "
                f"({empty_mm / (height / MM) * 100:.0f}% of the page)",
                "taste",
            )

        # A word outside the page box is clipped, not merely close to the edge.
        for line in lines:
            for word in line["words"]:
                if word["x1"] > width + 1 or word["x0"] < -1 or word["y1"] > height + 1:
                    add(
                        "error",
                        "overflow",
                        number,
                        f"text outside the page box: “{word['text'][:40]}”",
                        "craft",
                    )
                    break

        # Single-word last lines. A one-word line that ends a block is a widow;
        # a one-word heading is filtered by the size test.
        for block in page["blocks"]:
            if len(block) < 2:
                continue
            block_width = max(line["x1"] for line in block) - min(line["x0"] for line in block)
            if block_width < width * 0.5:
                continue  # a table cell or a label column, not a prose paragraph
            last = block[-1]
            if len(last["words"]) != 1:
                continue
            if is_furniture(last, height):
                continue
            if (last["y1"] - last["y0"]) > size * 1.3:
                continue
            add("warning", "widow", number, f"single-word last line: “{last['text']}”", "taste")

        # A heading that has fallen to the foot of the page. Word boxes carry no
        # weight or semantic role, so this is best effort: it is off by default
        # and reported as info, because a display statement and a stranded
        # heading look the same to poppler.
        if args.headings:
            for line in content:
                if line["y0"] < height * 0.8:
                    continue
                if (line["y1"] - line["y0"]) < size * 1.35:
                    continue
                if not (3 <= len(line["words"]) <= 12):
                    continue
                add("info", "heading", number, f"large line near the foot: “{line['text'][:60]}”", "taste")

    return {
        "file": str(pdf),
        "pages": len(pages),
        "body_size_pt": round(size, 1),
        "metrics": metrics,
        "issues": issues,
        "status": "fail"
        if any(i["severity"] == "error" for i in issues)
        else ("warning" if any(i["severity"] == "warning" for i in issues) else "pass"),
    }


def parse_pages(value: str | None) -> list[int] | None:
    if not value:
        return None
    pages: list[int] = []
    for part in value.split(","):
        if "-" in part:
            start, end = part.split("-", 1)
            pages.extend(range(int(start), int(end) + 1))
        else:
            pages.append(int(part))
    return sorted(set(pages))


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint the layout of a PDF.")
    ap.add_argument("pdf")
    ap.add_argument("--json", action="store_true", help="machine-readable report")
    ap.add_argument("--strict", action="store_true", help="warnings fail the run")
    ap.add_argument("--page", type=str, default=None, help="pages to check, e.g. 2-4,7")
    ap.add_argument("--profile", choices=sorted(PROFILES), default="house",
                    help="threshold profile: house (default), expressive or strict")
    ap.add_argument("--empty-zone", type=float, default=None,
                    help="override: flag more than this many mm of empty bottom")
    ap.add_argument("--gap", type=float, default=None,
                    help="override: flag a vertical void wider than this many mm")
    ap.add_argument("--headings", action="store_true",
                    help="also report large lines near the page foot (best effort, info only)")
    ap.add_argument("--craft-only", action="store_true",
                    help="report only craft issues (overflow), not taste issues")
    ap.add_argument("--ignore", type=str, default="",
                    help="comma-separated issue types to ignore: empty,gap,widow,heading,overflow")
    ap.add_argument("--source", default=None,
                    help="source HTML/Markdown; reads lint:ignore and lint:allow-empty comments")
    ap.add_argument("--footer-zone", type=float, default=0.8,
                    help="bottom zone treated as folio/footer, in inches (default 0.8)")
    ap.add_argument("--allow-empty", type=int, nargs="*", default=[],
                    help="pages that may end early")
    args = ap.parse_args()
    profile = PROFILES[args.profile]
    args.gap = profile["gap"] if args.gap is None else args.gap
    args.empty_zone = profile["empty"] / 25.4 if args.empty_zone is None else args.empty_zone
    args.headings = args.headings or profile["headings"]
    args.ignore = {t.strip() for t in args.ignore.split(",") if t.strip()}
    if args.source:
        text = Path(args.source).read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"lint:\s*ignore\s+([a-z, ]+)", text)
        if m:
            args.ignore |= {t.strip() for t in m.group(1).split(",") if t.strip()}
        m = re.search(r"lint:\s*allow-empty\s+([\d, -]+)", text)
        if m:
            for part in m.group(1).split(","):
                part = part.strip()
                if "-" in part:
                    a, b = part.split("-", 1)
                    args.allow_empty.extend(range(int(a), int(b) + 1))
                elif part:
                    args.allow_empty.append(int(part))
    if args.craft_only:
        args.ignore |= {"empty", "gap", "widow", "heading"}

    pdf = Path(args.pdf)
    if not pdf.exists():
        print(f"no such file: {pdf}")
        return 2
    args.page = parse_pages(args.page)
    try:
        report = analyse(pdf, args)
    except (RuntimeError, ET.ParseError, FileNotFoundError) as exc:
        print(f"ERROR  {exc}")
        return 2

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"file    {pdf}")
        print(f"pages   {report['pages']}   body {report['body_size_pt']} pt   profile {args.profile}")
        print("page    fill    empty    max gap")
        for metric in report["metrics"]:
            print(
                f"{metric['page']:>4}   {metric.get('fill', 0) * 100:>4.0f}%   "
                f"{metric.get('empty_mm', 0):>5.1f} mm  {metric.get('max_gap_mm', 0):>4.1f} mm"
            )
        for issue in report["issues"]:
            label = {"error": "ERROR", "warning": "WARN"}.get(issue["severity"], "INFO")
            print(f"\n{label}  page {issue['page']}: {issue['description']}")
        if not report["issues"]:
            print("\nPASS  no layout issues found")

    if args.strict:
        return 1 if any(i["severity"] in ("error", "warning") for i in report["issues"]) else 0
    return 1 if any(i["class"] == "craft" for i in report["issues"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
