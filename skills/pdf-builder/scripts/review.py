#!/usr/bin/env python3
"""Per-sheet review: render every page, measure it, and write one report.

    python3 review.py report.pdf --theme editorial-serif
    python3 review.py report.pdf --printer press --profile expressive

For each sheet it writes:

  - a PNG at 100 dpi (or --dpi),
  - text fill, empty space and the largest mid-page void,
  - ink coverage and edge contact measured from the pixels,
  - layout issues from lint_layout.py,
  - the contrast audit of the theme, when a theme/CSS is supplied.

In office mode (the default) it also warns above the ink budget and when
content sits within 2 mm of the edge, because office printers cannot print
there. `--printer press` disables those two checks.

The result is `<pdf>-review/report.html`, `report.json` and the page PNGs. The
HTML report is what an agent (or a person) should actually look at before
delivery. Exit 1 on craft errors; warnings are advisory.

Needs poppler (pdftoppm, pdftotext), pillow, and node for the contrast audit.
"""

from __future__ import annotations

import argparse
import html
import json
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("pillow is not installed.\n  pip install -r scripts/requirements.txt")

ROOT = Path(__file__).resolve().parent.parent
MM = 25.4


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def total_pages(pdf: Path) -> int:
    result = run(["pdfinfo", str(pdf)])
    for line in result.stdout.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":", 1)[1].strip())
    raise RuntimeError("pdfinfo could not read the page count")


def parse_budget(value: str | None) -> tuple[int, int] | None:
    """Return (min, max) from '20:25', or (0, max) from '25'."""
    if not value:
        return None
    text = value.strip()
    if ":" in text:
        low, high = text.split(":", 1)
        return int(low), int(high)
    return 0, int(text)


def parse_pages(value: str | None, total: int) -> list[int]:
    if not value:
        return list(range(1, total + 1))
    pages: list[int] = []
    for part in value.split(","):
        if "-" in part:
            a, b = part.split("-", 1)
            pages.extend(range(int(a), int(b) + 1))
        else:
            pages.append(int(part))
    return [p for p in sorted(set(pages)) if 1 <= p <= total]


def render(pdf: Path, out: Path, dpi: int, pages: list[int]) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("page-*.png"):
        old.unlink()
    rendered = []
    pad = max(2, len(str(max(pages))))
    for page in pages:
        prefix = out / f".page-{page}"
        result = run(
            ["pdftoppm", "-png", "-r", str(dpi), "-f", str(page), "-l", str(page),
             str(pdf), str(prefix)]
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "pdftoppm failed")
        produced = sorted(out.glob(f".page-{page}-*.png"))
        if produced:
            target = out / f"page-{page:0{pad}d}.png"
            produced[0].replace(target)
            rendered.append(target)
    if not rendered:
        raise RuntimeError("pdftoppm produced no pages")
    return rendered


def ink_metrics(page: Path, dpi: int) -> dict:
    with Image.open(page) as image:
        image = image.convert("L")
        width, height = image.size
        pixels = image.load()
        # The mode, not a corner: a rule or image may touch the corner.
        histogram = image.histogram()
        paper = histogram.index(max(histogram))
        ink = 0
        edge = 0
        edge_px = max(2, round(2 * dpi / MM))  # 2 mm
        for y in range(height):
            for x in range(width):
                if abs(pixels[x, y] - paper) > 18:
                    ink += 1
                    if x < edge_px or x >= width - edge_px or y < edge_px or y >= height - edge_px:
                        edge += 1
        total = width * height
        return {
            "ink_pct": round(ink / total * 100, 1),
            "edge_pct": round(edge / total * 100, 2),
            "pixels": [width, height],
        }


def layout_report(pdf: Path, profile: str, page: str | None = None) -> dict:
    cmd = [sys.executable, str(ROOT / "scripts" / "lint_layout.py"), str(pdf),
           "--json", "--profile", profile]
    if page:
        cmd.extend(["--page", page])
    result = run(cmd)
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr.strip() or "lint_layout failed")
    return json.loads(result.stdout)


def contrast_report(theme: str | None, css: str | None) -> dict:
    args = ["node", str(ROOT / "scripts" / "colors.mjs"), "--audit", str(ROOT / "design-system" / "base.css")]
    if theme:
        args.append(str(ROOT / "design-system" / "themes" / theme / "theme.css"))
    elif css:
        args.append(str(Path(css).resolve()))
    else:
        return {"available": False, "rows": [], "warnings": []}
    result = run(args)
    rows = []
    for line in result.stdout.splitlines():
        if line.startswith("pass ") or line.startswith("WARN "):
            rows.append(line)
    return {
        "available": True,
        "rows": rows,
        "warnings": [line for line in rows if line.startswith("WARN")],
        "exit": result.returncode,
    }


def page_html(metric: dict, image: str, issues: list[dict]) -> str:
    number = metric["page"]
    cards = []
    for issue in issues:
        label = "ERROR" if issue["severity"] == "error" else "WARN"
        cards.append(
            f'<li class="{issue["severity"]}">{label} · {html.escape(issue["description"])}</li>'
        )
    issues_html = f'<ul class="issues">{"".join(cards)}</ul>' if cards else '<p class="ok">No issues</p>'
    return f"""
    <article class="sheet">
      <a href="{image}"><img src="{image}" alt="Page {number}"></a>
      <div class="meta">
        <h2>Page {number}</h2>
        <table>
          <tr><th>Fill</th><td>{metric.get('fill', 0) * 100:.0f}%</td></tr>
          <tr><th>Empty bottom</th><td>{metric.get('empty_mm', 0):.1f} mm</td></tr>
          <tr><th>Largest gap</th><td>{metric.get('max_gap_mm', 0):.1f} mm</td></tr>
          <tr><th>Ink coverage</th><td>{metric.get('ink_pct', 0):.1f}%</td></tr>
          <tr><th>Edge contact</th><td>{metric.get('edge_pct', 0):.2f}%</td></tr>
        </table>
        {issues_html}
      </div>
    </article>"""


def build_html(pdf: Path, pages: list[dict], contrast: dict, profile: str, printer: str) -> str:
    errors = sum(1 for p in pages for i in p["issues"] if i["severity"] == "error")
    warnings = sum(1 for p in pages for i in p["issues"] if i["severity"] == "warning")
    contrast_rows = "".join(
        f'<li class="{("warn" if row.startswith("WARN") else "ok")}">{html.escape(row)}</li>'
        for row in contrast.get("rows", [])
    ) or "<li>Not audited (pass --theme or --css).</li>"
    sheets = "".join(
        page_html(p["metric"], p["image"], p["issues"]) for p in pages
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Per-sheet review — {html.escape(pdf.name)}</title>
<style>
  body {{ font: 10pt/1.4 system-ui, sans-serif; margin: 24px; color: #16181c; background: #f3f1ed; }}
  h1 {{ font-size: 20pt; margin: 0 0 4px; }}
  .summary {{ margin: 0 0 18px; color: #555; }}
  .sheets {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 18px; }}
  .sheet {{ background: #fff; border: 1px solid #ddd; padding: 10px; }}
  .sheet img {{ width: 100%; height: auto; display: block; border: 1px solid #eee; }}
  .meta h2 {{ font-size: 11pt; margin: 8px 0 4px; }}
  table {{ border-collapse: collapse; font-size: 8.5pt; width: 100%; }}
  th, td {{ text-align: left; padding: 2px 4px; border-bottom: 1px solid #eee; }}
  th {{ color: #666; font-weight: 500; width: 45%; }}
  .issues {{ margin: 6px 0 0; padding-left: 16px; font-size: 8.5pt; }}
  .issues .error {{ color: #a11; }}
  .issues .warning {{ color: #8a5a00; }}
  .ok {{ color: #2a6b3f; font-size: 8.5pt; }}
  .contrast {{ background: #fff; border: 1px solid #ddd; padding: 12px; margin-bottom: 18px; }}
  .contrast li.warn {{ color: #8a5a00; }}
  .contrast li.ok {{ color: #2a6b3f; }}
</style></head><body>
<h1>Per-sheet review</h1>
<p class="summary">{html.escape(pdf.name)} · {len(pages)} pages · {errors} errors · {warnings} warnings · profile {profile} · {printer} print</p>
<section class="contrast"><h2>Contrast audit</h2><ul>{contrast_rows}</ul></section>
<section class="sheets">{sheets}</section>
</body></html>"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Render and measure every sheet of a PDF.")
    ap.add_argument("pdf")
    ap.add_argument("--out", default=None, help="review directory (default: <pdf>-review)")
    ap.add_argument("--dpi", type=int, default=100)
    ap.add_argument("--profile", default="house", choices=["house", "expressive", "strict"])
    ap.add_argument("--theme", default=None, help="theme id for the contrast audit")
    ap.add_argument("--css", default=None, help="arbitrary theme CSS for the contrast audit")
    ap.add_argument("--page", default=None, help="pages to review, e.g. 4 or 2-4,7")
    ap.add_argument("--printer", choices=["office", "press"], default="office",
                    help="office (default) warns on ink and edge contact; press does not")
    ap.add_argument("--max-ink", type=float, default=20.0,
                    help="office-print ink budget per sheet, percent (default 20)")
    ap.add_argument("--budget", default=None,
                    help="page budget, e.g. 20:25 for a range or 25 for a maximum")
    args = ap.parse_args()

    pdf = Path(args.pdf).resolve()
    if not pdf.exists():
        sys.exit(f"no such file: {pdf}")
    out = Path(args.out).resolve() if args.out else pdf.with_name(f"{pdf.stem}-review")
    try:
        selected = parse_pages(args.page, total_pages(pdf))
        images = render(pdf, out, args.dpi, selected)
        lint = layout_report(pdf, args.profile, args.page)
    except (RuntimeError, json.JSONDecodeError) as exc:
        sys.exit(f"review failed: {exc}")

    metrics = {m["page"]: m for m in lint["metrics"]}
    pages = []
    for index, image in zip(selected, images):
        metric = dict(metrics.get(index, {"page": index}))
        metric.update(ink_metrics(image, args.dpi))
        issues = [i for i in lint["issues"] if i["page"] == index]
        if args.printer == "office":
            if metric["ink_pct"] > args.max_ink:
                issues.append({
                    "severity": "warning", "class": "taste", "type": "ink", "page": index,
                    "description": f"{metric['ink_pct']:.0f}% ink on the sheet "
                                   f"(office budget {args.max_ink:.0f}%)",
                })
            if metric["edge_pct"] > 0.2:
                issues.append({
                    "severity": "warning", "class": "taste", "type": "edge", "page": index,
                    "description": "content within 2 mm of the page edge; "
                                   "office printers cannot print there",
                })
        pages.append({"metric": metric, "image": image.name, "issues": issues})

    contrast = contrast_report(args.theme, args.css)
    try:
        budget = parse_budget(args.budget)
    except ValueError:
        sys.exit("invalid --budget: use MIN:MAX (e.g. 20:25) or MAX (e.g. 25)")
    budget_state = None
    if budget:
        low, high = budget
        budget_state = {
            "min": low,
            "max": high,
            "pages": len(pages),
            "within": low <= len(pages) <= high,
        }
    report = {
        "pdf": str(pdf),
        "pages": len(pages),
        "budget": budget_state,
        "profile": args.profile,
        "printer": args.printer,
        "max_ink": args.max_ink,
        "sheets": pages,
        "contrast": contrast,
        "errors": sum(1 for p in pages for i in p["issues"] if i["severity"] == "error"),
        "warnings": sum(1 for p in pages for i in p["issues"] if i["severity"] == "warning"),
    }
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (out / "report.html").write_text(build_html(pdf, pages, contrast, args.profile, args.printer), encoding="utf-8")

    print(f"review    {out / 'report.html'}")
    print(
        f"pages     {len(pages)}  errors {report['errors']}  warnings {report['warnings']}  "
        f"printer {args.printer}"
    )
    if budget_state:
        verdict = "within" if budget_state["within"] else "OUTSIDE"
        print(
            f"budget    {budget_state['pages']} pages, target "
            f"{budget_state['min']}–{budget_state['max']} — {verdict}"
        )
    for page in pages:
        m = page["metric"]
        print(
            f"  page {m['page']:>3}  fill {m.get('fill', 0) * 100:>3.0f}%  "
            f"empty {m.get('empty_mm', 0):>5.1f} mm  ink {m.get('ink_pct', 0):>4.1f}%"
        )
    if contrast.get("available"):
        warns = len(contrast.get("warnings", []))
        print(f"contrast  {'PASS' if not warns else f'{warns} warning(s)'}")
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
