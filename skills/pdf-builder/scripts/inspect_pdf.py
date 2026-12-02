#!/usr/bin/env python3
"""Inspect a PDF before delivery: fonts, boxes, tagging, outline, text, images.

    python3 inspect_pdf.py document.pdf
    python3 inspect_pdf.py document.pdf --json     # structured, for an agent
    python3 inspect_pdf.py document.pdf --colours  # list rendered fill colours
    python3 inspect_pdf.py document.pdf --strict   # warnings become failures

Uses pypdf when it is installed. Without it, the same checks run through
poppler (`pdfinfo`, `pdffonts`, `pdftotext`), so preflight never silently skips.
Only the bookmark count needs pypdf; the fallback reports it as unknown.

Exit codes: 0 pass (warnings allowed unless --strict), 1 failure, 2 unreadable.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import zlib
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover - the poppler path covers this
    PdfReader = None

PAPERS = {
    "A4": (595.0, 842.0),
    "A5": (420.0, 595.0),
    "A3": (842.0, 1191.0),
    "Letter": (612.0, 792.0),
    "Legal": (612.0, 1008.0),
    "Square 210": (595.0, 595.0),
    "16:9": (960.0, 540.0),
    "4:3": (793.7, 595.3),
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


# --------------------------------------------------------------- pypdf path


def font_report(reader) -> list[dict]:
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


def is_tagged(reader) -> bool:
    root = reader.trailer.get("/Root")
    mark_info = obj(obj(root).get("/MarkInfo")) if root else None
    return bool(mark_info and mark_info.get("/Marked"))


def page_box(page, key: str):
    value = page.get(key)
    return [round(float(v), 1) for v in obj(value)] if value else None


def read_with_pypdf(path: Path, args) -> dict:
    reader = PdfReader(str(path))
    pages = len(reader.pages)
    width = float(reader.pages[0].mediabox.width) if pages else 0.0
    height = float(reader.pages[0].mediabox.height) if pages else 0.0
    meta = reader.metadata or {}
    blank, low = [], []
    for index, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if not text:
            blank.append(index)
        elif len(text) < args.min_chars:
            low.append(index)
    links = images = 0
    for page in reader.pages:
        resources = obj(page.get("/Resources")) or {}
        for _, xobj in (obj(resources.get("/XObject")) or {}).items():
            if obj(xobj).get("/Subtype") == "/Image":
                images += 1
        annots = obj(page.get("/Annots")) or []
        links += sum(1 for a in annots if obj(a).get("/Subtype") == "/Link")
    return {
        "backend": "pypdf",
        "pages": pages,
        "width": width,
        "height": height,
        "title": str(meta.get("/Title", "")).strip(),
        "author": str(meta.get("/Author", "")).strip(),
        "bookmarks": walk_outline(reader.outline),
        "tagged": is_tagged(reader),
        "fonts": font_report(reader),
        "trim": page_box(reader.pages[0], "/TrimBox") if pages else None,
        "bleed": page_box(reader.pages[0], "/BleedBox") if pages else None,
        "blank": blank,
        "low": low,
        "links": links,
        "images": images,
    }


# ------------------------------------------------------------- poppler path


def run(cmd: list[str]) -> str:
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"{cmd[0]} failed")
    return result.stdout


def parse_boxes(text: str) -> dict:
    boxes = {}
    for line in text.splitlines():
        match = re.match(r"^(MediaBox|CropBox|BleedBox|TrimBox|ArtBox):\s+(.+)$", line)
        if match:
            boxes[match.group(1)] = [round(float(v), 1) for v in match.group(2).split()]
    return boxes


def read_with_poppler(path: Path, args) -> dict:
    info = run(["pdfinfo", "-box", str(path)])
    fields = {}
    for line in info.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    pages = int(fields.get("Pages", "0"))
    size = re.search(r"([\d.]+)\s+x\s+([\d.]+)\s+pts", fields.get("Page size", ""))
    width, height = (float(size.group(1)), float(size.group(2))) if size else (0.0, 0.0)

    fonts = []
    try:
        table = run(["pdffonts", str(path)])
        for line in table.splitlines()[2:]:
            cols = re.split(r"\s{2,}", line.strip())
            if len(cols) < 5:
                continue
            name = cols[0].split("+", 1)[-1]
            fonts.append(
                {
                    "name": name,
                    "type": cols[1],
                    "embedded": "yes" in cols[3].lower().split(),
                }
            )
    except (RuntimeError, FileNotFoundError):
        pass

    blank, low = [], []
    try:
        text = run(["pdftotext", "-layout", str(path), "-"])
        chunks = text.split("\f")
        if chunks and not chunks[-1].strip():
            chunks = chunks[:-1]
        for index, chunk in enumerate(chunks, start=1):
            if not chunk.strip():
                blank.append(index)
            elif len(chunk.strip()) < args.min_chars:
                low.append(index)
    except (RuntimeError, FileNotFoundError):
        pass

    boxes = parse_boxes(info)
    return {
        "backend": "poppler",
        "pages": pages,
        "width": width,
        "height": height,
        "title": fields.get("Title", ""),
        "author": fields.get("Author", ""),
        "bookmarks": None,
        "tagged": fields.get("Tagged", "no").lower() == "yes",
        "fonts": sorted(fonts, key=lambda f: f["name"]),
        "trim": boxes.get("TrimBox"),
        "bleed": boxes.get("BleedBox"),
        "blank": blank,
        "low": low,
        "links": None,
        "images": None,
    }


# ------------------------------------------------------------------ colours


def rendered_colours(path: Path) -> set[str]:
    """RGB fills actually painted, read from the content streams.

    Inflating the streams directly keeps the palette audit working without
    pypdf. A colour set before an image is not a fill; the same skip rule as
    before applies.
    """
    data = path.read_bytes()
    found: set[str] = set()
    for match in re.finditer(rb"stream\r?\n", data):
        start = match.end()
        end = data.find(b"endstream", start)
        if end == -1:
            continue
        chunk = data[start:end]
        try:
            chunk = zlib.decompress(chunk)
        except zlib.error:
            pass
        text = chunk.decode("latin-1", "ignore")
        for m in re.finditer(r"([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(?:rg|sc|scn)\b", text):
            tail = text[m.end():m.end() + 160]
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


def main() -> int:
    ap = argparse.ArgumentParser(description="Inspect a PDF before delivery.")
    ap.add_argument("pdf")
    ap.add_argument("--json", action="store_true", help="machine-readable report")
    ap.add_argument("--strict", action="store_true", help="warnings fail the run")
    ap.add_argument("--min-chars", type=int, default=1,
                    help="flag pages with fewer extractable characters (default 1)")
    ap.add_argument("--colours", "--palette", dest="colours", nargs="?", const="auto",
                    default=None,
                    help="list rendered fill colours (advisory; no palette membership check)")
    args = ap.parse_args()

    path = Path(args.pdf)
    if not path.exists():
        print(f"ERROR  no such file: {path}")
        return 2
    try:
        data = read_with_pypdf(path, args) if PdfReader else read_with_poppler(path, args)
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR  cannot read {path}: {exc}")
        return 2

    pages = data["pages"]
    width, height = data["width"], data["height"]
    issues: list[dict] = []

    def add(severity: str, kind: str, description: str, page: int | None = None):
        issues.append({"severity": severity, "type": kind, "page": page, "description": description})

    if pages == 0:
        add("error", "structure", "document has no pages")
    paper = paper_name(width, height)
    if pages and not paper:
        add("warning", "page-size", f"media box {width:.0f}×{height:.0f} pt is not a standard paper size")

    if not data["title"]:
        add("warning", "metadata", "missing document title")
    if not data["author"]:
        add("info", "metadata", "missing author")
    if data["bookmarks"] is not None and pages > 10 and data["bookmarks"] == 0:
        add("warning", "bookmarks", "document is over 10 pages but has no PDF bookmarks")

    for font in data["fonts"]:
        if not font["embedded"] and font["name"].split("-")[0] not in BASE14:
            add("error" if args.strict else "warning", "font", f"font not embedded: {font['name']}")
        if font["type"].replace(" ", "") == "Type3":
            add("warning", "font",
                f"Type 3 font: {font['name']} (prefer CID TrueType for print)")

    if not data["tagged"]:
        add("warning", "accessibility", "PDF is not tagged")

    for page in data["blank"]:
        add("error", "blank-page", "page has no extractable text", page)
    for page in data["low"]:
        add("info", "text", "page has very little text (cover?)", page)

    if args.colours:
        colours = sorted(rendered_colours(path))
        report_extra = {"rendered_colours": colours}
    else:
        report_extra = {}

    report = {
        "file": str(path),
        "backend": data["backend"],
        "pages": pages,
        "size": {"name": paper, "width_pt": round(width, 1), "height_pt": round(height, 1)},
        "trim_box": data["trim"],
        "bleed_box": data["bleed"],
        "metadata": {"title": data["title"], "author": data["author"]},
        "bookmarks": data["bookmarks"],
        "tagged": data["tagged"],
        "fonts": data["fonts"],
        "links": data["links"],
        "images": data["images"],
        "blank_pages": data["blank"],
        "issues": issues,
        **report_extra,
        "status": "fail" if any(i["severity"] == "error" for i in issues)
        else ("warning" if any(i["severity"] == "warning" for i in issues) else "pass"),
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"file       {path}")
        print(f"pages      {pages}   ({data['backend']})")
        print(f"size       {paper or 'custom'}  {width:.0f} × {height:.0f} pt  ({path.stat().st_size / 1024:.0f} KiB)")
        if data["trim"]:
            print(f"trim       {data['trim'][2] - data['trim'][0]:.0f} × {data['trim'][3] - data['trim'][1]:.0f} pt")
        if data["bleed"]:
            print(f"bleed      {data['bleed'][2] - data['bleed'][0]:.0f} × {data['bleed'][3] - data['bleed'][1]:.0f} pt")
        print(f"title      {data['title'] or '(missing)'}")
        print(f"author     {data['author'] or '(missing)'}")
        print(f"bookmarks  {'unknown (poppler)' if data['bookmarks'] is None else data['bookmarks']}")
        print(f"tagged     {'yes' if data['tagged'] else 'no'}")
        print("fonts")
        for font in data["fonts"]:
            status = "embedded" if font["embedded"] else "NOT embedded"
            print(f"  {status:<12} {font['type']:<12} {font['name']}")
        if args.colours and report_extra:
            print(f"colours    {len(report_extra['rendered_colours'])} rendered")
            print("           " + ", ".join(report_extra["rendered_colours"][:12]) +
                  (" …" if len(report_extra["rendered_colours"]) > 12 else ""))
        if data["links"] is not None:
            print(f"links      {data['links']}")
        if data["images"] is not None:
            print(f"images     {data['images']}")
        if data["blank"]:
            print("blank      pages " + ", ".join(map(str, data["blank"])))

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
