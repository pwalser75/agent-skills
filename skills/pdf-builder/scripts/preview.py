#!/usr/bin/env python3
"""Render every page to PNG and build a contact sheet, colour and greyscale.

    python3 preview.py specimen.pdf
    python3 preview.py specimen.pdf --out out/pdf-builder --dpi 110 --cols 3

Pages land in <out>/<stem>-pages/, sheets in <out>/<stem>-contact.png and
<out>/<stem>-contact-grey.png. The greyscale sheet is the honest test: if the
hierarchy collapses there, colour is doing too much work.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    sys.exit("pillow is not installed.\n  pip install -r scripts/requirements.txt")

GAP = 18
BG = (222, 222, 222)
THUMB_WIDTH = 420


def render_pages(pdf: Path, out: Path, dpi: int) -> list[Path]:
    if not shutil.which("pdftoppm"):
        sys.exit("pdftoppm is missing (poppler-utils).")
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("page-*.png"):
        old.unlink()
    subprocess.run(
        ["pdftoppm", "-png", "-r", str(dpi), str(pdf), str(out / "page")],
        check=True,
        stderr=subprocess.DEVNULL,
    )
    return sorted(out.glob("page-*.png"))


def sheet(pages: list[Path], cols: int, grey: bool) -> Image.Image:
    thumbs = []
    for page in pages:
        im = Image.open(page).convert("RGB")
        if grey:
            im = im.convert("L").convert("RGB")
        w = THUMB_WIDTH
        h = round(im.height * w / im.width)
        thumbs.append(im.resize((w, h), Image.LANCZOS))

    rows = (len(thumbs) + cols - 1) // cols
    cell_w = max(t.width for t in thumbs)
    cell_h = max(t.height for t in thumbs)
    canvas = Image.new("RGB", (cols * cell_w + (cols + 1) * GAP, rows * cell_h + (rows + 1) * GAP), BG)
    draw = ImageDraw.Draw(canvas)
    for index, thumb in enumerate(thumbs):
        x = GAP + (index % cols) * (cell_w + GAP)
        y = GAP + (index // cols) * (cell_h + GAP)
        canvas.paste(thumb, (x, y))
        draw.rectangle([x - 1, y - 1, x + thumb.width, y + thumb.height], outline=(150, 150, 150))
    return canvas


def main() -> int:
    ap = argparse.ArgumentParser(description="Build contact sheets for a PDF.")
    ap.add_argument("pdf")
    ap.add_argument("--out", default=None, help="output directory (default: beside the PDF)")
    ap.add_argument("--dpi", type=int, default=110)
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--grey", action="store_true", help="also write a greyscale sheet")
    args = ap.parse_args()

    pdf = Path(args.pdf).resolve()
    if not pdf.exists():
        sys.exit(f"no such file: {pdf}")
    out = Path(args.out).resolve() if args.out else pdf.parent
    stem = pdf.stem

    pages = render_pages(pdf, out / f"{stem}-pages", args.dpi)
    if not pages:
        sys.exit("pdftoppm produced no pages")

    colour = sheet(pages, args.cols, grey=False)
    colour_path = out / f"{stem}-contact.png"
    colour.save(colour_path, optimize=True)
    print(f"{len(pages)} pages  {out / (stem + '-pages')}")
    print(f"contact   {colour_path}")

    if args.grey:
        grey_path = out / f"{stem}-contact-grey.png"
        sheet(pages, args.cols, grey=True).save(grey_path, optimize=True)
        print(f"greyscale {grey_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
