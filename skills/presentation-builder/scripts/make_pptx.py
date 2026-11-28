#!/usr/bin/env python3
"""Build a modern-looking 16:9 .pptx deck from a Markdown outline.

Typography: humanist sans (Source Sans 3 by default), 1.3 line spacing, one accent
colour, generous whitespace, plain titles. Images are placed as-is; diagrams belong
in the deck as generated PNGs, not as character art.

Format:
    ---
    title: Deck title
    subtitle: Optional subtitle
    author: Optional name
    ---

    # Slide title

    - a bullet
      - a sub-bullet

    ![Alt text](diagram.png)

    > speaker note for this slide

Usage:
    python3 make_pptx.py deck.md -o deck.pptx
    python3 make_pptx.py deck.md --font inter --theme dark
    python3 make_pptx.py - < deck.md > out.pptx
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    from PIL import Image as PILImage
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches, Pt
except ImportError:  # pragma: no cover
    sys.exit(
        "python-pptx is not installed.\n"
        "  python3 -m venv .venv\n"
        "  .venv/bin/pip install -r requirements.txt"
    )

THEMES = {
    "light": {"bg": RGBColor(0xFF, 0xFF, 0xFF), "title": RGBColor(0x11, 0x11, 0x11),
              "body": RGBColor(0x2B, 0x2E, 0x33), "muted": RGBColor(0x6B, 0x70, 0x76),
              "accent": RGBColor(0x1F, 0x4E, 0x79)},
    "dark": {"bg": RGBColor(0x12, 0x15, 0x1A), "title": RGBColor(0xF5, 0xF7, 0xFA),
             "body": RGBColor(0xD6, 0xDA, 0xDF), "muted": RGBColor(0x94, 0x9B, 0xA4),
             "accent": RGBColor(0x6C, 0xB6, 0xF0)},
}

SLIDE_W, SLIDE_H = Inches(13.333), Inches(7.5)
LINE_SPACING = 1.3
BODY_FONT = "Source Sans 3"
MONO_FONT = "Consolas"


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    meta: dict[str, str] = {}
    if not text.startswith("---\n"):
        return meta, text
    end = text.find("\n---", 4)
    if end == -1:
        return meta, text
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith(("#", " ")):
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip().strip("\"'")
    return meta, text[end + 4 :].lstrip("\n")


def parse_slides(markdown: str) -> list[dict]:
    """A slide starts at '# '. Bullets, paragraphs, code, images and notes belong to it."""
    slides: list[dict] = []
    current: dict | None = None
    in_fence = False
    for raw in markdown.splitlines():
        line = raw.rstrip()
        stripped = line.strip()

        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            if current is not None:
                current["items"].append(("code", 0, line))
            continue
        if not stripped or stripped.startswith("<!--"):
            continue
        if re.fullmatch(r"-{3,}", stripped):
            continue

        m = re.match(r"^#\s+(.*)$", stripped)
        if m:
            current = {"title": m.group(1).strip(), "items": [], "notes": []}
            slides.append(current)
            continue
        if current is None:
            continue

        if stripped.startswith(">"):
            current["notes"].append(stripped[1:].strip())
            continue

        m = re.fullmatch(r"!\[(.*?)\]\((.+?)\)", stripped)
        if m:
            current["items"].append(("image", 0, m.group(2).strip()))
            if m.group(1).strip():
                current["notes"].append(f"Image: {m.group(1).strip()}")
            continue

        m = re.match(r"^#{2,6}\s+(.*)$", stripped)
        if m:
            current["items"].append(("sub", 0, m.group(1).strip()))
            continue

        if stripped.startswith("|"):
            if re.fullmatch(r"\|[\s:\-|]+\|?", stripped):
                continue
            current["items"].append(("code", 0, stripped))
            continue

        m = re.match(r"^(\s*)[-*+]\s+(.*)$", line)
        if m:
            level = 1 if len(m.group(1)) >= 2 else 0
            current["items"].append(("bullet", level, m.group(2).strip()))
            continue

        m = re.match(r"^(\s*)\d+\.\s+(.*)$", line)
        if m:
            level = 1 if len(m.group(1)) >= 2 else 0
            current["items"].append(("number", level, m.group(2).strip()))
            continue

        current["items"].append(("para", 0, stripped))
    return slides


def body_font_size(item_count: int) -> int:
    if item_count <= 4:
        return 26
    if item_count <= 6:
        return 22
    if item_count <= 8:
        return 19
    return 16


def add_textbox(slide, left, top, width, height):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    return tf


def style_run(run, size: int, color: RGBColor, bold: bool = False, font: str | None = None):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font or BODY_FONT


INLINE_RE = re.compile(r"(\*\*.+?\*\*|\*[^*]+\*|`[^`]+`)")


def add_inline(paragraph, text: str, size: int, color: RGBColor, bold: bool = False) -> None:
    """Add text to a paragraph, honouring **bold**, *italic* and `code`."""
    pos = 0
    for match in INLINE_RE.finditer(text):
        if match.start() > pos:
            run = paragraph.add_run()
            run.text = text[pos : match.start()]
            style_run(run, size, color, bold=bold)
        token = match.group(0)
        run = paragraph.add_run()
        if token.startswith("**"):
            run.text = token[2:-2]
            style_run(run, size, color, bold=True)
        elif token.startswith("`"):
            run.text = token[1:-1]
            style_run(run, size, color, bold=bold, font=MONO_FONT)
        else:
            run.text = token[1:-1]
            style_run(run, size, color, bold=bold)
            run.font.italic = True
        pos = match.end()
    if pos < len(text):
        run = paragraph.add_run()
        run.text = text[pos:]
        style_run(run, size, color, bold=bold)


def accent_rule(slide, theme: dict, top: float, width: float = 1.5):
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.95), Inches(top),
                                  Inches(width), Inches(0.055))
    rule.fill.solid()
    rule.fill.fore_color.rgb = theme["accent"]
    rule.line.fill.background()


def add_pictures(slide, paths: list[Path], left, top, width, height):
    if not paths:
        return
    cell_w = width / len(paths)
    for index, path in enumerate(paths):
        try:
            with PILImage.open(path) as img:
                px_w, px_h = img.size
        except Exception as exc:  # noqa: BLE001
            print(f"warning: cannot read image {path}: {exc}", file=sys.stderr)
            continue
        scale = min(cell_w / px_w, height / px_h)
        draw_w, draw_h = px_w * scale, px_h * scale
        x = left + index * cell_w + (cell_w - draw_w) / 2
        y = top + (height - draw_h) / 2
        slide.shapes.add_picture(str(path), int(x), int(y), int(draw_w), int(draw_h))


def build_title_slide(prs, meta: dict, theme: dict):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = theme["bg"]

    tf = add_textbox(slide, Inches(1.1), Inches(2.2), Inches(11.1), Inches(1.9))
    run = tf.paragraphs[0].add_run()
    run.text = meta.get("title", "Untitled")
    style_run(run, 46, theme["title"], bold=True)

    accent_rule(slide, theme, 4.35, 2.2)

    subtitle = meta.get("subtitle")
    if subtitle:
        tf2 = add_textbox(slide, Inches(1.1), Inches(4.6), Inches(11.1), Inches(0.9))
        run = tf2.paragraphs[0].add_run()
        run.text = subtitle
        style_run(run, 24, theme["muted"])

    author = meta.get("author")
    if author:
        tf3 = add_textbox(slide, Inches(1.1), Inches(6.4), Inches(11.1), Inches(0.6))
        run = tf3.paragraphs[0].add_run()
        run.text = author
        style_run(run, 14, theme["muted"])


def build_content_slide(prs, spec: dict, theme: dict, number: int):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = theme["bg"]

    tf = add_textbox(slide, Inches(0.95), Inches(0.6), Inches(11.4), Inches(1.05))
    run = tf.paragraphs[0].add_run()
    run.text = spec["title"]
    style_run(run, 34, theme["title"], bold=True)
    accent_rule(slide, theme, 1.62)

    items = spec["items"]
    text_items = [it for it in items if it[0] != "image"]
    image_paths = [Path(it[2]) for it in items if it[0] == "image"]

    if text_items:
        size = body_font_size(len(text_items))
        height = 2.05 if image_paths else 4.75
        box = add_textbox(slide, Inches(0.95), Inches(2.0), Inches(11.4), Inches(height))
        first = True
        for kind, level, text in text_items:
            p = box.paragraphs[0] if first else box.add_paragraph()
            first = False
            p.level = level
            p.space_after = Pt(size * 0.45)
            p.line_spacing = LINE_SPACING

            if kind in ("bullet", "number"):
                prefix = "•  " if level == 0 else "–  "
                pre = p.add_run()
                pre.text = prefix
                style_run(pre, size if level == 0 else size - 2, theme["body"])
                add_inline(p, text, size if level == 0 else size - 2, theme["body"])
            elif kind == "sub":
                add_inline(p, text, min(size + 2, 26), theme["accent"], bold=True)
            elif kind == "code":
                run = p.add_run()
                run.text = text
                style_run(run, max(10, size - 8), theme["body"], font=MONO_FONT)
            else:
                add_inline(p, text, size, theme["body"])

    if image_paths:
        top = 4.2 if text_items else 2.0
        height = 2.75 if text_items else 4.7
        add_pictures(slide, image_paths, Inches(0.95), Inches(top), Inches(11.4), Inches(height))

    if spec["notes"]:
        slide.notes_slide.notes_text_frame.text = "\n".join(spec["notes"])

    footer = add_textbox(slide, Inches(11.9), Inches(6.85), Inches(0.8), Inches(0.35))
    p = footer.paragraphs[0]
    p.alignment = 2  # right
    run = p.add_run()
    run.text = str(number)
    style_run(run, 11, theme["muted"])


def main() -> int:
    global BODY_FONT
    ap = argparse.ArgumentParser(description="Build a .pptx deck from Markdown.")
    ap.add_argument("input", help="Markdown file, or - for stdin")
    ap.add_argument("-o", "--output", default=None, help="PPTX path")
    ap.add_argument("--theme", choices=sorted(THEMES), default="light")
    ap.add_argument("--font", default="Source Sans 3",
                    help="font family name stored in the file (default: Source Sans 3)")
    ap.add_argument("--author", default=None)
    args = ap.parse_args()

    BODY_FONT = args.font

    text = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
    meta, body = split_frontmatter(text)
    if args.author:
        meta["author"] = args.author
    if not meta.get("title"):
        meta["title"] = Path(args.input).stem if args.input != "-" else "Untitled"

    base_dir = Path(args.input).resolve().parent if args.input != "-" else Path.cwd()
    slides = parse_slides(body)
    if not slides:
        print("error: no slides found; a slide starts with '# '", file=sys.stderr)
        return 2

    theme = THEMES[args.theme]
    prs = Presentation()
    prs.slide_width, prs.slide_height = SLIDE_W, SLIDE_H

    build_title_slide(prs, meta, theme)
    for number, spec in enumerate(slides, start=2):
        for kind, _, value in spec["items"]:
            if kind == "image":
                target = (base_dir / value).expanduser()
                if not target.exists():
                    print(f"warning: image not found: {target}", file=sys.stderr)
        build_content_slide(prs, spec, theme, number)

    out = Path(args.output) if args.output else (
        Path("out.pptx") if args.input == "-" else Path(args.input).with_suffix(".pptx")
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out)
    print(f"wrote {out} ({len(prs.slides)} slides, {out.stat().st_size // 1024} KiB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
