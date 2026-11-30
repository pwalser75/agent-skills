#!/usr/bin/env python3
"""Render Markdown to a designed PDF with HTML/CSS paged media.

The engine is WeasyPrint: real page boxes, running heads, folios, columns,
grids, full-bleed backgrounds, PDF bookmarks and embedded fonts. Five art
directions live in ../assets/styles and can also be used as hand-built
templates for magazine layouts.

    python3 make_pdf.py report.md -o report.pdf --style editorial
    python3 make_pdf.py brief.md --style swiss --no-cover
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

try:
    from weasyprint import HTML
except ImportError:  # pragma: no cover
    sys.exit("weasyprint is not installed.\n  .venv/bin/pip install -r requirements.txt")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STYLE_DIR = ROOT / "assets" / "styles"
STYLES = ("swiss", "editorial", "book", "poster")


def esc(text: str) -> str:
    return html.escape(text.strip(), quote=False)


def plain(text: str) -> str:
    text = re.sub(r"!\[(.*?)\]\(.*?\)", r"\1", text)
    text = re.sub(r"\[(.+?)\]\(.*?\)", r"\1", text)
    return html.unescape(re.sub(r"[`*_]", "", text)).strip()


def inline(text: str) -> str:
    s = esc(text)
    code: list[str] = []

    def stash(m):
        code.append(m.group(1))
        return f"\x00{len(code) - 1}\x00"

    s = re.sub(r"`([^`]+)`", stash, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{code[int(m.group(1))]}</code>", s)
    return s


def slug(text: str, used: set[str]) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", plain(text).lower()).strip("-") or "section"
    value, n = base, 2
    while value in used:
        value = f"{base}-{n}"
        n += 1
    used.add(value)
    return value


def frontmatter(text: str) -> tuple[dict[str, str], str]:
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


def table_html(head: list[str], rows: list[list[str]], aligns: list[str]) -> str:
    def cell(tag: str, value: str, index: int) -> str:
        cls = ' class="num"' if index < len(aligns) and aligns[index] == "right" else ""
        return f"<{tag}{cls}>{inline(value)}</{tag}>"

    header = "".join(cell("th", value, i) for i, value in enumerate(head))
    body = "".join(
        "<tr>" + "".join(cell("td", value, i) for i, value in enumerate(row)) + "</tr>"
        for row in rows
    )
    return f'<table class="data"><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>'


def directive_html(kind: str, content: list[str]) -> str:
    if kind == "stats":
        cells = []
        for row in content:
            parts = [p.strip() for p in row.split("|")]
            if len(parts) >= 2:
                cells.append(f'<div class="stat"><b>{esc(parts[0])}</b><span>{inline(parts[1])}</span></div>')
        return '<div class="stats">' + "".join(cells) + "</div>"
    if kind == "note":
        return '<p class="note">' + inline(" ".join(content)) + "</p>"
    if kind == "statement":
        return '<blockquote class="pullquote">' + inline(" ".join(content)) + "</blockquote>"
    if kind == "specimen":
        text = content[0] if content else "Aa"
        label = content[1] if len(content) > 1 else ""
        detail = " ".join(content[2:]) if len(content) > 2 else ""
        return (f'<div class="specimen">{esc(text)}</div>'
                f'<div class="specimen-label">{inline(label)}</div>'
                f'<p class="note">{inline(detail)}</p>')
    if kind == "swatches":
        cells = []
        for row in content:
            parts = [p.strip() for p in row.split("|")]
            if len(parts) >= 3:
                raw = parts[0].lstrip("#")
                try:
                    r, g, b = (int(raw[i:i + 2], 16) / 255 for i in (0, 2, 4))
                    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
                except Exception:  # noqa: BLE001
                    lum = 0.5
                fg = "#ffffff" if lum < 0.55 else "#171a1c"
                cells.append(
                    f'<div class="swatch-item">'
                    f'<div class="swatch" style="background:{esc(parts[0])}">'
                    f'<span style="color:{fg}">{esc(parts[0])}</span></div>'
                    f'<div class="swatch-name">{inline(parts[1])}</div>'
                    f'<div class="swatch-role">{inline(parts[2])}</div></div>'
                )
        return '<div class="swatches">' + "".join(cells) + "</div>"
    if kind == "bars":
        rows = []
        for row in content:
            parts = [p.strip() for p in row.split("|")]
            if len(parts) >= 3:
                try:
                    pct = max(0, min(100, float(re.sub(r"[^0-9.]", "", parts[1]))))
                except ValueError:
                    pct = 0
                rows.append(
                    f'<div class="bar-row"><span>{inline(parts[0])}</span>'
                    f'<i style="width:{pct}%"></i><b>{inline(parts[2])}</b></div>'
                )
        return '<div class="bars">' + "".join(rows) + "</div>"
    return ""


def is_table_start(lines: list[str], i: int) -> bool:
    return (i + 1 < len(lines) and lines[i].strip().startswith("|")
            and bool(re.fullmatch(r"\|[\s:\-|]+\|?", lines[i + 1].strip())))


def parse(markdown: str) -> str:
    lines = markdown.splitlines()
    out: list[str] = []
    toc: list[tuple[int, str, str]] = []
    used: set[str] = set()
    chapter_open = False
    first_para = False
    i = 0

    def close_chapter():
        nonlocal chapter_open
        if chapter_open:
            out.append("</div></section>")
            chapter_open = False

    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        if stripped.startswith(":::"):
            directive = stripped[3:].strip()
            kind = directive.split(" ", 1)[0].lower()
            if kind in {"stats", "note", "statement", "specimen", "swatches", "bars"}:
                i += 1
                buf = []
                while i < len(lines) and lines[i].strip() != ":::":
                    if lines[i].strip():
                        buf.append(lines[i].strip())
                    i += 1
                i += 1
                out.append(directive_html(kind, buf))
                continue

        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            cls = f' class="language-{esc(lang)}"' if lang else ""
            out.append(f'<pre class="code"><code{cls}>' + esc("\n".join(buf)) + "</code></pre>")
            continue

        m = re.fullmatch(r"!\[(.*?)\]\((.+?)\)", stripped)
        if m:
            alt, src = m.group(1), m.group(2)
            out.append(f'<figure><img src="{html.escape(src)}" alt="{html.escape(alt)}">'
                       f'<figcaption>{inline(alt)}</figcaption></figure>')
            i += 1
            continue

        if is_table_start(lines, i):
            head = [c.strip() for c in stripped.strip("|").split("|")]
            sep = [c.strip() for c in lines[i + 1].strip().strip("|").split("|")]
            aligns = []
            for cell in sep:
                if cell.endswith(":") and cell.startswith(":"):
                    aligns.append("center")
                elif cell.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append(table_html(head, rows, aligns))
            continue

        m = re.match(r"^(#{1,3})\s+(.*)$", stripped)
        if m:
            level, text = len(m.group(1)), m.group(2)
            if level == 1:
                close_chapter()
                ident = slug(text, used)
                toc.append((1, plain(text), ident))
                out.append(f'<section class="chapter" id="{ident}">')
                out.append('<header class="chapter-head">')
                out.append(f'<p class="kicker">{inline(text)}</p>')
                out.append(f"<h1>{inline(text)}</h1>")
                out.append("</header><div class=\"chapter-body\"><div class=\"prose\">")
                chapter_open = True
                first_para = True
            else:
                ident = slug(text, used)
                toc.append((level, plain(text), ident))
                out.append(f'<h{level} id="{ident}">{inline(text)}</h{level}>')
            i += 1
            continue

        if stripped.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            out.append('<blockquote class="pullquote">' + inline(" ".join(buf)) + "</blockquote>")
            continue

        m = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", line)
        if m:
            ordered = bool(re.match(r"\d+\.", m.group(2)))
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>")
            while i < len(lines):
                mm = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", lines[i].rstrip())
                if not mm:
                    break
                out.append(f"<li>{inline(mm.group(3))}</li>")
                i += 1
            out.append(f"</{tag}>")
            continue

        buf = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt or nxt.startswith(("#", ">", "```", "|", "![", ":::")) \
                    or re.match(r"^([-*+]|\d+\.)\s+", nxt):
                break
            buf.append(nxt)
            i += 1
        cls = ' class="dropcap"' if first_para else ""
        out.append(f"<p{cls}>{inline(' '.join(buf))}</p>")
        first_para = False

    close_chapter()
    return "".join(out), toc


def cover(meta: dict[str, str], image: str | None, on_dark: bool) -> str:
    title = meta.get("title", "Untitled")
    subtitle = meta.get("subtitle", "")
    label = meta.get("label", "Document")
    author = meta.get("author", "")
    date = meta.get("date", "")
    cls = "cover has-image" + (" on-dark" if on_dark else "")
    img = f'<img class="cover-image" src="{html.escape(image)}" alt="">' if image else ""
    return f"""
<section class="{cls}">
  {img}
  <div class="cover-top"><span class="kicker">{esc(label)}</span><span>{esc(date)}</span></div>
  <div class="cover-title"><h1>{inline(title)}</h1>
  {f'<p class="subtitle">{inline(subtitle)}</p>' if subtitle else ''}</div>
  <div class="cover-bottom"><span>{esc(author)}</span><span>{esc(date)}</span></div>
</section>"""


def toc_html(toc: list[tuple[int, str, str]]) -> str:
    if not toc:
        return ""
    items = "".join(
        f'<li class="toc-{level}"><a href="#{ident}">{esc(text)}</a></li>'
        for level, text, ident in toc if level <= 2
    )
    return f'<section class="toc"><p class="kicker">Contents</p><h1>Contents</h1><ul>{items}</ul></section>'


def main() -> int:
    ap = argparse.ArgumentParser(description="Markdown to designed PDF via HTML/CSS.")
    ap.add_argument("input", help="Markdown file, or - for stdin")
    ap.add_argument("-o", "--output", default=None)
    ap.add_argument("--style", choices=STYLES, default=None)
    ap.add_argument("--cover", dest="cover", action="store_true", default=None)
    ap.add_argument("--no-cover", dest="cover", action="store_false")
    ap.add_argument("--toc", action="store_true")
    ap.add_argument("--accent", default=None, help="#RRGGBB")
    args = ap.parse_args()

    text = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
    meta, body = frontmatter(text)
    style = args.style or meta.get("style", "swiss")
    if style not in STYLES:
        style = "swiss"

    image = meta.get("cover-image")
    on_dark = meta.get("cover-text", "").lower() in {"light", "white"}
    if image:
        path = (Path(args.input).resolve().parent if args.input != "-" else Path.cwd()) / image
        if not path.exists():
            print(f"warning: cover image not found: {path}", file=sys.stderr)
            image = None
        else:
            image = str(path)
            if meta.get("cover-text", "").lower() == "auto":
                try:
                    from PIL import Image, ImageStat
                    mean = ImageStat.Stat(Image.open(path).convert("L")).mean[0] / 255
                    on_dark = mean < 0.46
                except Exception:  # noqa: BLE001
                    on_dark = False

    blocks, toc = parse(body)
    title = meta.get("title", "Document")
    parts = []
    cover_meta = meta.get("cover", "").lower()
    if args.cover is None:
        cover_on = cover_meta in {"1", "true", "yes", "on"} or bool(image)
    else:
        cover_on = args.cover
    if cover_on:
        parts.append(cover(meta, image, on_dark))
    else:
        parts.append(f'<div class="masthead"><span>{esc(title)}</span>'
                     f'<span>{esc(meta.get("author", ""))} · {esc(meta.get("date", ""))}</span></div>')
    if args.toc or meta.get("toc", "").lower() in {"1", "true", "yes"}:
        parts.append(toc_html(toc))
    parts.append(blocks)

    accent = args.accent or meta.get("accent", "")
    extra = f"<style>:root{{--accent:{html.escape(accent)};}}</style>" if accent else ""
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>{esc(title)}</title><meta name="author" content="{esc(meta.get('author', ''))}">
<meta name="description" content="{esc(meta.get('subtitle', ''))}">
<meta name="keywords" content="{esc(meta.get('keywords', ''))}">
{extra}</head><body class="generic">{''.join(parts)}</body></html>"""

    out = Path(args.output) if args.output else (
        Path("out.pdf") if args.input == "-" else Path(args.input).with_suffix(".pdf"))
    base = STYLE_DIR / "base.css"
    css_path = STYLE_DIR / f"{ {'swiss':'01-swiss','editorial':'02-editorial','book':'03-book','poster':'04-poster'}[style] }.css"
    def css_text(path: Path) -> str:
        text = path.read_text(encoding="utf-8")
        fonts = (ROOT / "assets" / "fonts").as_uri()
        return text.replace('url("../../assets/fonts/', f'url("{fonts}/')

    css = css_text(base) + "\n" + css_text(css_path)
    doc = doc.replace("</head>", f"<style>{css}</style></head>")
    if accent:
        doc = doc.replace("</head>", f"<style>:root{{--accent:{html.escape(accent)};}}</style></head>")
    out.with_suffix(".html").write_text(doc, encoding="utf-8")
    HTML(string=doc, base_url=str(Path(args.input).resolve().parent if args.input != "-" else Path.cwd())).write_pdf(str(out))
    print(f"wrote {out} · style {style}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
