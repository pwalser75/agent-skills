#!/usr/bin/env python3
"""Render pages to PNG, optionally a single page or a crop, plus contact sheets.

    python3 preview.py specimen.pdf
    python3 preview.py specimen.pdf --page 4 --dpi 220      # one page, big
    python3 preview.py specimen.pdf --page 4 --crop 20,60,120,80 --dpi 300
    python3 preview.py specimen.pdf --out out/pdf-builder --dpi 110 --cols 3 --grey

Pages land in <out>/<stem>-pages/, sheets in <out>/<stem>-contact.png and
<out>/<stem>-contact-grey.png. The greyscale sheet is the honest test: if the
hierarchy collapses there, colour is doing too much work.

--crop takes millimetres from the top-left of the page: x,y,width,height.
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
MM = 25.4


def page_list(value: str | None, total: int) -> list[int]:
    if not value:
        return list(range(1, total + 1))
    pages: list[int] = []
    for part in value.split(","):
        if "-" in part:
            start, end = part.split("-", 1)
            pages.extend(range(int(start), int(end) + 1))
        else:
            pages.append(int(part))
    return [p for p in sorted(set(pages)) if 1 <= p <= total]


def total_pages(pdf: Path) -> int:
    result = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True)
    for line in result.stdout.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":", 1)[1].strip())
    raise RuntimeError("pdfinfo could not read the page count")


def render_pages(pdf: Path, out: Path, dpi: int, pages: list[int]) -> list[Path]:
    if not shutil.which("pdftoppm"):
        sys.exit("pdftoppm is missing (poppler-utils).")
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("page-*.png"):
        old.unlink()
    width = max(2, len(str(max(pages))))
    rendered = []
    for page in pages:
        prefix = out / f".page-{page}"
        subprocess.run(
            ["pdftoppm", "-png", "-r", str(dpi), "-f", str(page), "-l", str(page),
             str(pdf), str(prefix)],
            check=True,
            stderr=subprocess.DEVNULL,
        )
        produced = sorted(out.glob(f".page-{page}-*.png"))
        if not produced:
            continue
        target = out / f"page-{page:0{width}d}.png"
        produced[0].replace(target)
        rendered.append(target)
    return rendered


def crop_mm(path: Path, box: tuple[float, float, float, float], dpi: int) -> None:
    x, y, w, h = box
    with Image.open(path) as image:
        scale = dpi / MM
        rect = (round(x * scale), round(y * scale), round((x + w) * scale), round((y + h) * scale))
        image.crop(rect).save(path)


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
    ap = argparse.ArgumentParser(description="Build page previews for a PDF.")
    ap.add_argument("pdf")
    ap.add_argument("--out", default=None, help="output directory (default: beside the PDF)")
    ap.add_argument("--dpi", type=int, default=110)
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--page", default=None, help="pages to render, e.g. 4 or 2-4,7")
    ap.add_argument("--crop", default=None,
                    help="crop each rendered page in mm: x,y,width,height")
    ap.add_argument("--grey", action="store_true", help="also write a greyscale sheet")
    ap.add_argument("--no-sheet", action="store_true", help="pages only, no contact sheet")
    args = ap.parse_args()

    pdf = Path(args.pdf).resolve()
    if not pdf.exists():
        sys.exit(f"no such file: {pdf}")
    out = Path(args.out).resolve() if args.out else pdf.parent
    stem = pdf.stem

    pages = page_list(args.page, total_pages(pdf))
    if not pages:
        sys.exit("no pages selected")
    rendered = render_pages(pdf, out / f"{stem}-pages", args.dpi, pages)
    if not rendered:
        sys.exit("pdftoppm produced no pages")

    if args.crop:
        try:
            box = tuple(float(v) for v in args.crop.split(","))
            if len(box) != 4:
                raise ValueError
        except ValueError:
            sys.exit("--crop needs four millimetres values: x,y,width,height")
        for page in rendered:
            crop_mm(page, box, args.dpi)

    print(f"{len(rendered)} page(s)  {out / (stem + '-pages')}")
    for page in rendered:
        print(f"  {page}")
    if args.no_sheet or len(rendered) == 1:
        return 0

    colour_path = out / f"{stem}-contact.png"
    sheet(rendered, args.cols, grey=False).save(colour_path, optimize=True)
    print(f"contact   {colour_path}")
    if args.grey:
        grey_path = out / f"{stem}-contact-grey.png"
        sheet(rendered, args.cols, grey=True).save(grey_path, optimize=True)
        print(f"greyscale {grey_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
