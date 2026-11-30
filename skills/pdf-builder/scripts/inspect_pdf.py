#!/usr/bin/env python3
"""Smoke-test a PDF: fonts, metadata, outline, links, images, blank pages.

Usage:
    python3 inspect_pdf.py document.pdf
    python3 inspect_pdf.py document.pdf --strict   # non-embedded fonts are errors
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    sys.exit("pypdf is not installed.\n  .venv/bin/pip install -r requirements.txt")

A4 = (595.0, 842.0)
LETTER = (612.0, 792.0)
A5 = (420.0, 595.0)
SQUARE = (595.0, 595.0)
KNOWN = (A4, (A4[1], A4[0]), LETTER, (LETTER[1], LETTER[0]), A5,
         (A5[1], A5[0]), SQUARE)
BASE14 = {
    "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-BoldOblique",
    "Times-Roman", "Times-Bold", "Times-Italic", "Times-BoldItalic",
    "Courier", "Courier-Bold", "Courier-Oblique", "Courier-BoldOblique",
    "Symbol", "ZapfDingbats",
}


def walk_outline(items) -> int:
    count = 0
    for item in items or []:
        if isinstance(item, list):
            count += walk_outline(item)
        else:
            count += 1
    return count


def font_report(reader: PdfReader):
    fonts: dict[str, dict] = {}
    for page in reader.pages:
        resources = page.get("/Resources") or {}
        resource = resources.get_object() if hasattr(resources, "get_object") else resources
        page_fonts = resource.get("/Font") or {}
        page_fonts = page_fonts.get_object() if hasattr(page_fonts, "get_object") else page_fonts
        for _, font in page_fonts.items():
            f = font.get_object() if hasattr(font, "get_object") else font
            base = str(f.get("/BaseFont", "")).lstrip("/")
            if "+" in base:
                base = base.split("+", 1)[1]
            descriptor = f.get("/FontDescriptor")
            if descriptor is None and f.get("/Subtype") == "/Type0":
                descendants = f.get("/DescendantFonts") or []
                descendants = descendants.get_object() if hasattr(descendants, "get_object") else descendants
                if descendants:
                    desc_font = descendants[0]
                    desc_font = desc_font.get_object() if hasattr(desc_font, "get_object") else desc_font
                    descriptor = desc_font.get("/FontDescriptor")
            descriptor = descriptor.get_object() if hasattr(descriptor, "get_object") else descriptor
            embedded = bool(descriptor and any(
                key in descriptor for key in ("/FontFile", "/FontFile2", "/FontFile3")
            ))
            if f.get("/Subtype") == "/Type3":
                embedded = True
            entry = fonts.setdefault(base, {"embedded": embedded, "pages": set()})
            entry["embedded"] = entry["embedded"] or embedded
            entry["pages"].add(page.page_number if hasattr(page, "page_number") else 0)
    return fonts


def main() -> int:
    ap = argparse.ArgumentParser(description="Inspect a PDF before delivery.")
    ap.add_argument("pdf", help="PDF file")
    ap.add_argument("--strict", action="store_true",
                    help="treat non-embedded fonts as errors")
    ap.add_argument("--min-chars", type=int, default=20,
                    help="flag pages with fewer extractable characters (default 20)")
    args = ap.parse_args()

    path = Path(args.pdf)
    try:
        reader = PdfReader(str(path))
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR  cannot read {path}: {exc}")
        return 2

    errors: list[str] = []
    warnings: list[str] = []

    pages = len(reader.pages)
    print(f"file       {path}")
    print(f"pages      {pages}")
    print(f"size       {path.stat().st_size / 1024:.0f} KiB")

    if pages == 0:
        errors.append("document has no pages")

    width = float(reader.pages[0].mediabox.width) if pages else 0
    height = float(reader.pages[0].mediabox.height) if pages else 0
    print(f"page size  {width:.0f} × {height:.0f} pt")
    if pages and not any(abs(width - w) < 2 and abs(height - h) < 2 for w, h in KNOWN):
        warnings.append("page size is not A4, A5 or Letter")

    meta = reader.metadata or {}
    title = str(meta.get("/Title", "")).strip()
    author = str(meta.get("/Author", "")).strip()
    print(f"title      {title or '(missing)'}")
    print(f"author     {author or '(missing)'}")
    if not title:
        warnings.append("missing document title in metadata")
    if not author:
        warnings.append("missing author in metadata")

    outline = walk_outline(reader.outline)
    print(f"bookmarks  {outline}")
    if pages > 10 and outline == 0:
        warnings.append("document is over 10 pages but has no bookmarks")

    fonts = font_report(reader)
    print("fonts")
    for name, info in sorted(fonts.items()):
        base14 = name.split("-")[0] in BASE14
        status = "embedded" if info["embedded"] else ("base-14" if base14 else "NOT embedded")
        print(f"  {status:<12} {name}")
        if not info["embedded"] and not base14:
            message = f"font not embedded: {name}"
            if args.strict:
                errors.append(message)
            else:
                warnings.append(message)

    links = 0
    images = 0
    low_pages: list[int] = []
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if len(text.strip()) < args.min_chars:
            low_pages.append(index)
        resources = page.get("/Resources") or {}
        resource = resources.get_object() if hasattr(resources, "get_object") else resources
        xobjects = resource.get("/XObject") or {}
        xobjects = xobjects.get_object() if hasattr(xobjects, "get_object") else xobjects
        for _, xobj in xobjects.items():
            obj = xobj.get_object() if hasattr(xobj, "get_object") else xobj
            if obj.get("/Subtype") == "/Image":
                images += 1
        annots = page.get("/Annots") or []
        annots = annots.get_object() if hasattr(annots, "get_object") else annots
        for annot in annots:
            a = annot.get_object() if hasattr(annot, "get_object") else annot
            if a.get("/Subtype") == "/Link":
                links += 1

    print(f"links      {links}")
    print(f"images     {images}")
    if low_pages:
        print("low text   pages " + ", ".join(map(str, low_pages)))
        warnings.append("pages with little extractable text: " + ", ".join(map(str, low_pages)))

    if errors:
        print("\nERROR")
        for message in errors:
            print(f"  {message}")
    if warnings:
        print("\nWARN")
        for message in warnings:
            print(f"  {message}")
    if not errors and not warnings:
        print("\nPASS  no issues found")
    elif not errors:
        print("\nPASS WITH WARNINGS")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
