#!/usr/bin/env python3
"""Inspect a PDF before delivery: fonts, boxes, tagging, outline, text, images.

    python3 inspect_pdf.py document.pdf
    python3 inspect_pdf.py document.pdf --json     # structured, for an agent
    python3 inspect_pdf.py document.pdf --palette  # fill colours vs the palette
    python3 inspect_pdf.py document.pdf --strict   # warnings become failures

Exit codes: 0 pass (warnings allowed unless --strict), 1 failure, 2 unreadable.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    sys.exit("pypdf is not installed.\n  pip install -r scripts/requirements.txt")

PAPERS = {
    "A4": (595.0, 842.0),
    "A5": (420.0, 595.0),
    "Letter": (612.0, 792.0),
    "Square 210": (595.0, 595.0),
}
BASE14 = {
    "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-BoldOblique",
    "Times-Roman", "Times-Bold", "Times-Italic", "Times-BoldItalic",
    "Courier", "Courier-Bold", "Courier-Oblique", "Courier-BoldOblique",
    "Symbol", "ZapfDingbats",
}


def obj(value):
    return value.get_object() if hasattr(value, "get_object") else value


def paper_name(width: float, height: float) -> str | None:
    for name, (w, h) in PAPERS.items():
        if (abs(width - w) < 2 and abs(height - h) < 2) or (abs(width - h) < 2 and abs(height - w) < 2):
            return name
    return None


def walk_outline(items) -> int:
    count = 0
    for item in items or []:
        count += walk_outline(item) if isinstance(item, list) else 1
    return count


def font_report(reader: PdfReader) -> list[dict]:
    found: dict[tuple[str, str], dict] = {}
    for page in reader.pages:
        resources = obj(page.get("/Resources")) or {}
        for _, font in (obj(resources.get("/Font")) or {}).items():
            f = obj(font)
            subtype = str(f.get("/Subtype", "")).lstrip("/")
            base = str(f.get("/BaseFont", "")).lstrip("/")
            if "+" in base:
                base = base.split("+", 1)[1]
            descriptor = obj(f.get("/FontDescriptor"))
            if descriptor is None and subtype == "Type0":
                descendants = obj(f.get("/DescendantFonts")) or []
                if descendants:
                    descriptor = obj(obj(descendants[0]).get("/FontDescriptor"))
            embedded = bool(descriptor and any(
                key in descriptor for key in ("/FontFile", "/FontFile2", "/FontFile3")
            ))
            entry = found.setdefault(
                (base, subtype),
                {"name": base, "type": subtype, "embedded": embedded},
            )
            entry["embedded"] = entry["embedded"] or embedded
    return sorted(found.values(), key=lambda f: f["name"])


def is_tagged(reader: PdfReader) -> bool:
    root = reader.trailer.get("/Root")
    mark_info = obj(obj(root).get("/MarkInfo")) if root else None
    return bool(mark_info and mark_info.get("/Marked"))


def page_box(page, key: str):
    value = page.get(key)
    return [round(float(v), 1) for v in obj(value)] if value else None


def rendered_colours(reader: PdfReader) -> set[str]:
    """Non-stroking RGB fills actually painted in the PDF."""
    import re
    found: set[str] = set()
    for page in reader.pages:
        contents = page.get_contents()
        if contents is None:
            continue
        try:
            data = contents.get_data().decode("latin-1")
        except Exception:  # noqa: BLE001
            continue
        for m in re.finditer(r"([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(?:rg|sc|scn)\b", data):
            # Chromium sets a colour before painting a transparency group or an
            # image; that value never reaches paper. Skip it.
            tail = data[m.end():m.end() + 160]
            if re.match(
                r"\s*(?:/[A-Z]\d+\s+gs\s*)?"
                r"(?:EMC\s*)?"
                r"(?:/Figure\s*<</MCID\s*\d+\s*>>BDC\s*)?"
                r"/[A-Z]\d+\s+Do\b",
                tail,
            ):
                continue
            rgb = tuple(round(float(m.group(i)) * 255) for i in (1, 2, 3))
            if 0 <= min(rgb) and max(rgb) <= 255:
                found.add("#%02x%02x%02x" % rgb)
    return found


def palette_hexes(path: Path) -> set[str]:
    import re
    return {h.lower() for h in re.findall(r"#[0-9a-fA-F]{6}", path.read_text(encoding="utf-8"))}


def main() -> int:
    ap = argparse.ArgumentParser(description="Inspect a PDF before delivery.")
    ap.add_argument("pdf")
    ap.add_argument("--json", action="store_true", help="machine-readable report")
    ap.add_argument("--strict", action="store_true", help="warnings fail the run")
    ap.add_argument("--min-chars", type=int, default=1,
                    help="flag pages with fewer extractable characters (default 1)")
    ap.add_argument("--palette", nargs="?", const="auto", default=None,
                    help="verify rendered fill colours against references/color-palette.css")
    args = ap.parse_args()

    path = Path(args.pdf)
    try:
        reader = PdfReader(str(path))
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR  cannot read {path}: {exc}")
        return 2

    pages = len(reader.pages)
    issues: list[dict] = []

    def add(severity: str, kind: str, description: str, page: int | None = None):
        issues.append({"severity": severity, "type": kind, "page": page, "description": description})

    if pages == 0:
        add("error", "structure", "document has no pages")

    width = float(reader.pages[0].mediabox.width) if pages else 0.0
    height = float(reader.pages[0].mediabox.height) if pages else 0.0
    paper = paper_name(width, height)
    if pages and not paper:
        add("warning", "page-size", f"media box {width:.0f}×{height:.0f} pt is not a standard paper size")

    meta = reader.metadata or {}
    title = str(meta.get("/Title", "")).strip()
    author = str(meta.get("/Author", "")).strip()
    if not title:
        add("warning", "metadata", "missing document title")
    if not author:
        add("info", "metadata", "missing author")

    outline = walk_outline(reader.outline)
    if pages > 10 and outline == 0:
        add("warning", "bookmarks", "document is over 10 pages but has no PDF bookmarks")

    fonts = font_report(reader)
    for font in fonts:
        if not font["embedded"] and font["name"].split("-")[0] not in BASE14:
            add("error" if args.strict else "warning", "font", f"font not embedded: {font['name']}")
        if font["type"] == "Type3":
            add("warning", "font",
                f"Type 3 font: {font['name']} (prefer CID TrueType for print)")

    tagged = is_tagged(reader)
    if not tagged:
        add("warning", "accessibility", "PDF is not tagged")

    trim = page_box(reader.pages[0], "/TrimBox") if pages else None
    bleed = page_box(reader.pages[0], "/BleedBox") if pages else None

    links = images = 0
    blank: list[int] = []
    low: list[int] = []
    for index, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if not text:
            blank.append(index)
        elif len(text) < args.min_chars:
            low.append(index)
        resources = obj(page.get("/Resources")) or {}
        for _, xobj in (obj(resources.get("/XObject")) or {}).items():
            if obj(xobj).get("/Subtype") == "/Image":
                images += 1
        annots = obj(page.get("/Annots")) or []
        links += sum(1 for a in annots if obj(a).get("/Subtype") == "/Link")

    for page in blank:
        add("error", "blank-page", "page has no extractable text", page)
    for page in low:
        add("info", "text", "page has very little text (cover?)", page)

    if args.palette:
        palette_path = Path(__file__).resolve().parent.parent / "references" / "color-palette.css"
        if args.palette not in (None, "auto"):
            palette_path = Path(args.palette)
        colours = rendered_colours(reader)
        stray = sorted(c for c in colours if c not in palette_hexes(palette_path) | {"#ffffff"})
        for colour in stray:
            add("warning", "palette", f"rendered colour {colour} is not in {palette_path.name}")
        report_extra = {"rendered_colours": sorted(colours), "stray_colours": stray}
    else:
        report_extra = {}

    report = {
        "file": str(path),
        "pages": pages,
        "size": {"name": paper, "width_pt": round(width, 1), "height_pt": round(height, 1)},
        "trim_box": trim,
        "bleed_box": bleed,
        "metadata": {"title": title, "author": author},
        "bookmarks": outline,
        "tagged": tagged,
        "fonts": fonts,
        "links": links,
        "images": images,
        "blank_pages": blank,
        "issues": issues,
        **report_extra,
        "status": "fail" if any(i["severity"] == "error" for i in issues)
        else ("warning" if any(i["severity"] == "warning" for i in issues) else "pass"),
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"file       {path}")
        print(f"pages      {pages}")
        print(f"size       {paper or 'custom'}  {width:.0f} × {height:.0f} pt  ({path.stat().st_size / 1024:.0f} KiB)")
        if trim:
            print(f"trim       {trim[2] - trim[0]:.0f} × {trim[3] - trim[1]:.0f} pt")
        if bleed:
            print(f"bleed      {bleed[2] - bleed[0]:.0f} × {bleed[3] - bleed[1]:.0f} pt")
        print(f"title      {title or '(missing)'}")
        print(f"author     {author or '(missing)'}")
        print(f"bookmarks  {outline}")
        print(f"tagged     {'yes' if tagged else 'no'}")
        print("fonts")
        for font in fonts:
            status = "embedded" if font["embedded"] else "NOT embedded"
            print(f"  {status:<12} {font['type']:<12} {font['name']}")
        if args.palette and report_extra:
            print(f"colours    {len(report_extra['rendered_colours'])} rendered, "
                  f"{len(report_extra['stray_colours'])} outside the palette")
        print(f"links      {links}")
        print(f"images     {images}")
        if blank:
            print("blank      pages " + ", ".join(map(str, blank)))

        errors = [i for i in issues if i["severity"] == "error"]
        warnings = [i for i in issues if i["severity"] == "warning"]
        for severity, group in (("ERROR", errors), ("WARN", warnings)):
            if group:
                print(f"\n{severity}")
                for issue in group:
                    where = f" (page {issue['page']})" if issue["page"] else ""
                    print(f"  {issue['description']}{where}")
        if not errors and not warnings:
            print("\nPASS  no issues found")

    if args.strict:
        return 1 if any(i["severity"] in ("error", "warning") for i in issues) else 0
    return 1 if any(i["severity"] == "error" for i in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
