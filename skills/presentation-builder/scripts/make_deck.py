#!/usr/bin/env python3
"""Build a modern 16:9 deck from a Markdown outline, as .pptx or as .pdf.

One input format, two outputs: an editable PowerPoint file, or a PDF of the same
slides for sending and printing. Typography: Lato by default (Source Sans 3 and
others as fallback for PDF), 1.3 line spacing, one accent colour, plain titles.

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

    > speaker note (pptx only)

Usage:
    python3 make_deck.py deck.md -o deck.pptx
    python3 make_deck.py deck.md -o deck.pdf
    python3 make_deck.py deck.md --format pdf
    python3 make_deck.py - < deck.md > out.pptx
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

THEMES = {
    "light": {"bg": "#ffffff", "title": "#111111", "body": "#2b2e33",
              "muted": "#6b7076", "accent": "#1f4e79"},
    "dark": {"bg": "#12151a", "title": "#f5f7fa", "body": "#d6dadf",
             "muted": "#949ba4", "accent": "#6cb6f0"},
}

FAMILIES: dict[str, tuple[str, ...]] = {
    "lato": ("Lato",),
    "source-sans": ("Source Sans 3", "SourceSans3", "SourceSansPro", "Source Sans Pro"),
    "inter": ("Inter",),
    "plex": ("IBM Plex Sans", "IBMPlexSans"),
    "fira": ("Fira Sans", "FiraSans"),
    "noto": ("Noto Sans", "NotoSans"),
    "dejavu": ("DejaVu Sans", "DejaVuSans"),
}
PREFERRED = ("lato", "source-sans", "inter", "plex", "fira", "noto", "dejavu")
MONO_CANDIDATES = ("JetBrains Mono", "JetBrainsMono", "IBM Plex Mono", "IBMPlexMono",
                   "Source Code Pro", "SourceCodePro", "Fira Mono", "FiraMono",
                   "DejaVu Sans Mono", "DejaVuSansMono", "Lato Mono", "Inconsolata")

SEARCH_DIRS = (
    Path(__file__).resolve().parent.parent / "assets" / "fonts",
    Path.home() / ".local" / "share" / "fonts",
    Path.home() / ".fonts",
    Path("/usr/share/fonts"),
    Path("/usr/local/share/fonts"),
    Path("/Library/Fonts"),
    Path("/System/Library/Fonts"),
    Path("C:/Windows/Fonts"),
)

SLIDE_W_IN, SLIDE_H_IN = 13.333, 7.5
PAGE_W, PAGE_H = SLIDE_W_IN * 72, SLIDE_H_IN * 72   # 960 x 540 pt
LINE_SPACING = 1.3

DECK_FONT = "Lato"
MONO_FONT = "Consolas"        # pptx
MONO_FONT_PDF = "Courier"     # pdf, replaced when a mono face is found


# ---------------------------------------------------------------- fonts ----

def _norm(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


STYLE_TOKENS = ("regular", "bold", "italic", "oblique", "light", "book", "roman",
                "semibold", "medium", "black", "thin", "heavy", "condensed", "variable")


def _matches(stem: str, needle: str) -> bool:
    """Family match with a style-token boundary, so 'Lato Mono' is not 'Lato'."""
    name, key = _norm(stem), _norm(needle)
    if not name.startswith(key):
        return False
    rest = name[len(key):]
    return rest == "" or any(rest.startswith(token) for token in STYLE_TOKENS)


def _font_files() -> list[Path]:
    found: list[Path] = []
    for directory in SEARCH_DIRS:
        if directory.is_dir():
            found += list(directory.rglob("*.ttf"))
    return found


def _pick(candidates: list[Path], bold: bool, italic: bool) -> Path | None:
    scored: list[tuple[int, Path]] = []
    for path in candidates:
        name = _norm(path.stem)
        is_bold = "bold" in name or "semibold" in name
        is_italic = "italic" in name or "oblique" in name
        if is_bold != bold or is_italic != italic:
            continue
        score = 2 if any(w in name for w in ("regular", "book", "roman")) else 0
        if any(w in name for w in ("light", "thin", "black", "heavy", "condensed")):
            score -= 3
        if "semibold" in name or "demibold" in name or "extrabold" in name or "ultrabold" in name:
            score -= 1  # prefer the plain Bold face when both exist
        scored.append((score, path))
    return max(scored)[1] if scored else None


def find_family(spec: str) -> tuple[Path | None, Path | None, Path | None, Path | None]:
    files = _font_files()
    needles = FAMILIES.get(spec, (spec,))
    candidates = [p for p in files if any(_matches(p.stem, n) for n in needles)]
    if not candidates and Path(spec).suffix.lower() == ".ttf":
        return Path(spec), None, None, None
    if not candidates:
        return None, None, None, None
    return (_pick(candidates, False, False), _pick(candidates, True, False),
            _pick(candidates, False, True), _pick(candidates, True, True))


def register_pdf_font(spec: str | None) -> str:
    """Resolve a family to a registered reportlab font, or Helvetica."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    specs = [spec] if spec else list(PREFERRED)
    for candidate in specs:
        regular, bold, italic, bold_italic = find_family(candidate)
        if regular is None:
            continue
        try:
            b, i = bold or regular, italic or regular
            bi = bold_italic or b
            pdfmetrics.registerFont(TTFont("DeckBody", str(regular)))
            pdfmetrics.registerFont(TTFont("DeckBody-Bold", str(b)))
            pdfmetrics.registerFont(TTFont("DeckBody-Italic", str(i)))
            pdfmetrics.registerFont(TTFont("DeckBody-BoldItalic", str(bi)))
            pdfmetrics.registerFontFamily("DeckBody", normal="DeckBody", bold="DeckBody-Bold",
                                          italic="DeckBody-Italic", boldItalic="DeckBody-BoldItalic")
        except Exception as exc:  # noqa: BLE001 - CFF outlines, corrupt files
            print(f"warning: cannot embed {regular.name} ({exc})", file=sys.stderr)
            continue
        if candidate != (spec or PREFERRED[0]):
            print(f"note: no {spec or PREFERRED[0]} found; using {regular.stem}", file=sys.stderr)
        return "DeckBody"
    print("warning: no embeddable font found; falling back to Helvetica.", file=sys.stderr)
    return "Helvetica"


def register_pdf_mono() -> str:
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    files = [p for p in _font_files() if any(_matches(p.stem, m) for m in MONO_CANDIDATES)]
    regular = _pick(files, False, False)
    if regular is None:
        return "Courier"
    try:
        pdfmetrics.registerFont(TTFont("DeckMono", str(regular)))
    except Exception:  # noqa: BLE001
        return "Courier"
    return "DeckMono"


# ----------------------------------------------------------- markdown ----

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
            current["items"].append(("bullet", 1 if len(m.group(1)) >= 2 else 0, m.group(2).strip()))
            continue

        m = re.match(r"^(\s*)(\d+\.)\s+(.*)$", line)
        if m:
            current["items"].append(
                ("number", 1 if len(m.group(1)) >= 2 else 0, f"{m.group(2)} {m.group(3).strip()}"))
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


INLINE_RE = re.compile(r"(\*\*.+?\*\*|\*[^*]+\*|`[^`]+`)")


# --------------------------------------------------------------- pptx ----

def build_pptx(slides: list[dict], meta: dict, theme: dict, out: Path, font: str) -> int:
    try:
        from PIL import Image as PILImage
        from pptx import Presentation
        from pptx.dml.color import RGBColor
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.enum.text import PP_ALIGN
        from pptx.util import Inches, Pt
    except ImportError:
        sys.exit("python-pptx is not installed.\n"
                 "  python3 -m venv .venv\n"
                 "  .venv/bin/pip install -r requirements.txt")

    def rgb(value: str):
        return RGBColor.from_string(value.lstrip("#"))

    def style_run(run, size: int, color: str, bold: bool = False, mono: bool = False):
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = rgb(color)
        run.font.name = "Consolas" if mono else font

    def add_inline(paragraph, text: str, size: int, color: str, bold: bool = False):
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
                style_run(run, size, color, bold=bold, mono=True)
            else:
                run.text = token[1:-1]
                style_run(run, size, color, bold=bold)
                run.font.italic = True
            pos = match.end()
        if pos < len(text):
            run = paragraph.add_run()
            run.text = text[pos:]
            style_run(run, size, color, bold=bold)

    def textbox(slide, left, top, width, height):
        tf = slide.shapes.add_textbox(left, top, width, height).text_frame
        tf.word_wrap = True
        return tf

    def rule(slide, top: float, width_in: float = 1.5):
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.95), Inches(top),
                                       Inches(width_in), Inches(0.055))
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(theme["accent"])
        shape.line.fill.background()

    def pictures(slide, paths: list[Path], left, top, width, height):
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

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(SLIDE_W_IN), Inches(SLIDE_H_IN)

    # title slide
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(theme["bg"])
    tf = textbox(slide, Inches(1.1), Inches(2.2), Inches(11.1), Inches(1.9))
    run = tf.paragraphs[0].add_run()
    run.text = meta.get("title", "Untitled")
    style_run(run, 46, theme["title"], bold=True)
    rule(slide, 4.35, 2.2)
    if meta.get("subtitle"):
        tf = textbox(slide, Inches(1.1), Inches(4.6), Inches(11.1), Inches(0.9))
        run = tf.paragraphs[0].add_run()
        run.text = meta["subtitle"]
        style_run(run, 24, theme["muted"])
    if meta.get("author"):
        tf = textbox(slide, Inches(1.1), Inches(6.4), Inches(11.1), Inches(0.6))
        run = tf.paragraphs[0].add_run()
        run.text = meta["author"]
        style_run(run, 14, theme["muted"])

    for number, spec in enumerate(slides, start=2):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = rgb(theme["bg"])
        tf = textbox(slide, Inches(0.95), Inches(0.6), Inches(11.4), Inches(1.05))
        run = tf.paragraphs[0].add_run()
        run.text = spec["title"]
        style_run(run, 34, theme["title"], bold=True)
        rule(slide, 1.62)

        text_items = [it for it in spec["items"] if it[0] != "image"]
        image_paths = [Path(it[2]) for it in spec["items"] if it[0] == "image"]

        if text_items:
            size = body_font_size(len(text_items))
            box = textbox(slide, Inches(0.95), Inches(2.0), Inches(11.4),
                          Inches(2.05 if image_paths else 4.75))
            first = True
            for kind, level, text in text_items:
                p = box.paragraphs[0] if first else box.add_paragraph()
                first = False
                p.level = level
                p.space_after = Pt(size * 0.45)
                p.line_spacing = LINE_SPACING
                if kind == "bullet":
                    pre = p.add_run()
                    pre.text = "•  " if level == 0 else "–  "
                    style_run(pre, size if level == 0 else size - 2, theme["body"])
                    add_inline(p, text, size if level == 0 else size - 2, theme["body"])
                elif kind == "number":
                    add_inline(p, text, size if level == 0 else size - 2, theme["body"])
                elif kind == "sub":
                    add_inline(p, text, min(size + 2, 26), theme["accent"], bold=True)
                elif kind == "code":
                    run = p.add_run()
                    run.text = text
                    style_run(run, max(10, size - 8), theme["body"], mono=True)
                else:
                    add_inline(p, text, size, theme["body"])

        if image_paths:
            pictures(slide, image_paths, Inches(0.95),
                     Inches(4.2 if text_items else 2.0), Inches(11.4),
                     Inches(2.75 if text_items else 4.7))

        if spec["notes"]:
            slide.notes_slide.notes_text_frame.text = "\n".join(spec["notes"])

        footer = textbox(slide, Inches(11.9), Inches(6.85), Inches(0.8), Inches(0.35))
        p = footer.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT
        run = p.add_run()
        run.text = str(number)
        style_run(run, 11, theme["muted"])

    prs.save(out)
    return len(prs.slides)


# ---------------------------------------------------------------- pdf ----

def build_pdf(slides: list[dict], meta: dict, theme: dict, out: Path, font_spec: str | None) -> int:
    try:
        from reportlab.lib import colors
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.utils import ImageReader
        from reportlab.pdfgen import canvas
        from reportlab.platypus import Paragraph
        from xml.sax.saxutils import escape
    except ImportError:
        sys.exit("reportlab is not installed.\n"
                 "  python3 -m venv .venv\n"
                 "  .venv/bin/pip install -r requirements.txt")

    global MONO_FONT_PDF
    body_font = register_pdf_font(font_spec)
    MONO_FONT_PDF = register_pdf_mono()

    ink = colors.HexColor(theme["body"])
    title_ink = colors.HexColor(theme["title"])
    muted = colors.HexColor(theme["muted"])
    accent = colors.HexColor(theme["accent"])
    bg = colors.HexColor(theme["bg"])

    def inline(text: str) -> str:
        s = escape(text.strip())
        s = re.sub(r"`([^`]+)`", rf'<font face="{MONO_FONT_PDF}">\1</font>', s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", s)
        return s

    def style(size: float, color, *, bold=False, leading=LINE_SPACING, indent=0,
              bullet=None, space_after=0):
        return ParagraphStyle(
            "s", fontName=body_font, fontSize=size, leading=size * leading,
            textColor=color, leftIndent=indent, bulletIndent=max(0, indent - 10),
            spaceAfter=space_after, allowWidows=1, allowOrphans=1,
        )

    c = canvas.Canvas(str(out), pagesize=(PAGE_W, PAGE_H))
    left, right = 68, 68
    width = PAGE_W - left - right

    # --- title slide
    c.setFillColor(bg)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)

    p = Paragraph(f"<b>{inline(meta.get('title', 'Untitled'))}</b>", style(46, title_ink))
    _, h = p.wrap(width, 200)
    p.drawOn(c, left, PAGE_H - 190 - h)
    c.setStrokeColor(accent)
    c.setLineWidth(4)
    c.line(left, PAGE_H - 210 - h - 18, left + 158, PAGE_H - 210 - h - 18)

    y = PAGE_H - 340
    if meta.get("subtitle"):
        p = Paragraph(inline(meta["subtitle"]), style(24, muted))
        _, h = p.wrap(width, 120)
        p.drawOn(c, left, y - h)
        y -= h + 10
    if meta.get("author"):
        p = Paragraph(inline(meta["author"]), style(14, muted))
        _, h = p.wrap(width, 60)
        p.drawOn(c, left, 80)
    c.showPage()

    # --- content slides
    for number, spec in enumerate(slides, start=2):
        c.setFillColor(bg)
        c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)

        p = Paragraph(f"<b>{inline(spec['title'])}</b>", style(34, title_ink))
        _, h = p.wrap(width, 120)
        p.drawOn(c, left, PAGE_H - 70 - h)
        c.setStrokeColor(accent)
        c.setLineWidth(3)
        c.line(left, PAGE_H - 84 - h, left + 108, PAGE_H - 84 - h)

        text_items = [it for it in spec["items"] if it[0] != "image"]
        image_paths = [Path(it[2]) for it in spec["items"] if it[0] == "image"]

        y = PAGE_H - 120 - h
        bottom = 250 if image_paths and text_items else 58
        if text_items:
            size = body_font_size(len(text_items))
            for kind, level, text in text_items:
                if kind == "bullet":
                    st = style(size, ink, indent=26 + level * 20, space_after=size * 0.5)
                    st.bulletIndent = 4 + level * 20
                    st.bulletFontName = body_font
                    st.bulletFontSize = size
                    para = Paragraph(inline(text), st, bulletText="•" if level == 0 else "–")
                elif kind == "number":
                    st = style(size, ink, indent=26 + level * 20, space_after=size * 0.5)
                    st.firstLineIndent = -22
                    para = Paragraph(inline(text), st)
                elif kind == "sub":
                    para = Paragraph(inline(text), style(size + 2, accent, bold=True))
                elif kind == "code":
                    para = Paragraph(
                        f'<font face="{MONO_FONT_PDF}">{escape(text)}</font>',
                        style(max(10, size - 8), ink, leading=1.2))
                else:
                    para = Paragraph(inline(text), style(size, ink))
                _, ph = para.wrap(width, 400)
                if y - ph < bottom:
                    print("warning: slide overflows, text clipped; shorten it or split the slide",
                          file=sys.stderr)
                    break
                para.drawOn(c, left, y - ph)
                y -= ph + size * 0.35

        if image_paths:
            top = y - 16 if text_items else PAGE_H - 150
            box_h = 150 if text_items else 330
            cell_w = width / len(image_paths)
            for index, path in enumerate(image_paths):
                try:
                    img = ImageReader(str(path))
                    iw, ih = img.getSize()
                    scale = min(cell_w / iw, box_h / ih)
                    dw, dh = iw * scale, ih * scale
                    x = left + index * cell_w + (cell_w - dw) / 2
                    c.drawImage(img, x, top - dh, dw, dh, mask="auto")
                except Exception as exc:  # noqa: BLE001
                    print(f"warning: cannot place image {path}: {exc}", file=sys.stderr)

        c.setFont(body_font, 9)
        c.setFillColor(muted)
        c.drawRightString(PAGE_W - right, 28, str(number))
        c.showPage()

    c.save()
    return len(slides) + 1


# --------------------------------------------------------------- main ----

def main() -> int:
    ap = argparse.ArgumentParser(description="Build a deck as .pptx or .pdf.")
    ap.add_argument("input", help="Markdown file, or - for stdin")
    ap.add_argument("-o", "--output", default=None, help="output path (.pptx or .pdf)")
    ap.add_argument("--format", choices=["auto", "pptx", "pdf"], default="auto",
                    help="output format; auto infers from the -o extension")
    ap.add_argument("--theme", choices=sorted(THEMES), default="light")
    ap.add_argument("--font", default=None,
                    help="font family (default: Lato, then Source Sans 3, Inter, "
                         "IBM Plex Sans, Fira Sans, Noto Sans, DejaVu Sans)")
    ap.add_argument("--author", default=None)
    args = ap.parse_args()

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
    for spec in slides:
        for kind, _, value in spec["items"]:
            if kind == "image" and not (base_dir / value).expanduser().exists():
                print(f"warning: image not found: {base_dir / value}", file=sys.stderr)

    if args.output:
        out = Path(args.output)
    elif args.input == "-":
        out = Path("out.pptx")
    else:
        out = Path(args.input).with_suffix(".pptx")

    fmt = args.format
    if fmt == "auto":
        fmt = "pdf" if out.suffix.lower() == ".pdf" else "pptx"
    if fmt == "pdf" and out.suffix.lower() != ".pdf":
        out = out.with_suffix(".pdf")
    elif fmt == "pptx" and out.suffix.lower() != ".pptx":
        out = out.with_suffix(".pptx")

    out.parent.mkdir(parents=True, exist_ok=True)
    theme = THEMES[args.theme]

    if fmt == "pptx":
        font = args.font or DECK_FONT
        count = build_pptx(slides, meta, theme, out, font)
        print(f"wrote {out} ({count} slides, {out.stat().st_size // 1024} KiB, pptx)")
    else:
        count = build_pdf(slides, meta, theme, out, args.font)
        print(f"wrote {out} ({count} pages, {out.stat().st_size // 1024} KiB, pdf)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
