# Fonts

The PDF renderer embeds a TrueType font when it can find one, so the document looks
the same everywhere. This directory is the first place it searches.

## Recommended: Lato

[Lato](https://www.latofonts.com/) is a humanist sans by Łukasz Dziedzic, released
under the SIL Open Font License. Open apertures, warm but neutral, real italics — the
closest open relative of Frutiger's temperament. It is the default for this collection.

### Option 1 — install system-wide

Use your package manager or your platform's font installer. The renderer knows these
families by name and tries them in this order when `--font` is omitted:

```
lato → source-sans → inter → plex → fira → noto → dejavu
```

```bash
python3 scripts/make_pdf.py guide.md --font lato
python3 scripts/make_pdf.py guide.md --font source-sans
python3 scripts/make_pdf.py guide.md --font inter
```

### Option 2 — drop the TTFs here

Download the static `.ttf` files and keep the family prefix and a style word in each
name:

```
assets/fonts/
├── Lato-Regular.ttf
├── Lato-Bold.ttf
├── Lato-Italic.ttf
├── Lato-BoldItalic.ttf
└── OFL.txt
```

The renderer matches by filename. This makes rendering deterministic across machines,
at the cost of a few hundred kilobytes in the repository.

### Option 3 — point at a single file

```bash
python3 scripts/make_pdf.py guide.md --font /path/to/MyFont-Regular.ttf
```

Bold and italic then reuse the regular face, so use this only for a quick check.

## Notes

- **`.ttf` only.** reportlab cannot embed `.otf` files with PostScript (CFF) outlines;
  it fails with `postscript outlines are not supported`.
- **Variable fonts** embed at their default instance. Prefer static weights.
- **Licensing:** if you commit a font, commit its licence too. Lato and Source Sans 3
  are OFL and redistributable; most commercial families are not.
- **Fallback order:** this directory, `~/.local/share/fonts`, `~/.fonts`,
  `/usr/share/fonts`, `/usr/local/share/fonts`, then the macOS and Windows font
  directories. If nothing matches, the renderer warns and uses Helvetica.
