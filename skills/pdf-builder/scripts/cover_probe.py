#!/usr/bin/env python3
"""Probe an image before using it as a cover background.

It answers three questions: what crop fits the page, where is the quiet area for
type, and should the type be dark or light? It also writes a proof PNG with a
3x3 luminance grid.

    python3 cover_probe.py cover.jpg --page a4 --focus bottom-left
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageStat

PAGES = {
    "a4": (210, 297),
    "a4-landscape": (297, 210),
    "a5": (148, 210),
    "square": (210, 210),
    "letter": (216, 279),
}

FOCUS = {
    "center": (0.5, 0.5),
    "top": (0.5, 0.0),
    "bottom": (0.5, 1.0),
    "left": (0.0, 0.5),
    "right": (1.0, 0.5),
    "top-left": (0.0, 0.0),
    "top-right": (1.0, 0.0),
    "bottom-left": (0.0, 1.0),
    "bottom-right": (1.0, 1.0),
}


def crop_to(im: Image.Image, page: tuple[float, float], focus: str) -> Image.Image:
    target = page[0] / page[1]
    w, h = im.size
    if w / h > target:
        nw, nh = round(h * target), h
    else:
        nw, nh = w, round(w / target)
    fx, fy = FOCUS[focus]
    x0 = round((w - nw) * fx)
    y0 = round((h - nh) * fy)
    return im.crop((x0, y0, x0 + nw, y0 + nh))


def label_for(lum: float) -> str:
    if lum >= 0.62:
        return "dark type"
    if lum <= 0.38:
        return "light type"
    return "needs a flat panel / scrim"


def main() -> int:
    ap = argparse.ArgumentParser(description="Crop and contrast probe for cover images.")
    ap.add_argument("image")
    ap.add_argument("--page", choices=list(PAGES), default="a4")
    ap.add_argument("--focus", choices=list(FOCUS), default="center")
    ap.add_argument("--out", default=None, help="proof PNG path")
    args = ap.parse_args()

    path = Path(args.image)
    im = ImageOps.exif_transpose(Image.open(path).convert("RGB"))
    page = PAGES[args.page]
    crop = crop_to(im, page, args.focus)
    print(f"image      {im.width} × {im.height}  ({im.width / im.height:.2f})")
    print(f"page       {page[0]} × {page[1]} mm  ({page[0] / page[1]:.2f})")
    print(f"crop       {crop.width} × {crop.height} px, focus {args.focus}")

    grey = ImageOps.grayscale(crop)
    third_w, third_h = crop.width / 3, crop.height / 3
    names = [
        ["top-left", "top", "top-right"],
        ["left", "center", "right"],
        ["bottom-left", "bottom", "bottom-right"],
    ]
    print("\nzone luminance (0 dark, 1 light) and busyness")
    for row in range(3):
        for col in range(3):
            box = (round(col * third_w), round(row * third_h),
                   round((col + 1) * third_w), round((row + 1) * third_h))
            stat = ImageStat.Stat(grey.crop(box))
            lum = stat.mean[0] / 255
            busy = stat.stddev[0] / 255
            print(f"  {names[row][col]:<13} {lum:.2f}  busy {busy:.2f}  {label_for(lum)}")

    proof = crop.copy()
    proof.thumbnail((900, 1200))
    draw = ImageDraw.Draw(proof, "RGBA")
    w, h = proof.size
    for i in range(1, 3):
        draw.line((w * i / 3, 0, w * i / 3, h), fill=(255, 255, 255, 150), width=2)
        draw.line((0, h * i / 3, w, h * i / 3), fill=(255, 255, 255, 150), width=2)
    out = Path(args.out) if args.out else path.with_name(path.stem + "-proof.png")
    proof.save(out)
    print(f"\nproof      {out}")
    print("Use the quietest zone with at least 4.5:1 contrast for the text block.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
