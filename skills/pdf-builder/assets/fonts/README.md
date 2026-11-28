# Fonts

The PDF renderer embeds a TrueType font when it can find one, so the document looks
the same everywhere. This directory is the first place it searches.

## Recommended: Source Sans 3

[Source Sans 3](https://github.com/adobe-fonts/source-sans) is Adobe's open
humanist sans (SIL Open Font License). Open apertures, real italics, wide language
coverage — the closest open relative of Frutiger's temperament.

### Option 1 — install system-wide

Use your package manager or your platform's font installer. Inter, IBM Plex Sans and
Fira Sans are equally acceptable if Source Sans 3 is unavailable; the renderer knows
all four families by name:

```bash
python3 scripts/make_pdf.py guide.md --font inter
python3 scripts/make_pdf.py guide.md --font plex
python3 scripts/make_pdf.py guide.md --font fira
```

### Option 2 — drop the TTFs here

Download the static `.ttf` files (Regular, Bold, Italic, Bold Italic) and place them in
this directory:

```
assets/fonts/
├── SourceSans3-Regular.ttf
├── SourceSans3-Bold.ttf
├── SourceSans3-Italic.ttf
├── SourceSans3-BoldItalic.ttf
└── OFL.txt
```

The renderer matches by filename, so keep the family prefix and a style word in each
name. This makes rendering deterministic across machines, at the cost of a few hundred
kilobytes in the repository.

### Option 3 — point at a single file

```bash
python3 scripts/make_pdf.py guide.md --font /path/to/MyFont-Regular.ttf
```

Bold and italic then reuse the regular face, so use this only for a quick check.

## Notes

- **`.ttf` only.** reportlab cannot embed `.otf` files with PostScript (CFF) outlines;
  it fails with `postscript outlines are not supported`.
- **Variable fonts** embed at their default instance. Prefer static weights.
- **Licensing:** if you commit a font, commit its licence too. Source Sans 3 is OFL
  and redistributable; most commercial families are not.
- **Fallback order:** this directory, `~/.local/share/fonts`, `~/.fonts`,
  `/usr/share/fonts`, `/usr/local/share/fonts`, then the macOS and Windows font
  directories. If nothing matches, the renderer warns and uses Helvetica.
