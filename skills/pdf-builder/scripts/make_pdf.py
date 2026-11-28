#!/usr/bin/env python3
"""Render a practical Markdown subset to a modern-looking PDF.

Typography defaults: humanist sans (Source Sans 3, Inter, IBM Plex Sans, Fira Sans
or DejaVu Sans, whichever is installed), 1.6 line spacing, one accent colour,
generous margins. Falls back to Helvetica with a warning if no font is found.

Supported: ATX headings, paragraphs, lists (one nesting level), fenced code,
blockquotes, horizontal rules, pipe tables, images, and inline **bold**, *italic*,
`code`.

Usage:
    python3 make_pdf.py guide.md -o guide.pdf
    python3 make_pdf.py guide.md --font inter
    python3 make_pdf.py guide.md --font /path/MyFont-Regular.ttf
    python3 make_pdf.py - < guide.md > out.pdf
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4, LETTER
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (
        BaseDocTemplate,
        Frame,
        HRFlowable,
        Image as RLImage,
        PageTemplate,
        Paragraph,
        Preformatted,
        Spacer,
        Table,
        TableStyle,
    )
except ImportError:  # pragma: no cover
    sys.exit(
        "reportlab is not installed.\n"
        "  python3 -m venv .venv\n"
        "  .venv/bin/pip install -r requirements.txt"
    )

# Humanist sans-serifs in the spirit of Frutiger, all open-licensed.
FAMILIES: dict[str, tuple[str, ...]] = {
    "lato": ("Lato",),
    "source-sans": ("Source Sans 3", "SourceSans3", "SourceSansPro", "Source Sans Pro"),
    "inter": ("Inter",),
    "plex": ("IBM Plex Sans", "IBMPlexSans"),
    "fira": ("Fira Sans", "FiraSans"),
    "dejavu": ("DejaVu Sans", "DejaVuSans"),
    "noto": ("Noto Sans", "NotoSans"),
}
# Tried in order when --font is not given.
PREFERRED = ("lato", "source-sans", "inter", "plex", "fira", "noto", "dejavu")
MONO_CANDIDATES = ("JetBrains Mono", "JetBrainsMono", "IBM Plex Mono", "IBMPlexMono",
                   "Source Code Pro", "SourceCodePro", "Fira Mono", "FiraMono",
                   "DejaVu Sans Mono", "DejaVuSansMono")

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

INK = colors.HexColor("#1a1a1a")
MUTED = colors.HexColor("#5f6368")
ACCENT = colors.HexColor("#1f4e79")
RULE = colors.HexColor("#d8dce1")
CODE_BG = colors.HexColor("#f5f6f7")
TINT = colors.HexColor("#fafbfc")

MONO = "Courier"  # replaced at runtime when a mono font is found


def _norm(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


STYLE_TOKENS = ("regular", "bold", "italic", "oblique", "light", "book", "roman",
                "semibold", "medium", "black", "thin", "heavy", "condensed", "variable")


def _matches(stem: str, needle: str) -> bool:
    """True when a file stem is the family itself or the family plus a style token.

    Without this, 'DejaVu Sans Mono' matches the family 'DejaVu Sans' and a whole
    document silently renders in monospace.
    """
    name, key = _norm(stem), _norm(needle)
    if not name.startswith(key):
        return False
    rest = name[len(key):]
    return rest == "" or any(rest.startswith(token) for token in STYLE_TOKENS)


def _font_files() -> list[Path]:
    """Only TrueType-flavoured files: reportlab cannot embed .otf with CFF outlines."""
    found: list[Path] = []
    for directory in SEARCH_DIRS:
        if directory.is_dir():
            found += [p for p in directory.rglob("*.ttf")]
    return found


def _pick(candidates: list[Path], bold: bool, italic: bool) -> Path | None:
    scored: list[tuple[int, Path]] = []
    for path in candidates:
        name = _norm(path.stem)
        is_bold = "bold" in name or "semibold" in name
        is_italic = "italic" in name or "oblique" in name
        if is_bold != bold or is_italic != italic:
            continue
        score = 0
        if any(word in name for word in ("regular", "book", "roman")):
            score += 2
        if any(word in name for word in ("light", "thin", "black", "heavy", "condensed")):
            score -= 3
        if any(word in name for word in ("semibold", "demibold", "extrabold", "ultrabold")):
            score -= 1  # prefer the plain Bold face when both exist
        scored.append((score, path))
    return max(scored)[1] if scored else None


def resolve_family(spec: str) -> tuple[Path | None, Path | None, Path | None, Path | None]:
    """Return (regular, bold, italic, bold-italic) paths for a family alias or TTF."""
    files = _font_files()
    needles = FAMILIES.get(spec, (spec,))
    candidates = [p for p in files if any(_matches(p.stem, n) for n in needles)]
    if not candidates and Path(spec).suffix.lower() in {".ttf", ".otf"}:
        return Path(spec), None, None, None
    if not candidates:
        return None, None, None, None
    return tuple(_pick(candidates, b, i) for b, i in
                 ((False, False), (True, False), (False, True), (True, True)))  # type: ignore[return-value]


def register(regular: Path | None, bold: Path | None, italic: Path | None,
             bold_italic: Path | None, name: str) -> str:
    if regular is None:
        return name
    try:
        pdfmetrics.registerFont(TTFont(name, str(regular)))
        b = bold or regular
        i = italic or regular
        bi = bold_italic or b
        pdfmetrics.registerFont(TTFont(f"{name}-Bold", str(b)))
        pdfmetrics.registerFont(TTFont(f"{name}-Italic", str(i)))
        pdfmetrics.registerFont(TTFont(f"{name}-BoldItalic", str(bi)))
    except Exception as exc:  # noqa: BLE001 - unsupported outline formats, corrupt files
        print(f"warning: cannot embed {regular.name} ({exc}); using a base font.",
              file=sys.stderr)
        return {"DocBody": "Helvetica", "DocMono": "Courier"}.get(name, name)
    pdfmetrics.registerFontFamily(name, normal=name, bold=f"{name}-Bold",
                                  italic=f"{name}-Italic", boldItalic=f"{name}-BoldItalic")
    return name


def build_styles(font: str, size: float, leading: float) -> dict[str, ParagraphStyle]:
    body = dict(fontName=font, fontSize=size, leading=size * leading, textColor=INK)
    return {
        "title": ParagraphStyle("title", fontName=font, fontSize=size * 2.5,
                                leading=size * 2.9, spaceAfter=4, textColor=INK),
        "h1": ParagraphStyle("h1", fontName=font, fontSize=size * 1.95, leading=size * 2.3,
                             spaceBefore=22, spaceAfter=8, textColor=INK),
        "h2": ParagraphStyle("h2", fontName=font, fontSize=size * 1.4, leading=size * 1.75,
                             spaceBefore=18, spaceAfter=6, textColor=ACCENT),
        "h3": ParagraphStyle("h3", fontName=font, fontSize=size * 1.12, leading=size * 1.45,
                             spaceBefore=14, spaceAfter=4, textColor=INK),
        "body": ParagraphStyle("body", spaceAfter=8, **body),
        "lead": ParagraphStyle("lead", fontSize=size * 1.05, leading=size * 1.5,
                               spaceAfter=14, textColor=MUTED),
        "bullet": ParagraphStyle("bullet", leftIndent=16, bulletIndent=4,
                                 spaceAfter=5, **body),
        "bullet2": ParagraphStyle("bullet2", leftIndent=34, bulletIndent=22,
                                  spaceAfter=4, fontSize=size * 0.95,
                                  leading=size * 1.5, fontName=font, textColor=INK),
        "code": ParagraphStyle("code", fontName=MONO, fontSize=size * 0.8,
                               leading=size * 1.3, backColor=CODE_BG,
                               borderPadding=8, leftIndent=2, rightIndent=2,
                               spaceBefore=6, spaceAfter=10, textColor=INK),
        "quote": ParagraphStyle("quote", leftIndent=14, rightIndent=8, textColor=MUTED,
                                fontSize=size * 0.97, leading=size * 1.5,
                                fontName=font, spaceAfter=8),
        "table": ParagraphStyle("table", fontName=font, fontSize=size * 0.82,
                                leading=size * 1.25, textColor=INK),
        "tablehead": ParagraphStyle("tablehead", fontName=font, fontSize=size * 0.78,
                                    leading=size * 1.2, textColor=colors.white),
        "caption": ParagraphStyle("caption", fontName=font, fontSize=size * 0.78,
                                  leading=size * 1.3, textColor=MUTED,
                                  alignment=TA_CENTER, spaceBefore=2, spaceAfter=12),
    }


def inline(text: str) -> str:
    """Escape XML, then apply the small inline Markdown subset."""
    from xml.sax.saxutils import escape

    s = escape(text.strip())
    s = re.sub(r"`([^`]+)`", rf'<font face="{MONO}" size="9">\1</font>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", s)
    return s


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


def is_table_start(lines: list[str], i: int) -> bool:
    if i + 1 >= len(lines):
        return False
    head, sep = lines[i].strip(), lines[i + 1].strip()
    return head.startswith("|") and bool(re.fullmatch(r"\|[\s:\-|]+\|?", sep))


def table_flowable(rows: list[list[str]], styles: dict, width: float):
    header, *body = rows
    cols = max(len(r) for r in rows)
    data = [[Paragraph(inline(c), styles["tablehead"]) for c in header] + [""] * (cols - len(header))]
    data += [[Paragraph(inline(c), styles["table"]) for c in r] + [""] * (cols - len(r)) for r in body]
    t = Table(data, colWidths=[width / cols] * cols, repeatRows=1, hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("LINEBELOW", (0, 0), (-1, -1), 0.5, RULE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, TINT]),
            ]
        )
    )
    return t


def quote_flowable(text: str, styles: dict, width: float):
    """A pull-quote: accent rule on the left, muted italic text."""
    cell = Paragraph(f"<i>{inline(text)}</i>", styles["quote"])
    t = Table([[cell]], colWidths=[width], hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("LINEBEFORE", (0, 0), (0, -1), 2.5, ACCENT),
                ("LEFTPADDING", (0, 0), (-1, -1), 11),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    return t


def image_flowable(path: Path, alt: str, styles: dict, width: float):
    img = RLImage(str(path))
    scale = min(width / img.imageWidth, (110 * mm) / img.imageHeight, 1.0)
    img.drawWidth = img.imageWidth * scale
    img.drawHeight = img.imageHeight * scale
    img.hAlign = "CENTER"
    out = [Spacer(1, 6), img]
    if alt:
        out.append(Paragraph(inline(alt), styles["caption"]))
    else:
        out.append(Spacer(1, 10))
    return out


def parse(markdown: str, styles: dict, width: float, base_dir: Path) -> list:
    story: list = []
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            i += 1
            buf: list[str] = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            if lang:
                story.append(Paragraph(f"<i>{lang}</i>", styles["quote"]))
            story.append(Preformatted("\n".join(buf), styles["code"]))
            continue

        m = re.fullmatch(r"!\[(.*?)\]\((.+?)\)", stripped)
        if m:
            target = (base_dir / m.group(2)).expanduser()
            if target.exists():
                story += image_flowable(target, m.group(1), styles, width)
            else:
                print(f"warning: image not found: {target}", file=sys.stderr)
            i += 1
            continue

        if is_table_start(lines, i):
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not re.fullmatch(r"[\s:\-|]+", "|".join(cells)):
                    rows.append(cells)
                i += 1
            story.append(Spacer(1, 6))
            story.append(table_flowable(rows, styles, width))
            story.append(Spacer(1, 12))
            continue

        if re.fullmatch(r"(\*{3,}|-{3,}|_{3,})", stripped):
            story.append(Spacer(1, 8))
            story.append(HRFlowable(width="100%", thickness=0.6, color=RULE))
            story.append(Spacer(1, 8))
            i += 1
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            key = {1: "h1", 2: "h2", 3: "h3", 4: "h3"}[len(m.group(1))]
            story.append(Paragraph(inline(m.group(2)), styles[key]))
            i += 1
            continue

        if stripped.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            story.append(Spacer(1, 4))
            story.append(quote_flowable(" ".join(buf), styles, width))
            story.append(Spacer(1, 8))
            continue

        m = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", line)
        if m:
            indent, marker, text = len(m.group(1)), m.group(2), m.group(3)
            nested = indent >= 2
            key = "bullet2" if nested else "bullet"
            bullet = "–" if nested else ("•" if marker in "-*+" else marker)
            story.append(Paragraph(inline(text), styles[key], bulletText=bullet))
            i += 1
            continue

        buf = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt or nxt.startswith(("#", ">", "```", "|")) \
                    or re.match(r"^([-*+]|\d+\.)\s+", nxt) or nxt.startswith("!["):
                break
            buf.append(nxt)
            i += 1
        story.append(Paragraph(inline(" ".join(buf)), styles["body"]))

    return story


def main() -> int:
    global MONO
    ap = argparse.ArgumentParser(description="Render Markdown to PDF.")
    ap.add_argument("input", help="Markdown file, or - for stdin")
    ap.add_argument("-o", "--output", default=None, help="PDF path (default: input with .pdf)")
    ap.add_argument("--title", default=None)
    ap.add_argument("--author", default=None)
    ap.add_argument("--font", default=None,
                    help="family alias (lato, source-sans, inter, plex, fira, dejavu, noto) "
                         "or path to a .ttf. Default: Lato, then the rest of that list")
    ap.add_argument("--ttf", default=None, help="alias for --font <path>")
    ap.add_argument("--line-spacing", type=float, default=1.62, help="body leading (default 1.62)")
    ap.add_argument("--font-size", type=float, default=11.0)
    ap.add_argument("--margin", type=float, default=22.0, help="margin in mm (default 22)")
    ap.add_argument("--page-size", choices=["a4", "letter"], default="a4")
    ap.add_argument("--no-page-numbers", action="store_true")
    args = ap.parse_args()

    spec = args.ttf or args.font
    candidates = [spec] if spec else list(PREFERRED)
    body_font = "Helvetica"
    for candidate in candidates:
        regular, bold, italic, bold_italic = resolve_family(candidate)
        if regular is None:
            continue
        body_font = register(regular, bold, italic, bold_italic, "DocBody")
        if body_font == "Helvetica":
            continue
        if spec is None and candidate != PREFERRED[0]:
            print(f"note: no {PREFERRED[0]} found; using {regular.stem}", file=sys.stderr)
        break
    else:
        print("warning: no embeddable font found; falling back to Helvetica.\n"
              "         Install Lato (open licence) or pass --font <path.ttf>.",
              file=sys.stderr)

    mono_files = [p for p in _font_files()
                  if any(_matches(p.stem, m) for m in MONO_CANDIDATES)]
    mono_regular = _pick(mono_files, False, False)
    MONO = register(mono_regular, _pick(mono_files, True, False), None, None, "DocMono") \
        if mono_regular else "Courier"

    text = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
    meta, body = split_frontmatter(text)

    title = args.title or meta.get("title")
    author = args.author or meta.get("author")

    if args.output:
        out = Path(args.output)
    elif args.input == "-":
        out = Path("out.pdf")
    else:
        out = Path(args.input).with_suffix(".pdf")
    out.parent.mkdir(parents=True, exist_ok=True)
    base_dir = Path(args.input).resolve().parent if args.input != "-" else Path.cwd()

    pagesize = A4 if args.page_size == "a4" else LETTER
    margin = args.margin * mm
    styles = build_styles(body_font, args.font_size, args.line_spacing)
    width = pagesize[0] - 2 * margin

    def on_page(canvas, doc):
        canvas.saveState()
        if not args.no_page_numbers:
            canvas.setFont(body_font, 8)
            canvas.setFillColor(MUTED)
            label = (title or out.stem)[:80]
            canvas.drawString(margin, 13 * mm, label)
            canvas.drawRightString(pagesize[0] - margin, 13 * mm, f"{doc.page}")
        canvas.restoreState()

    doc = BaseDocTemplate(
        str(out), pagesize=pagesize, leftMargin=margin, rightMargin=margin,
        topMargin=margin, bottomMargin=margin,
        title=title or out.stem, author=author or "",
    )
    frame = Frame(margin, margin, width, pagesize[1] - 2 * margin, id="main")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=on_page)])

    story = []
    if title and not body.lstrip().startswith("# "):
        story.append(Paragraph(inline(title), styles["title"]))
        story.append(Spacer(1, 2))
        story.append(HRFlowable(width="28%", thickness=2, color=ACCENT, hAlign="LEFT"))
        story.append(Spacer(1, 8))
        if author:
            story.append(Paragraph(inline(author), styles["lead"]))
    story += parse(body, styles, width, base_dir)

    doc.build(story)
    print(f"wrote {out} ({out.stat().st_size // 1024} KiB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
