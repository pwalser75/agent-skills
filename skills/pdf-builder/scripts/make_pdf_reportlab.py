#!/usr/bin/env python3
"""Render a Markdown document to a professional, print-ready PDF.

Design system (the short version):
  * Source Sans 3, a humanist sans in the spirit of Frutiger (bundled, OFL)
  * 11 pt body on 1.62 leading, left aligned
  * A4, generous margins, ~80 characters per line
  * One accent colour, hairline rules, no decoration
  * A typographic cover, optional contents, running heads and bookmarks

Supported Markdown: ATX headings, paragraphs, lists (two nesting levels),
fenced code, blockquotes, horizontal rules, pipe tables, images, links and
inline **bold**, *italic*, `code`.

Usage:
    python3 make_pdf.py report.md -o report.pdf --preset report
    python3 make_pdf.py brief.md --preset brief
    python3 make_pdf.py - < report.md > report.pdf
    python3 make_pdf.py report.md --font hind --accent navy
"""

from __future__ import annotations

import argparse
import html
import math
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

try:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    from reportlab.lib.pagesizes import A4, LETTER
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (
        BaseDocTemplate,
        Flowable,
        Frame,
        HRFlowable,
        Image as RLImage,
        KeepTogether,
        NextPageTemplate,
        PageBreak,
        PageTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
    )
    from reportlab.platypus.tableofcontents import TableOfContents
except ImportError:  # pragma: no cover
    sys.exit(
        "reportlab is not installed.\n"
        "  python3 -m venv .venv\n"
        "  .venv/bin/pip install -r requirements.txt"
    )

# --------------------------------------------------------------------------
# Design tokens
# --------------------------------------------------------------------------

INK = colors.HexColor("#171A1C")       # near-black, slight cool cast
SOFT = colors.HexColor("#3F464B")      # secondary text
MUTED = colors.HexColor("#6C7378")     # captions, page furniture
RULE = colors.HexColor("#DCE0E3")      # hairlines
TINT = colors.HexColor("#F4F5F5")      # code blocks
WHITE = colors.white

ACCENTS = {
    "petrol": "#1C4E5C",
    "navy": "#1F3A5F",
    "forest": "#2A5140",
    "burgundy": "#5A2A33",
    "graphite": "#343B40",
    "ochre": "#7A5A1E",
}

PAGE_SIZES = {"a4": A4, "letter": LETTER}

# Humanist sans-serifs in the spirit of Frutiger, all open-licensed.
FAMILIES: dict[str, tuple[str, ...]] = {
    "source-sans": ("Source Sans 3", "SourceSans3", "SourceSansPro", "Source Sans Pro"),
    "hind": ("Hind",),
    "fira": ("Fira Sans", "FiraSans"),
    "pt-sans": ("PT Sans", "PTSans"),
    "istok": ("Istok Web", "IstokWeb"),
    "lato": ("Lato",),
    "open-sans": ("Open Sans", "OpenSans"),
    "inter": ("Inter",),
    "plex": ("IBM Plex Sans", "IBMPlexSans"),
    "noto": ("Noto Sans", "NotoSans"),
    "dejavu": ("DejaVu Sans", "DejaVuSans"),
}
PREFERRED = ("source-sans", "hind", "fira", "pt-sans", "istok", "lato",
             "open-sans", "inter", "plex", "noto", "dejavu")

MONO_CANDIDATES = ("Source Code Pro", "SourceCodePro", "JetBrains Mono",
                   "JetBrainsMono", "IBM Plex Mono", "IBMPlexMono",
                   "Fira Mono", "FiraMono", "DejaVu Sans Mono", "DejaVuSansMono")

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "fonts"
SEARCH_DIRS = (
    ASSETS,
    Path.home() / ".local" / "share" / "fonts",
    Path.home() / ".fonts",
    Path("/usr/share/fonts"),
    Path("/usr/local/share/fonts"),
    Path("/Library/Fonts"),
    Path("/System/Library/Fonts"),
    Path("C:/Windows/Fonts"),
)

STYLE_TOKENS = (
    "regular", "bold", "italic", "oblique", "light", "book", "roman", "it",
    "semibold", "medium", "black", "thin", "heavy", "condensed", "variable",
    "rg", "bd",
)

PRESETS = {
    "auto": {},
    "brief": dict(cover=False, toc=False, breaks=False, margin=30.0, size=11.0,
                  leading=1.60),
    "report": dict(cover=True, toc=True, breaks=True, margin=30.0, size=11.0,
                   leading=1.62),
    "handbook": dict(cover=True, toc=True, breaks=True, margin=32.0, size=11.0,
                     leading=1.62),
    "onepager": dict(cover=False, toc=False, breaks=False, margin=22.0, size=10.5,
                     leading=1.48),
}

# --------------------------------------------------------------------------
# Font discovery
# --------------------------------------------------------------------------


def _norm(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def _matches(stem: str, needle: str) -> bool:
    """True when a file stem is the family itself or family plus a style token."""
    name, key = _norm(stem), _norm(needle)
    if not name.startswith(key):
        return False
    rest = name[len(key):]
    return rest == "" or any(rest.startswith(token) for token in STYLE_TOKENS)


def _font_files() -> list[Path]:
    """Only TrueType outlines: reportlab cannot embed .otf with CFF outlines."""
    found: list[Path] = []
    for directory in SEARCH_DIRS:
        if directory.is_dir():
            found += [p for p in directory.rglob("*.ttf")]
    return found


def _pick(candidates: list[Path], bold: bool, italic: bool,
          semibold: bool = False) -> Path | None:
    scored: list[tuple[int, Path]] = []
    for path in candidates:
        name = _norm(path.stem)
        is_semibold = "semibold" in name or "demibold" in name
        is_bold = ("bold" in name) and not is_semibold
        is_italic = "italic" in name or "oblique" in name or name.endswith("it")
        if bold and not semibold:
            if is_semibold or not is_bold:
                continue
        elif semibold:
            if not is_semibold:
                continue
        elif is_bold or is_semibold:
            continue
        if is_italic != italic:
            continue
        score = 0
        if any(word in name for word in ("regular", "book", "roman")):
            score += 2
        if any(word in name for word in ("light", "thin", "black", "heavy", "condensed")):
            score -= 3
        scored.append((score, path))
    return max(scored)[1] if scored else None


@dataclass
class FontSet:
    regular: Path | None
    bold: Path | None
    italic: Path | None
    bold_italic: Path | None
    semibold: Path | None
    semibold_italic: Path | None
    name: str = "DocBody"
    stem: str = "Helvetica"


def resolve_family(spec: str) -> FontSet:
    if Path(spec).suffix.lower() in {".ttf", ".otf"}:
        path = Path(spec).expanduser()
        if not path.exists():
            return FontSet(None, None, None, None, None, None)
        return FontSet(path, None, None, None, None, None, stem=path.stem)

    files = _font_files()
    needles = FAMILIES.get(spec, (spec,))
    candidates = [p for p in files if any(_matches(p.stem, n) for n in needles)]
    if not candidates:
        return FontSet(None, None, None, None, None, None)
    return FontSet(
        _pick(candidates, False, False),
        _pick(candidates, True, False),
        _pick(candidates, False, True),
        _pick(candidates, True, True),
        _pick(candidates, False, False, semibold=True),
        _pick(candidates, False, True, semibold=True),
        stem=candidates[0].stem,
    )


def register(font: FontSet) -> str:
    if font.regular is None:
        return "Helvetica"
    name = font.name
    try:
        regular = font.regular
        bold = font.bold or regular
        italic = font.italic or regular
        bold_italic = font.bold_italic or bold
        semibold = font.semibold or bold
        semibold_italic = font.semibold_italic or semibold
        pdfmetrics.registerFont(TTFont(name, str(regular)))
        pdfmetrics.registerFont(TTFont(f"{name}-Bold", str(bold)))
        pdfmetrics.registerFont(TTFont(f"{name}-Italic", str(italic)))
        pdfmetrics.registerFont(TTFont(f"{name}-BoldItalic", str(bold_italic)))
        pdfmetrics.registerFont(TTFont(f"{name}-Semibold", str(semibold)))
        pdfmetrics.registerFont(TTFont(f"{name}-SemiboldItalic", str(semibold_italic)))
    except Exception as exc:  # noqa: BLE001 - unsupported outlines, corrupt files
        print(f"warning: cannot embed {font.regular.name} ({exc}); using Helvetica.",
              file=sys.stderr)
        return "Helvetica"
    pdfmetrics.registerFontFamily(
        name, normal=name, bold=f"{name}-Bold", italic=f"{name}-Italic",
        boldItalic=f"{name}-BoldItalic",
    )
    pdfmetrics.registerFontFamily(
        f"{name}-Semi", normal=f"{name}-Semibold", bold=f"{name}-Bold",
        italic=f"{name}-SemiboldItalic", boldItalic=f"{name}-BoldItalic",
    )
    return name


# --------------------------------------------------------------------------
# Theme and styles
# --------------------------------------------------------------------------


def parse_colour(value: str | None) -> colors.Color:
    if not value:
        return colors.HexColor(ACCENTS["petrol"])
    raw = ACCENTS.get(value.lower(), value)
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", raw):
        print(f"warning: invalid accent '{value}', using petrol.", file=sys.stderr)
        raw = ACCENTS["petrol"]
    return colors.HexColor(raw)


def _luminance(colour: colors.Color) -> float:
    def channel(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(v) for v in (colour.red, colour.green, colour.blue))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_on_white(colour: colors.Color) -> float:
    return 1.05 / (_luminance(colour) + 0.05)


@dataclass
class Theme:
    size: float = 11.0
    leading: float = 1.62
    accent: colors.Color = field(default_factory=lambda: colors.HexColor(ACCENTS["petrol"]))
    font: str = "DocBody"
    mono: str = "Courier"
    margin: float = 30.0
    page: tuple[float, float] = A4
    cover: bool = True
    toc: bool = False
    breaks: bool = True
    header: bool = True
    page_numbers: bool = True
    table_style: str = "hairline"
    h1_rule: bool = True
    h2_accent: bool = True
    footer: str = ""

    @property
    def width(self) -> float:
        return self.page[0] - 2 * self.margin * mm

    @property
    def body_leading(self) -> float:
        return self.size * self.leading

    @property
    def semi(self) -> str:
        return f"{self.font}-Semibold" if self.font != "Helvetica" else "Helvetica-Bold"


def build_styles(t: Theme) -> dict[str, ParagraphStyle]:
    s, lead, semi = t.size, t.leading, t.semi
    accent = t.accent
    body = dict(fontName=t.font, fontSize=s, leading=s * lead, textColor=INK)

    def ps(name: str, **kw) -> ParagraphStyle:
        return ParagraphStyle(name, **kw)

    return {
        "eyebrow": ps("eyebrow", fontName=semi, fontSize=s * 0.78,
                      leading=s * 1.0, textColor=accent, spaceAfter=10),
        "cover_title": ps("cover_title", fontName=semi, fontSize=s * 3.7,
                          leading=s * 4.05, textColor=INK),
        "cover_subtitle": ps("cover_subtitle", fontName=t.font, fontSize=s * 1.38,
                             leading=s * 1.95, textColor=SOFT),
        "cover_meta": ps("cover_meta", fontName=t.font, fontSize=s * 0.94,
                         leading=s * 1.4, textColor=SOFT),
        "cover_small": ps("cover_small", fontName=t.font, fontSize=s * 0.82,
                          leading=s * 1.3, textColor=MUTED),
        "title": ps("title", fontName=semi, fontSize=s * 2.75,
                    leading=s * 3.05, textColor=INK, spaceAfter=6),
        "subtitle": ps("subtitle", fontName=t.font, fontSize=s * 1.27,
                       leading=s * 1.72, textColor=SOFT, spaceAfter=10),
        "h1": ps("h1", fontName=semi, fontSize=s * 2.42, leading=s * 2.72,
                 textColor=INK, spaceBefore=0, spaceAfter=8, keepWithNext=1),
        "h2": ps("h2", fontName=semi, fontSize=s * 1.57, leading=s * 1.95,
                 textColor=accent if t.h2_accent else INK,
                 spaceBefore=22, spaceAfter=6, keepWithNext=1),
        "h3": ps("h3", fontName=semi, fontSize=s * 1.24, leading=s * 1.6,
                 textColor=INK, spaceBefore=16, spaceAfter=3, keepWithNext=1),
        "h4": ps("h4", fontName=semi, fontSize=s * 1.02, leading=s * 1.35,
                 textColor=SOFT, spaceBefore=12, spaceAfter=2, keepWithNext=1),
        "body": ps("body", spaceAfter=s * 0.72, allowWidows=0, allowOrphans=0, **body),
        "lead": ps("lead", fontName=t.font, fontSize=s * 1.17, leading=s * 1.52,
                   textColor=SOFT, spaceAfter=s * 0.9, allowWidows=0, allowOrphans=0),
        "bullet": ps("bullet", leftIndent=5.2 * mm, bulletIndent=0.6 * mm,
                     bulletFontName=semi, bulletFontSize=s * 0.82,
                     bulletColor=accent, spaceAfter=s * 0.4, **body),
        "bullet2": ps("bullet2", leftIndent=10.4 * mm, bulletIndent=5.8 * mm,
                      fontName=t.font, fontSize=s * 0.97, leading=s * 1.54,
                      bulletFontName=semi, bulletFontSize=s * 0.78,
                      bulletColor=MUTED, textColor=SOFT, spaceAfter=s * 0.34),
        "numbered": ps("numbered", leftIndent=6.5 * mm, bulletIndent=0.3 * mm,
                       bulletFontName=semi, bulletFontSize=s * 0.9,
                       bulletColor=accent, spaceAfter=s * 0.4, **body),
        "quote": ps("quote", fontName=t.font, fontSize=s * 1.13, leading=s * 1.62,
                    textColor=SOFT, leftIndent=6 * mm, rightIndent=8 * mm,
                    spaceBefore=4, spaceAfter=4),
        "note": ps("note", fontName=t.font, fontSize=s * 0.93, leading=s * 1.48,
                   textColor=SOFT),
        "stat_value": ps("stat_value", fontName=semi, fontSize=s * 2.5,
                         leading=s * 2.7, textColor=accent, spaceAfter=2),
        "stat_label": ps("stat_label", fontName=t.font, fontSize=s * 0.82,
                         leading=s * 1.15, textColor=MUTED),
        "bars_label": ps("bars_label", fontName=semi, fontSize=s * 0.86,
                         leading=s * 1.2, textColor=INK),
        "bars_value": ps("bars_value", fontName=semi, fontSize=s * 0.86,
                         leading=s * 1.2, textColor=accent, alignment=TA_RIGHT),
        "specimen_big": ps("specimen_big", fontName=semi, fontSize=s * 8.4,
                           leading=s * 8.55, textColor=INK),
        "specimen_label": ps("specimen_label", fontName=semi, fontSize=s * 0.78,
                             leading=s * 1.1, textColor=accent, spaceAfter=4),
        "specimen_body": ps("specimen_body", fontName=t.font, fontSize=s * 0.92,
                            leading=s * 1.45, textColor=SOFT),
        "swatch_name": ps("swatch_name", fontName=semi, fontSize=s * 0.82,
                          leading=s * 1.1, textColor=INK),
        "swatch_meta": ps("swatch_meta", fontName=t.font, fontSize=s * 0.72,
                          leading=s * 1.05, textColor=MUTED),
        "swatch_hex": ps("swatch_hex", fontName=t.mono, fontSize=s * 0.68,
                         leading=s * 1.05, textColor=MUTED),
        "statement": ps("statement", fontName=semi, fontSize=s * 2.05,
                        leading=s * 2.55, textColor=INK, alignment=TA_CENTER),
        "statement_label": ps("statement_label", fontName=semi, fontSize=s * 0.74,
                              leading=s * 1.1, textColor=accent,
                              alignment=TA_CENTER, spaceAfter=6),
        "code": ps("code", fontName=t.mono, fontSize=s * 0.79, leading=s * 1.17,
                   textColor=INK, backColor=TINT, borderPadding=(9, 10, 9, 10),
                   leftIndent=0, rightIndent=0, spaceBefore=2, spaceAfter=2,
                   wordWrap="CJK", splitLongWords=1),
        "codelabel": ps("codelabel", fontName=semi, fontSize=s * 0.66,
                        leading=s * 1.0, textColor=MUTED, spaceBefore=6,
                        spaceAfter=2),
        "table": ps("table", fontName=t.font, fontSize=s * 0.85,
                    leading=s * 1.22, textColor=INK),
        "table_b": ps("table_b", fontName=semi, fontSize=s * 0.85,
                      leading=s * 1.22, textColor=INK),
        "tablehead": ps("tablehead", fontName=semi, fontSize=s * 0.76,
                        leading=s * 1.12, textColor=accent),
        "table_r": ps("table_r", fontName=t.font, fontSize=s * 0.85,
                      leading=s * 1.22, textColor=INK, alignment=TA_RIGHT),
        "tablehead_r": ps("tablehead_r", fontName=semi, fontSize=s * 0.76,
                          leading=s * 1.12, textColor=accent, alignment=TA_RIGHT),
        "caption": ps("caption", fontName=t.font, fontSize=s * 0.78,
                      leading=s * 1.2, textColor=MUTED, spaceBefore=3,
                      spaceAfter=12, alignment=TA_LEFT),
        "toc1": ps("toc1", fontName=semi, fontSize=s * 0.98, leading=s * 1.5,
                   textColor=INK, spaceBefore=10, spaceAfter=1),
        "toc2": ps("toc2", fontName=t.font, fontSize=s * 0.9, leading=s * 1.4,
                   textColor=SOFT, leftIndent=7 * mm, spaceBefore=1),
    }


# --------------------------------------------------------------------------
# Inline Markdown
# --------------------------------------------------------------------------


def plain(text: str) -> str:
    text = re.sub(r"!\[(.*?)\]\(.*?\)", r"\1", text)
    text = re.sub(r"\[(.+?)\]\(.*?\)", r"\1", text)
    text = re.sub(r"[`*_]", "", text)
    return html.unescape(text).strip()


def inline(text: str, t: Theme) -> str:
    """Escape XML, then apply the small inline Markdown subset."""
    s = escape(text.strip())
    code: list[str] = []

    def stash(m: re.Match) -> str:
        code.append(m.group(1))
        return f"\x00{len(code) - 1}\x00"

    s = re.sub(r"`([^`]+)`", stash, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", s)
    s = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<link href="{m.group(2)}" color="#{t.accent.hexval()[2:]}">{m.group(1)}</link>',
        s,
    )

    def restore(m: re.Match) -> str:
        body = code[int(m.group(1))]
        return (f'<font face="{t.mono}" size="{t.size * 0.86:.2f}" '
                f'color="#3A4145">{body}</font>')

    return re.sub(r"\x00(\d+)\x00", restore, s)


def heading_markup(text: str, t: Theme) -> tuple[str, str, str]:
    """Return (display markup, plain text, optional section number).

    Headings are deliberately left unnumbered. Numbers are only useful in formal
    clauses and handbooks, and even there they are better written into the heading
    than added by the renderer.
    """
    raw = plain(text)
    return inline(text, t), raw, ""


# --------------------------------------------------------------------------
# Flowables
# --------------------------------------------------------------------------


class SetSection(Flowable):
    """Zero-height marker: sets the running-head section before a page break."""

    def __init__(self, text: str, doc):
        super().__init__()
        self.text = text
        self.doc = doc
        self.width = 0
        self.height = 0

    def wrap(self, availWidth, availHeight):  # noqa: N802
        return 0, 0

    def draw(self):
        self.doc.current_section = self.text


class TitleRule(Flowable):
    """A short accent rule used above section titles."""

    def __init__(self, width_mm: float = 18, thickness: float = 2.2,
                 colour=None, space_after: float = 4 * mm):
        super().__init__()
        self.width_mm = width_mm
        self.thickness = thickness
        self.colour = colour or INK
        self.space_after = space_after
        self.width = width_mm * mm
        self.height = thickness + space_after

    def wrap(self, availWidth, availHeight):  # noqa: N802
        self.width = min(self.width, availWidth)
        return self.width, self.height

    def draw(self):
        self.canv.setStrokeColor(self.colour)
        self.canv.setLineWidth(self.thickness)
        self.canv.line(0, self.height - self.space_after, self.width,
                       self.height - self.space_after)


class QuoteBox(Flowable):
    """A pull-quote with an accent rule on the left and generous air."""

    def __init__(self, paragraph: Paragraph, colour, inset: float = 6 * mm):
        super().__init__()
        self.paragraph = paragraph
        self.colour = colour
        self.inset = inset
        self.width = 0
        self.height = 0

    def wrap(self, availWidth, availHeight):  # noqa: N802
        inner = availWidth - self.inset
        w, h = self.paragraph.wrap(inner, availHeight)
        self.width = availWidth
        self.height = h + 4
        self.paragraph.canv = self.canv
        return self.width, self.height

    def draw(self):
        self.canv.setStrokeColor(self.colour)
        self.canv.setLineWidth(2.0)
        self.canv.line(0, 0, 0, self.height)
        self.paragraph.drawOn(self.canv, self.inset, 2)


class Rule(Flowable):
    """A hairline that does not consume a whole paragraph."""

    def __init__(self, thickness: float = 0.6, colour=RULE, space_before: float = 0,
                 space_after: float = 0):
        super().__init__()
        self.thickness = thickness
        self.colour = colour
        self.space_before = space_before
        self.space_after = space_after
        self.width = 0
        self.height = thickness + space_before + space_after

    def wrap(self, availWidth, availHeight):  # noqa: N802
        self.width = availWidth
        return self.width, self.height

    def draw(self):
        self.canv.setStrokeColor(self.colour)
        self.canv.setLineWidth(self.thickness)
        y = self.height - self.space_after
        self.canv.line(0, y, self.width, y)


def mix(a: colors.Color, b: colors.Color, amount: float) -> colors.Color:
    """Blend two colours; amount 0 returns a, 1 returns b."""
    return colors.Color(
        a.red * (1 - amount) + b.red * amount,
        a.green * (1 - amount) + b.green * amount,
        a.blue * (1 - amount) + b.blue * amount,
    )


def readable_on(colour: colors.Color) -> colors.Color:
    return WHITE if contrast_on_white(colour) < 4.5 else INK


class NoteBox(Flowable):
    """A tinted note with an accent edge, for asides that must not be missed."""

    def __init__(self, paragraph: Paragraph, accent, padding: float = 8 * mm):
        super().__init__()
        self.paragraph = paragraph
        self.accent = accent
        self.padding = padding
        self.width = 0
        self.height = 0

    def wrap(self, availWidth, availHeight):  # noqa: N802
        inner = availWidth - 2 * self.padding
        _, h = self.paragraph.wrap(inner, availHeight)
        self.width = availWidth
        self.height = h + 2 * self.padding
        return self.width, self.height

    def draw(self):
        self.canv.setFillColor(TINT)
        self.canv.rect(0, 0, self.width, self.height, stroke=0, fill=1)
        self.canv.setStrokeColor(self.accent)
        self.canv.setLineWidth(2.2)
        self.canv.line(0, 0, 0, self.height)
        self.paragraph.drawOn(self.canv, self.padding, self.padding)


class Statement(Flowable):
    """A large centred statement, used sparingly for a page's main idea."""

    def __init__(self, text: str, t: Theme, styles: dict, label: str = ""):
        super().__init__()
        self.t = t
        self.label = label
        self.para = Paragraph(inline(text, t), styles["statement"])
        self.label_para = Paragraph(escape(label.upper()), styles["statement_label"]) if label else None
        self.width = 0
        self.height = 0

    def wrap(self, availWidth, availHeight):  # noqa: N802
        self.width = availWidth
        inner = availWidth * 0.82
        _, h = self.para.wrap(inner, availHeight)
        label_h = 0
        if self.label_para:
            _, label_h = self.label_para.wrap(availWidth, availHeight)
        self.height = h + label_h + 8 * mm
        return self.width, self.height

    def draw(self):
        y = self.height
        if self.label_para:
            self.label_para.drawOn(self.canv,
                                   (self.width - self.label_para.width) / 2,
                                   y - self.label_para.height)
            y -= self.label_para.height + 6
        self.canv.setStrokeColor(self.t.accent)
        self.canv.setLineWidth(1.6)
        self.canv.line((self.width - 14 * mm) / 2, y - 1 * mm,
                       (self.width + 14 * mm) / 2, y - 1 * mm)
        y -= 7 * mm
        self.para.drawOn(self.canv, (self.width - self.para.width) / 2, y - self.para.height)


class Bars(Flowable):
    """A compact horizontal bar chart; no chart library, no image."""

    def __init__(self, rows: list[tuple[str, float, str]], t: Theme, styles: dict):
        super().__init__()
        self.rows = rows
        self.t = t
        self.styles = styles
        self.width = 0
        self.height = 0
        self.label_w = 62 * mm
        self.value_w = 18 * mm
        self.row_h = 11 * mm

    def wrap(self, availWidth, availHeight):  # noqa: N802
        self.width = availWidth
        self.height = len(self.rows) * self.row_h + 2 * mm
        return self.width, self.height

    def draw(self):
        label_w = min(self.label_w, self.width * 0.36)
        value_w = self.value_w
        track_x = label_w + 4 * mm
        track_w = self.width - track_x - value_w
        top = self.height - 3 * mm
        for i, (label, pct, value) in enumerate(self.rows):
            y = top - i * self.row_h
            self.canv.setFillColor(INK)
            self.canv.setFont(self.t.semi, self.t.size * 0.86)
            self.canv.drawString(0, y - 5, label)
            self.canv.setFillColor(mix(self.t.accent, WHITE, 0.84))
            self.canv.rect(track_x, y - 5.5, track_w, 3.2, stroke=0, fill=1)
            self.canv.setFillColor(self.t.accent)
            self.canv.rect(track_x, y - 5.5, max(1.5, track_w * min(pct, 100) / 100), 3.2,
                           stroke=0, fill=1)
            self.canv.setFillColor(self.t.accent)
            self.canv.setFont(self.t.semi, self.t.size * 0.86)
            self.canv.drawRightString(self.width, y - 5, value)


class Swatches(Flowable):
    """A palette strip for design and brand documents."""

    def __init__(self, rows: list[tuple[str, str, str]], styles: dict,
                 columns: int = 5, gap: float = 4 * mm):
        super().__init__()
        self.rows = rows
        self.styles = styles
        self.columns = columns
        self.gap = gap
        self.width = 0
        self.height = 0

    def wrap(self, availWidth, availHeight):  # noqa: N802
        self.width = availWidth
        self.height = 42 * mm
        return self.width, self.height

    def draw(self):
        n = min(self.columns, len(self.rows))
        if n == 0:
            return
        cell_w = (self.width - (n - 1) * self.gap) / n
        chip_h = 20 * mm
        for i, (hex_value, name, role) in enumerate(self.rows[:n]):
            x = i * (cell_w + self.gap)
            try:
                colour = colors.HexColor(hex_value if hex_value.startswith("#") else "#" + hex_value)
            except ValueError:
                colour = RULE
            self.canv.setFillColor(colour)
            self.canv.rect(x, self.height - chip_h, cell_w, chip_h, stroke=0, fill=1)
            self.canv.setFillColor(readable_on(colour))
            self.canv.setFont(self.styles["swatch_hex"].fontName, 6.4)
            self.canv.drawString(x + 3 * mm, self.height - chip_h + 3 * mm,
                                 hex_value.upper())
            self.canv.setFillColor(INK)
            self.canv.setFont(self.styles["swatch_name"].fontName, 8.4)
            self.canv.drawString(x, self.height - chip_h - 8 * mm, name)
            self.canv.setFillColor(MUTED)
            self.canv.setFont(self.styles["swatch_meta"].fontName, 7.2)
            self.canv.drawString(x, self.height - chip_h - 12 * mm, role)


class Specimen(Flowable):
    """A typographic specimen: a display word plus a short description."""

    def __init__(self, text: str, title: str, detail: str, t: Theme, styles: dict):
        super().__init__()
        self.t = t
        self.styles = styles
        self.big = Paragraph(escape(text), styles["specimen_big"])
        self.title = Paragraph(inline(title, t), styles["specimen_label"])
        self.detail = Paragraph(inline(detail, t), styles["specimen_body"])
        self.width = 0
        self.height = 0

    def wrap(self, availWidth, availHeight):  # noqa: N802
        self.width = availWidth
        _, big_h = self.big.wrap(availWidth * 0.55, availHeight)
        self.height = big_h + 4 * mm
        self.title.wrap(availWidth * 0.36, self.height)
        self.detail.wrap(availWidth * 0.36, self.height)
        return self.width, self.height + 2 * mm

    def draw(self):
        self.big.drawOn(self.canv, 0, self.height - self.big.height)
        x = self.width * 0.60
        top = self.height
        self.title.drawOn(self.canv, x, top - self.title.height)
        self.detail.drawOn(self.canv, x,
                           top - self.title.height - self.detail.height - 3 * mm)


# --------------------------------------------------------------------------
# Cover art
# --------------------------------------------------------------------------


def _cover_bg(meta: dict) -> colors.Color:
    named = {
        "white": WHITE,
        "paper": colors.HexColor("#F4EFE6"),
        "mist": colors.HexColor("#EEF2F1"),
        "ink": colors.HexColor("#15191B"),
        "graphite": colors.HexColor("#2D3337"),
    }
    value = meta.get("cover-bg", "white")
    if value in named:
        return named[value]
    try:
        return colors.HexColor(value if value.startswith("#") else "#" + value)
    except ValueError:
        return WHITE


def _wavy_line(canvas, x0: float, x1: float, y: float, amp: float,
               freq: float, phase: float, step: float = 6):
    path = canvas.beginPath()
    path.moveTo(x0, y + amp * math.sin(phase))
    x = x0
    while x <= x1:
        path.lineTo(x, y + amp * math.sin(phase + (x - x0) / (x1 - x0) * 6.283 * freq))
        x += step
    canvas.drawPath(path, stroke=1, fill=0)


def draw_cover_art(canvas, kind: str, t: Theme, bg: colors.Color,
                   width: float, height: float):
    accent = t.accent
    if kind == "contours":
        for i in range(22):
            y = height * (0.04 + 0.92 * i / 21)
            colour = mix(accent, bg, 0.72 - (i % 4) * 0.02)
            canvas.setStrokeColor(colour)
            canvas.setLineWidth(0.45)
            _wavy_line(canvas, -10, width + 10, y, 2.5 + (i % 5) * 2.0,
                       0.7 + (i % 3) * 0.18, i * 0.55)
    elif kind == "grid":
        canvas.setStrokeColor(mix(accent, bg, 0.76))
        canvas.setLineWidth(0.4)
        for c in range(1, 12):
            x = width * c / 12
            canvas.line(x, 0, x, height)
        for r in range(1, 16):
            y = height * r / 16
            canvas.line(0, y, width, y)
        canvas.setFillColor(mix(accent, bg, 0.08))
        canvas.rect(width - 48 * mm, height * 0.22, 28 * mm, 28 * mm, stroke=0, fill=1)
    elif kind == "plate":
        cx, cy, r = width * 0.73, height * 0.50, width * 0.34
        canvas.setFillColor(mix(accent, bg, 0.80))
        canvas.circle(cx, cy, r, stroke=0, fill=1)
        canvas.setFillColor(bg)
        canvas.circle(cx, cy, r * 0.72, stroke=0, fill=1)
        canvas.setStrokeColor(mix(accent, bg, 0.35))
        canvas.setLineWidth(0.8)
        canvas.circle(cx, cy, r * 0.72, stroke=1, fill=0)
        canvas.setFillColor(mix(accent, bg, 0.78))
        canvas.circle(cx - r * 0.55, cy + r * 0.62, 7 * mm, stroke=0, fill=1)
    elif kind == "wave":
        for i in range(26):
            y = height * (0.10 + 0.82 * i / 25)
            canvas.setStrokeColor(mix(bg, accent, 0.10 + (i % 3) * 0.02))
            canvas.setLineWidth(0.35)
            canvas.line(0, y, width, y)
        canvas.setStrokeColor(mix(accent, WHITE, 0.35))
        canvas.setLineWidth(1.4)
        path = canvas.beginPath()
        n = 240
        for i in range(n + 1):
            x = width * i / n
            envelope = 0.25 + 0.75 * abs(math.sin(i / n * 6.283 * 1.5))
            y = height * 0.38 + height * 0.06 * envelope * math.sin(
                i / n * 6.283 * 9)
            if i == 0:
                path.moveTo(x, y)
            else:
                path.lineTo(x, y)
        canvas.drawPath(path, stroke=1, fill=0)
        canvas.setStrokeColor(mix(accent, WHITE, 0.55))
        canvas.setLineWidth(0.5)
        for i in range(0, 11):
            x = width * (0.08 + 0.84 * i / 10)
            canvas.line(x, height * 0.295, x, height * 0.315)
    elif kind == "peaks":
        base = height * 0.34
        layers = [
            (0.70, height * 0.17, bg),
            (0.48, height * 0.26, bg),
            (0.26, height * 0.36, bg),
        ]
        for i, (blend, amp, _) in enumerate(layers):
            canvas.setFillColor(mix(accent, bg, blend))
            path = canvas.beginPath()
            path.moveTo(0, 0)
            path.lineTo(0, base + amp * 0.25)
            n = 90
            for k in range(n + 1):
                x = width * k / n
                y = base + amp * (0.5 + 0.5 * math.sin(
                    k / n * 6.283 * (1.2 + i * 0.55) + i * 1.7))
                path.lineTo(x, y)
            path.lineTo(width, 0)
            path.close()
            canvas.drawPath(path, stroke=0, fill=1)
        canvas.setFillColor(mix(accent, bg, 0.15))
        canvas.circle(width * 0.76, height * 0.62, 13 * mm, stroke=0, fill=1)


def draw_cover_image(canvas, path: str, width: float, height: float):
    from reportlab.lib.utils import ImageReader

    img = ImageReader(path)
    iw, ih = img.getSize()
    scale = max(width / iw, height / ih)
    dw, dh = iw * scale, ih * scale
    canvas.drawImage(img, (width - dw) / 2, (height - dh) / 2, dw, dh,
                     preserveAspectRatio=False, mask="auto")


def draw_cover(canvas, t: Theme, meta: dict, title: str, author: str):
    width, height = t.page
    style = meta.get("cover-style", "bar").lower()
    art = meta.get("cover-art", "").lower()
    bg = _cover_bg(meta)
    if style == "dark":
        bg = colors.HexColor("#15191B")
    text_light = style == "dark" or meta.get("cover-text", "").lower() in {"light", "white"}

    canvas.saveState()
    canvas.setFillColor(bg)
    canvas.rect(0, 0, width, height, stroke=0, fill=1)

    # Art, image, or a split colour field.
    if style == "split":
        panel = width * 0.56
        canvas.setFillColor(t.accent)
        canvas.rect(0, 0, panel, height, stroke=0, fill=1)
        text_light = True
        if meta.get("cover-image"):
            canvas.saveState()
            clip = canvas.beginPath()
            clip.rect(panel, 0, width - panel, height)
            canvas.clipPath(clip, stroke=0, fill=0)
            draw_cover_image(canvas, str(meta["cover-image"]), width, height)
            canvas.restoreState()
        elif art:
            canvas.saveState()
            clip = canvas.beginPath()
            clip.rect(panel, 0, width - panel, height)
            canvas.clipPath(clip, stroke=0, fill=0)
            draw_cover_art(canvas, art, t, bg, width, height)
            canvas.restoreState()
    else:
        if meta.get("cover-image"):
            draw_cover_image(canvas, str(meta["cover-image"]), width, height)
        elif art:
            draw_cover_art(canvas, art, t, bg, width, height)

    # If light type sits on art or an image, add a quiet scrim for contrast.
    if text_light and style != "dark" and style != "split":
        canvas.setFillColor(colors.Color(0, 0, 0, alpha=0.34))
        canvas.rect(0, 0, width, height, stroke=0, fill=1)

    ink = WHITE if text_light else INK
    soft = colors.HexColor("#D5DBDD") if text_light else SOFT
    muted = colors.HexColor("#AEB8BC") if text_light else MUTED
    accent = mix(t.accent, WHITE, 0.32) if text_light else t.accent
    if meta.get("cover-accent"):
        try:
            accent = colors.HexColor(meta["cover-accent"] if meta["cover-accent"].startswith("#")
                                     else "#" + meta["cover-accent"])
        except ValueError:
            pass

    # A paper band at the foot of the cover, for art that runs under the author block.
    if meta.get("cover-band") and not text_light:
        canvas.setFillColor(bg)
        canvas.rect(0, 0, width, 82 * mm, stroke=0, fill=1)
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.4)
        canvas.line(30 * mm, 82 * mm, width - 30 * mm, 82 * mm)

    # A small accent bar is the signature of the cover system.
    if style in {"bar", "dark", "split"}:
        bar_h = 0 if style == "split" else 7
        canvas.setFillColor(accent if not text_light else mix(t.accent, WHITE, 0.2))
        canvas.rect(0, height - bar_h * mm,
                    width if style != "split" else width * 0.56,
                    (bar_h if style != "split" else 2) * mm, stroke=0, fill=1)

    styles = build_styles(t)
    label = meta.get("label", "").upper()
    subtitle = meta.get("subtitle", "")
    organisation = meta.get("organization") or meta.get("organisation", "")
    doc_date = meta.get("date", date.today().strftime("%B %Y"))
    layout = meta.get("cover-layout", "top").lower()
    quiet = style in {"minimal", "dark"}

    left = 26 * mm if style == "split" else 30 * mm
    max_text = (width * 0.56 - left - 8 * mm if style == "split"
                else width - 2 * left - 10 * mm)
    align = TA_RIGHT if layout == "right" else (TA_CENTER if layout == "center" else TA_LEFT)

    label_p = Paragraph(escape(label), ParagraphStyle(
        "cover_label", parent=styles["eyebrow"], textColor=accent, alignment=align)) \
        if label else None
    subtitle_p = Paragraph(inline(subtitle, t), ParagraphStyle(
        "cover_sub_c", parent=styles["cover_subtitle"], textColor=soft,
        alignment=align)) if subtitle else None

    scale = 4.4
    if layout == "display":
        scale = 5.9
    elif layout == "bottom":
        scale = 4.8
    elif layout == "center":
        scale = 4.6
    if len(plain(title)) > 30:
        scale -= 0.5
    if len(plain(title)) > 42:
        scale -= 0.4
    if len(plain(title)) > 58:
        scale -= 0.4
    title_p = Paragraph(inline(title, t), ParagraphStyle(
        "cover_title_c", parent=styles["cover_title"], fontSize=t.size * scale,
        leading=t.size * scale * 1.06, textColor=ink, alignment=align))

    for p in (label_p, title_p, subtitle_p):
        if p is not None:
            p.wrapOn(canvas, max_text, 220 * mm)

    lh = label_p.height if label_p else 0
    th = title_p.height
    sh = subtitle_p.height if subtitle_p else 0
    gap_label = 9 * mm if quiet else 7 * mm
    gap_title = 8 * mm

    if not quiet:
        # The bar / art / split covers keep their original top-down composition.
        y = height - 66 * mm if style == "bar" else height - 72 * mm
        if label_p:
            label_p.drawOn(canvas, left, y - lh)
            y -= lh + gap_label
        title_p.drawOn(canvas, left, y - th)
        y -= th + gap_title
        if subtitle_p:
            subtitle_p.drawOn(canvas, left, y - sh)
            y -= sh + 9 * mm
        canvas.setStrokeColor(accent)
        canvas.setLineWidth(2.2)
        canvas.line(left, y, left + 20 * mm, y)
    elif layout == "bottom":
        if label_p:
            label_p.drawOn(canvas, left, height - 60 * mm - lh)
        sub_bottom = 102 * mm
        if subtitle_p:
            subtitle_p.drawOn(canvas, left, sub_bottom)
        title_bottom = sub_bottom + (sh + gap_title if subtitle_p else 0)
        title_p.drawOn(canvas, left, title_bottom)
    elif layout == "center":
        total = lh + (gap_label if label_p else 0) + th \
            + (gap_title if subtitle_p else 0) + sh
        y = height * 0.52 + total / 2
        if label_p:
            label_p.drawOn(canvas, left, y - lh)
            y -= lh + gap_label
        title_p.drawOn(canvas, left, y - th)
        y -= th + gap_title
        if subtitle_p:
            subtitle_p.drawOn(canvas, left, y - sh)
    else:
        y = height - (96 * mm if layout == "right" else 78 * mm)
        if label_p:
            label_p.drawOn(canvas, left, y - lh)
            y -= lh + gap_label
        title_p.drawOn(canvas, left, y - th)
        y -= th + gap_title
        if subtitle_p:
            subtitle_p.drawOn(canvas, left, y - sh)

    # Author block, anchored to the lower third. Quiet covers use one meta line.
    by = 55 * mm
    if quiet:
        canvas.setFillColor(ink)
        canvas.setFont(t.semi, t.size * 0.96)
        if author:
            canvas.drawString(left, by + 10 * mm, author)
        meta_line = "  ·  ".join(x for x in (organisation, doc_date) if x)
        if meta_line:
            canvas.setFillColor(muted)
            canvas.setFont(t.font, t.size * 0.86)
            canvas.drawString(left, by + 4 * mm, meta_line)
    else:
        canvas.setStrokeColor(colors.Color(1, 1, 1, alpha=0.28) if text_light else RULE)
        canvas.setLineWidth(0.5)
        canvas.line(left, by + 22 * mm, width - left, by + 22 * mm)
        canvas.setFillColor(ink)
        canvas.setFont(t.semi, t.size * 0.98)
        if author:
            canvas.drawString(left, by + 14 * mm, author)
        if organisation:
            canvas.setFillColor(soft)
            canvas.setFont(t.font, t.size * 0.9)
            canvas.drawString(left, by + 8.5 * mm, organisation)
        canvas.setFillColor(muted)
        canvas.setFont(t.font, t.size * 0.82)
        canvas.drawString(left, by + 3 * mm, doc_date)

    canvas.restoreState()


# --------------------------------------------------------------------------
# Markdown parsing
# --------------------------------------------------------------------------


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    meta: dict[str, str] = {}
    if not text.startswith("---\n"):
        return meta, text
    end = text.find("\n---", 4)
    if end == -1:
        return meta, text
    for line in text[4:end].splitlines():
        if ":" not in line or line.lstrip().startswith("#"):
            continue
        key, _, value = line.partition(":")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key.strip().lower().replace("_", "-")] = value
    return meta, text[end + 4:].lstrip("\n")


def truthy(meta: dict[str, str], key: str) -> bool | None:
    if key not in meta:
        return None
    return meta[key].strip().lower() in {"1", "true", "yes", "on"}


def is_table_start(lines: list[str], i: int) -> bool:
    if i + 1 >= len(lines):
        return False
    head, sep = lines[i].strip(), lines[i + 1].strip()
    return head.startswith("|") and bool(re.fullmatch(r"\|[\s:\-|]+\|?", sep))


def _numeric(value: str) -> bool:
    value = plain(value).replace(" ", "")
    return bool(re.fullmatch(r"[-+]?[0-9][0-9.,%]*", value))


def table_flowable(rows: list[list[str]], t: Theme, styles: dict, width: float):
    header, *body = rows
    cols = max(len(r) for r in rows)
    header += [""] * (cols - len(header))
    body = [r + [""] * (cols - len(r)) for r in body]

    # Column count and alignment: numeric columns are right-aligned.
    numeric = []
    for c in range(cols):
        values = [r[c] for r in body if plain(r[c])]
        numeric.append(bool(values) and sum(_numeric(v) for v in values) / len(values) > 0.6)

    # Width: content-aware. Numeric columns stay tight; prose columns take the
    # remaining space. Equal-width columns are the usual cause of huge gaps.
    pad_l, pad_r = 7, 8
    body_size = t.size * 0.85
    head_size = t.size * 0.76

    def text_width(text: str, size: float) -> float:
        return pdfmetrics.stringWidth(plain(text), t.font, size)

    desired: list[float] = []
    for c in range(cols):
        head_w = text_width(header[c], head_size) + pad_l + pad_r
        body_w = max([text_width(r[c], body_size) for r in body] + [0]) + pad_l + pad_r
        words = [w for cell in [header[c]] + [r[c] for r in body]
                 for w in re.findall(r"\S+", plain(cell))]
        word_w = max([text_width(w, body_size) for w in words] + [0])
        extra = 8 if (c == 0 and t.table_style == "banded") else 0
        min_w = max(18 * mm, word_w + pad_l + pad_r + extra)
        raw = max(head_w, body_w, min_w)
        cap = width * (0.28 if numeric[c] else 0.55)
        desired.append(max(min(raw, cap), min(min_w, width * 0.40)))

    text_cols = [i for i in range(cols) if not numeric[i]]
    num_cols = [i for i in range(cols) if numeric[i]]
    widths = desired[:]

    # One prose column absorbs the spare width; the others stay content-sized.
    # This keeps a short label or number close to the column before it.
    flex = max(text_cols, key=lambda i: desired[i]) if text_cols else None
    if sum(widths) > width:
        overflow = sum(widths) - width
        if flex is not None:
            widths[flex] = max(20 * mm, widths[flex] - overflow)
            overflow = sum(widths) - width
        if overflow > 0 and text_cols:
            text_total = sum(widths[i] for i in text_cols) or 1
            for i in text_cols:
                widths[i] = max(20 * mm, widths[i] - overflow * widths[i] / text_total)
        if sum(widths) > width:
            widths = [w * width / sum(widths) for w in widths]
    else:
        spare = width - sum(widths)
        if flex is not None:
            widths[flex] += spare
        else:
            widths = [w + spare / cols for w in widths]

    data = []
    for ri, row in enumerate([header] + body):
        cells = []
        for ci, cell in enumerate(row):
            right = numeric[ci] and ci == cols - 1
            if ri == 0:
                key = "tablehead_r" if right else "tablehead"
                if t.table_style == "banded":
                    st = ParagraphStyle("th_band", parent=styles[key], textColor=WHITE)
                else:
                    st = styles[key]
            else:
                key = "table_r" if right else "table"
                st = styles[key]
            cells.append(Paragraph(inline(cell, t), st))
        data.append(cells)

    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT", splitByRow=1)
    style = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (1, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, 0), 7),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 7),
        ("LINEABOVE", (0, 0), (-1, 0), 0.8, INK),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, INK),
        ("LINEBELOW", (0, 1), (-1, -1), 0.35, RULE),
        ("LEFTPADDING", (0, 0), (0, -1), 0),
        ("RIGHTPADDING", (0, 0), (0, -1), 10),
    ]
    if t.table_style == "banded":
        style += [
            ("BACKGROUND", (0, 0), (-1, 0), t.accent),
            ("LINEABOVE", (0, 0), (-1, 0), 0, colors.white),
            ("LINEBELOW", (0, 0), (-1, 0), 0, colors.white),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, TINT]),
            ("LEFTPADDING", (0, 0), (0, -1), 8),
        ]
    table.setStyle(TableStyle(style))
    return table


def stats_flowable(pairs: list[tuple[str, str]], t: Theme, styles: dict,
                   width: float):
    cells = []
    for value, label in pairs:
        cells.append([
            Paragraph(escape(value), styles["stat_value"]),
            Paragraph(inline(label, t), styles["stat_label"]),
        ])
    table = Table([cells], colWidths=[width / max(len(cells), 1)] * len(cells),
                  hAlign="LEFT")
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-2, -1), 9 * mm),
        ("RIGHTPADDING", (-1, 0), (-1, 0), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LINEABOVE", (0, 0), (-1, 0), 0.8, INK),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, RULE),
    ]))
    return table


def note_flowable(text: str, t: Theme, styles: dict):
    return NoteBox(Paragraph(inline(text, t), styles["note"]), t.accent)


def swatches_flowable(rows: list[tuple[str, str, str]], styles: dict):
    return Swatches(rows, styles)


def bars_flowable(rows: list[tuple[str, float, str]], t: Theme, styles: dict):
    return Bars(rows, t, styles)


def specimen_flowable(lines: list[str], t: Theme, styles: dict):
    text = lines[0] if lines else "Aa"
    title = lines[1] if len(lines) > 1 else ""
    detail = " ".join(lines[2:]) if len(lines) > 2 else ""
    return Specimen(text, title, detail, t, styles)


def image_flowable(path: Path, alt: str, t: Theme, styles: dict, width: float):
    img = RLImage(str(path))
    max_h = 120 * mm
    scale = min(width / img.imageWidth, max_h / img.imageHeight)
    img.drawWidth = img.imageWidth * scale
    img.drawHeight = img.imageHeight * scale
    img.hAlign = "CENTER"
    dpi = img.imageWidth / (img.drawWidth / 72.0)
    if dpi < 150:
        print(f"warning: {path.name} prints at {dpi:.0f} dpi; 300 dpi is print quality.",
              file=sys.stderr)
    out: list = [Spacer(1, 5), img]
    if alt:
        out.append(Paragraph(inline(alt, t), styles["caption"]))
    else:
        out.append(Spacer(1, 10))
    return out


def parse(markdown: str, t: Theme, styles: dict, width: float,
          base_dir: Path, doc) -> list:
    story: list = []
    lines = markdown.splitlines()
    i = 0
    expect_lead = False
    first_block = True

    def page_break():
        if story and not isinstance(story[-1], PageBreak):
            story.append(PageBreak())

    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Forced page break
        if stripped in {"\\pagebreak", "<!-- pagebreak -->", "{{pagebreak}}"}:
            page_break()
            i += 1
            first_block = False
            continue

        # Directives: stats, bars, note, statement, swatches, specimen
        if stripped.startswith(":::") and stripped != ":::":
            directive = stripped[3:].strip()
            kind, _, arg = directive.partition(" ")
            kind = kind.lower()
            if kind in {"stats", "bars", "note", "statement", "swatches", "specimen"}:
                i += 1
                buf: list[str] = []
                while i < len(lines) and lines[i].strip() != ":::":
                    buf.append(lines[i].rstrip())
                    i += 1
                i += 1
                content = [b.strip() for b in buf if b.strip()]
                if kind == "stats":
                    pairs = []
                    for row in content:
                        parts = [p.strip() for p in row.split("|")]
                        if len(parts) >= 2:
                            pairs.append((parts[0], parts[1]))
                    if pairs:
                        story.append(Spacer(1, 4))
                        story.append(stats_flowable(pairs, t, styles, width))
                        story.append(Spacer(1, 14))
                elif kind == "bars":
                    rows = []
                    for row in content:
                        parts = [p.strip() for p in row.split("|")]
                        if len(parts) >= 3:
                            try:
                                pct = float(re.sub(r"[^0-9.]", "", parts[1]) or 0)
                            except ValueError:
                                pct = 0
                            rows.append((parts[0], pct, parts[2]))
                    if rows:
                        story.append(Spacer(1, 5))
                        story.append(bars_flowable(rows, t, styles))
                        story.append(Spacer(1, 14))
                elif kind == "note":
                    story.append(Spacer(1, 6))
                    story.append(note_flowable(" ".join(content), t, styles))
                    story.append(Spacer(1, 14))
                elif kind == "statement":
                    story.append(Spacer(1, 8))
                    story.append(Statement(" ".join(content), t, styles, arg))
                    story.append(Spacer(1, 12))
                elif kind == "swatches":
                    rows = []
                    for row in content:
                        parts = [p.strip() for p in row.split("|")]
                        if len(parts) >= 3:
                            rows.append((parts[0], parts[1], parts[2]))
                    if rows:
                        story.append(Spacer(1, 4))
                        story.append(swatches_flowable(rows, styles))
                        story.append(Spacer(1, 14))
                elif kind == "specimen":
                    story.append(Spacer(1, 4))
                    story.append(specimen_flowable(content, t, styles))
                    story.append(Spacer(1, 14))
                expect_lead = False
                first_block = False
                continue

        # Fenced code
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            i += 1
            buf: list[str] = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            story.append(Spacer(1, 3 * mm))
            if lang and lang.lower() not in {"text", "txt"}:
                story.append(Paragraph(escape(lang.upper()), styles["codelabel"]))
            code_text = "<br/>".join(
                escape(b.replace("\t", "    ")) for b in (buf or [""])
            )
            story.append(Paragraph(code_text, styles["code"]))
            story.append(Spacer(1, 10))
            expect_lead = False
            first_block = False
            continue

        # Image
        m = re.fullmatch(r"!\[(.*?)\]\((.+?)\)", stripped)
        if m:
            target = (base_dir / m.group(2)).expanduser()
            if target.exists():
                story += image_flowable(target, m.group(1), t, styles, width)
            else:
                print(f"warning: image not found: {target}", file=sys.stderr)
                story.append(Paragraph(f"[missing image: {escape(m.group(2))}]",
                                       styles["caption"]))
            i += 1
            expect_lead = False
            first_block = False
            continue

        # Table
        if is_table_start(lines, i):
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not re.fullmatch(r"[\s:\-|]+", "|".join(cells)):
                    rows.append(cells)
                i += 1
            story.append(Spacer(1, 5))
            story.append(table_flowable(rows, t, styles, width))
            story.append(Spacer(1, 13))
            expect_lead = False
            first_block = False
            continue

        # Horizontal rule
        if re.fullmatch(r"(\*{3,}|-{3,}|_{3,})", stripped):
            story.append(Rule(thickness=0.5, colour=RULE,
                              space_before=6, space_after=12))
            i += 1
            expect_lead = False
            first_block = False
            continue

        # Heading
        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            display, text, _ = heading_markup(m.group(2), t)
            key = {1: "h1", 2: "h2", 3: "h3", 4: "h4"}[level]
            if level == 1 and t.breaks and not first_block:
                page_break()
            if level == 1:
                section = text
                story.append(SetSection(section, doc))
                story.append(Spacer(1, 0 if t.breaks else 4 * mm))
                if t.h1_rule:
                    story.append(TitleRule(18 if level == 1 else 12, 2.2, t.accent,
                                           space_after=4 * mm))
            para = Paragraph(display, styles[key])
            para._toc_level = level
            para._heading_text = text
            story.append(para)
            expect_lead = level in (1, 2)
            first_block = False
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            story.append(Spacer(1, 3))
            story.append(QuoteBox(Paragraph(inline(" ".join(buf), t), styles["quote"]),
                                  t.accent))
            story.append(Spacer(1, 10))
            expect_lead = False
            first_block = False
            continue

        # Lists
        m = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", line)
        if m:
            indent, marker, text = len(m.group(1)), m.group(2), m.group(3)
            nested = indent >= 2
            numbered = bool(re.match(r"\d+\.", marker))
            key = "numbered" if numbered else ("bullet2" if nested else "bullet")
            bullet = marker if numbered else ("–" if nested else "•")
            story.append(Paragraph(inline(text, t), styles[key], bulletText=bullet))
            i += 1
            expect_lead = False
            first_block = False
            continue

        # Paragraph
        buf = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt or nxt.startswith(("#", ">", "```", "|", "![")) \
                    or re.match(r"^([-*+]|\d+\.)\s+", nxt) \
                    or nxt in {"\\pagebreak", "<!-- pagebreak -->", "{{pagebreak}}"}:
                break
            if re.fullmatch(r"(\*{3,}|-{3,}|_{3,})", nxt):
                break
            buf.append(nxt)
            i += 1
        text = " ".join(buf)
        key = "lead" if expect_lead else "body"
        story.append(Paragraph(inline(text, t), styles[key]))
        expect_lead = False
        first_block = False

    return story


# --------------------------------------------------------------------------
# Document template
# --------------------------------------------------------------------------


class Document(BaseDocTemplate):
    def __init__(self, filename: str, theme: Theme, title: str, author: str,
                 subject: str, keywords: str, lang: str, **kw):
        super().__init__(filename, pagesize=theme.page, leftMargin=theme.margin * mm,
                         rightMargin=theme.margin * mm, topMargin=theme.margin * mm,
                         bottomMargin=theme.margin * mm, title=title, author=author,
                         subject=subject, keywords=keywords, **kw)
        self.theme = theme
        self.doc_title = title
        self.author = author
        self.lang = lang
        self.current_section = ""
        self.page_offset = 1 if theme.cover else 0
        self._bookmark = 0

    def afterFlowable(self, flowable):  # noqa: N802
        level = getattr(flowable, "_toc_level", None)
        if level is None or level > 2:
            return
        text = getattr(flowable, "_heading_text", "")
        self._bookmark += 1
        key = f"section{self._bookmark}"
        self.canv.bookmarkPage(key)
        self.canv.addOutlineEntry(text, key, level=level - 1, closed=False)
        self.notify("TOCEntry", (level, text, self.page - self.page_offset))


def make_header_footer(t: Theme, title: str, author: str):
    def on_page(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(MUTED)
        canvas.setStrokeColor(RULE)
        width, height = t.page
        left = t.margin * mm
        right = width - t.margin * mm
        top_y = height - t.margin * mm

        if t.header:
            canvas.setFont(t.semi, 7.2)
            short = title.upper()[:64]
            section = (doc.current_section or "").upper()[:52]
            # Keep the two ends from colliding on narrow pages.
            if pdfmetrics.stringWidth(short + section, canvas._fontname, 7.2) > (right - left) * 0.92:
                section = ""
            canvas.drawString(left, top_y + 9 * mm, short)
            if section:
                canvas.drawRightString(right, top_y + 9 * mm, section)
            canvas.setLineWidth(0.4)
            canvas.line(left, top_y + 6.2 * mm, right, top_y + 6.2 * mm)

        if t.page_numbers:
            display = doc.page - doc.page_offset
            if display > 0:
                canvas.setFont(t.semi, 8.2)
                canvas.setFillColor(MUTED)
                canvas.drawRightString(right, 13 * mm, str(display))
        if t.footer:
            canvas.setFont(t.font, 7.4)
            canvas.setFillColor(MUTED)
            canvas.drawString(left, 13 * mm, t.footer[:90])
        canvas.restoreState()

    return on_page


def draw_toc_page(t: Theme, styles: dict, toc: TableOfContents) -> list:
    story: list = [Paragraph("Contents", styles["h1"]), Spacer(1, 4 * mm)]
    story.append(TOCRule(t.accent))
    story.append(Spacer(1, 9 * mm))
    story.append(toc)
    return story


class TOCRule(Flowable):
    def __init__(self, colour, width_mm: float = 18):
        super().__init__()
        self.colour = colour
        self.w = width_mm * mm
        self.width = self.w
        self.height = 2.2

    def wrap(self, availWidth, availHeight):  # noqa: N802
        return self.width, self.height

    def draw(self):
        self.canv.setStrokeColor(self.colour)
        self.canv.setLineWidth(self.height)
        self.canv.line(0, 0, self.w, 0)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Render Markdown to a professional PDF.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Presets: auto (default), brief, report, handbook, onepager.",
    )
    ap.add_argument("input", help="Markdown file, or - for stdin")
    ap.add_argument("-o", "--output", default=None, help="PDF path (default: input with .pdf)")
    ap.add_argument("--preset", choices=PRESETS, default="auto")
    ap.add_argument("--title", default=None)
    ap.add_argument("--subtitle", default=None)
    ap.add_argument("--author", default=None)
    ap.add_argument("--date", default=None)
    ap.add_argument("--label", default=None, help="eyebrow above the cover title")
    ap.add_argument("--subject", default=None)
    ap.add_argument("--keywords", default=None)
    ap.add_argument("--font", default=None,
                    help="family alias (source-sans, hind, fira, pt-sans, istok, lato, "
                         "open-sans, inter, plex, dejavu) or path to a .ttf")
    ap.add_argument("--ttf", default=None, help="alias for --font <path>")
    ap.add_argument("--font-size", type=float, default=None, help="body size in pt")
    ap.add_argument("--line-spacing", type=float, default=None,
                    help="body leading multiplier (default 1.62)")
    ap.add_argument("--margin", type=float, default=None, help="page margin in mm")
    ap.add_argument("--page-size", choices=list(PAGE_SIZES), default="a4")
    ap.add_argument("--accent", default=None,
                    help="petrol, navy, forest, burgundy, graphite, ochre, or #RRGGBB")
    ap.add_argument("--cover-style", default=None,
                    help="bar, minimal, art, dark or split (frontmatter: cover-style)")
    ap.add_argument("--cover-art", default=None,
                    help="contours, grid, plate, wave or peaks")
    ap.add_argument("--cover-bg", default=None,
                    help="white, paper, mist, ink, graphite or #RRGGBB")
    ap.add_argument("--cover-image", default=None, help="full-bleed cover image")
    ap.add_argument("--table-style", choices=["hairline", "banded"], default=None)
    ap.add_argument("--footer", default=None, help="small footer text, e.g. confidentiality")
    ap.add_argument("--no-h1-rule", action="store_true", help="drop the accent rule above H1")
    ap.add_argument("--cover", dest="cover", action="store_true", default=None)
    ap.add_argument("--no-cover", dest="cover", action="store_false")
    ap.add_argument("--toc", dest="toc", action="store_true", default=None)
    ap.add_argument("--no-toc", dest="toc", action="store_false")
    ap.add_argument("--section-breaks", dest="breaks", action="store_true", default=None)
    ap.add_argument("--no-section-breaks", dest="breaks", action="store_false")
    ap.add_argument("--no-header", dest="header", action="store_false", default=True)
    ap.add_argument("--no-page-numbers", dest="page_numbers", action="store_false",
                    default=True)
    ap.add_argument("--lang", default=None, help="document language, e.g. de-CH")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    text = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
    meta, body = split_frontmatter(text)

    for key in ("title", "subtitle", "author", "date", "label", "subject",
                "keywords", "lang", "footer", "cover-style", "cover-art",
                "cover-bg", "cover-image"):
        value = getattr(args, key.replace("-", "_"), None)
        if value:
            meta[key] = value

    title = meta.get("title", "")
    if not title:
        title = Path(args.input).stem.replace("-", " ").replace("_", " ").title() \
            if args.input != "-" else "Document"
    author = meta.get("author", "")
    subtitle = meta.get("subtitle", "")
    doc_date = meta.get("date", date.today().strftime("%B %Y"))
    meta["date"] = doc_date
    if subtitle:
        meta["subtitle"] = subtitle

    preset = PRESETS[args.preset]
    heading_count = len(re.findall(r"^#{1,2}\s+", body, flags=re.MULTILINE))

    cover = args.cover if args.cover is not None else preset.get("cover")
    if cover is None:
        cover = truthy(meta, "cover") or False
    toc = args.toc if args.toc is not None else preset.get("toc")
    if toc is None:
        toc = truthy(meta, "toc")
        if toc is None:
            toc = heading_count >= 6
    breaks = args.breaks if args.breaks is not None else preset.get("breaks")
    if breaks is None:
        breaks = truthy(meta, "section-breaks")
    if breaks is None:
        breaks = bool(cover or toc)

    size = args.font_size or preset.get("size", 11.0)
    leading = args.line_spacing or preset.get("leading", 1.62)
    margin = args.margin if args.margin is not None else preset.get("margin", 30.0)
    accent = parse_colour(args.accent or meta.get("accent"))

    spec = args.ttf or args.font or meta.get("font")
    candidates = [spec] if spec else list(PREFERRED)
    font_name = "Helvetica"
    chosen = None
    for candidate in candidates:
        fs = resolve_family(candidate)
        if fs.regular is None:
            continue
        font_name = register(fs)
        if font_name == "Helvetica":
            continue
        chosen = fs
        break
    if chosen is None and spec:
        print(f"warning: font '{spec}' not found; using the bundled Source Sans 3.",
              file=sys.stderr)
        fs = resolve_family(PREFERRED[0])
        if fs.regular is not None:
            font_name = register(fs)
            chosen = fs
    if chosen is None:
        print("warning: no embeddable font found; falling back to Helvetica.\n"
              "         Bundle Source Sans 3 (assets/fonts) or pass --font <path.ttf>.",
              file=sys.stderr)

    mono_files = [p for p in _font_files()
                  if any(_matches(p.stem, m) for m in MONO_CANDIDATES)]
    mono_regular = _pick(mono_files, False, False)
    mono_bold = _pick(mono_files, True, False)
    mono = "Courier"
    if mono_regular:
        try:
            pdfmetrics.registerFont(TTFont("DocMono", str(mono_regular)))
            if mono_bold:
                pdfmetrics.registerFont(TTFont("DocMono-Bold", str(mono_bold)))
                pdfmetrics.registerFontFamily("DocMono", normal="DocMono",
                                              bold="DocMono-Bold", italic="DocMono",
                                              boldItalic="DocMono-Bold")
            mono = "DocMono"
        except Exception:  # noqa: BLE001
            mono = "Courier"

    table_style = args.table_style or meta.get("table-style", "hairline")
    if table_style not in {"hairline", "banded"}:
        table_style = "hairline"
    h1_rule = not args.no_h1_rule
    if meta.get("h1-rule", "").strip().lower() in {"0", "false", "no", "off"}:
        h1_rule = False
    header = args.header and meta.get("header", "").strip().lower() not in {
        "0", "false", "no", "off"}
    page_numbers = args.page_numbers and meta.get("page-numbers", "").strip().lower() not in {
        "0", "false", "no", "off"}

    theme = Theme(
        size=size, leading=leading, accent=accent, font=font_name, mono=mono,
        margin=margin, page=PAGE_SIZES[args.page_size], cover=bool(cover),
        toc=bool(toc), breaks=bool(breaks), header=header,
        page_numbers=page_numbers, table_style=table_style, h1_rule=h1_rule,
        h2_accent=meta.get("h2-accent", "").strip().lower() not in {
            "0", "false", "no", "off"},
        footer=meta.get("footer", ""),
    )
    if contrast_on_white(accent) < 4.5:
        print(f"warning: accent {accent.hexval()} has low contrast on white; "
              "headings may be hard to read.", file=sys.stderr)

    if args.output:
        out = Path(args.output)
    elif args.input == "-":
        out = Path("out.pdf")
    else:
        out = Path(args.input).with_suffix(".pdf")
    out.parent.mkdir(parents=True, exist_ok=True)
    base_dir = Path(args.input).resolve().parent if args.input != "-" else Path.cwd()
    if meta.get("cover-image"):
        cover_path = (base_dir / meta["cover-image"]).expanduser()
        if not cover_path.exists():
            print(f"warning: cover image not found: {cover_path}", file=sys.stderr)
            meta.pop("cover-image", None)
        else:
            meta["cover-image"] = str(cover_path)

    styles = build_styles(theme)
    width = theme.width

    doc = Document(
        str(out), theme, title=title, author=author,
        subject=meta.get("subject", subtitle), keywords=meta.get("keywords", ""),
        lang=meta.get("lang", ""),
    )
    frame = Frame(theme.margin * mm, theme.margin * mm, width,
                  theme.page[1] - 2 * theme.margin * mm, id="body",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    cover_frame = Frame(0, 0, theme.page[0], theme.page[1], id="cover",
                        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    on_body = make_header_footer(theme, title, author)

    templates = [
        PageTemplate(id="cover", frames=[cover_frame],
                     onPage=lambda c, d: draw_cover(c, theme, meta, title, author)),
        PageTemplate(id="body", frames=[frame], onPageEnd=on_body),
    ]
    doc.addPageTemplates(templates)

    story: list = []

    if theme.cover:
        story += [NextPageTemplate("body"), Spacer(1, 1), PageBreak()]
        story.append(SetSection("", doc))
    else:
        # Compact title block on the first content page.
        story.append(NextPageTemplate("body"))
        if meta.get("label"):
            story.append(Paragraph(escape(meta["label"].upper()), styles["eyebrow"]))
        story.append(Paragraph(inline(title, theme), styles["title"]))
        if subtitle:
            story.append(Paragraph(inline(subtitle, theme), styles["subtitle"]))
        meta_line = "  ·  ".join(x for x in (author, doc_date) if x)
        if meta_line:
            story.append(Paragraph(escape(meta_line), styles["cover_small"]))
            story.append(Spacer(1, 4 * mm))
        story.append(TitleRule(20, 2.2, theme.accent, space_after=8 * mm))
        story.append(SetSection("", doc))

    if theme.toc:
        toc = TableOfContents()
        toc.levelStyles = [styles["toc1"], styles["toc2"]]
        toc.dotsMinLevel = 0
        toc.rightColumnWidth = 14 * mm
        story.append(SetSection("Contents", doc))
        story += draw_toc_page(theme, styles, toc)
        story.append(PageBreak())

    story += parse(body, theme, styles, width, base_dir, doc)

    # Never finish with a dangling page break.
    while story and isinstance(story[-1], PageBreak):
        story.pop()

    if theme.toc and any(isinstance(f, TableOfContents) for f in story):
        doc.multiBuild(story)
    else:
        doc.build(story)

    pages = doc.page
    if pages > 8 and not theme.toc:
        print(f"note: {pages} pages without a table of contents. Add `toc: true` "
              "or --toc for documents this long.", file=sys.stderr)
    if not args.quiet:
        print(f"wrote {out} · {pages} pages · {out.stat().st_size // 1024} KiB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
