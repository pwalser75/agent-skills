# Fonts

Needed only for **PDF output**, which embeds the font. PPTX output stores a family
*name* and leaves the glyphs to the presenting machine.

The renderer searches this directory first, then the user and system font directories.

## Recommended: Lato

[Lato](https://www.latofonts.com/) is a humanist sans by Łukasz Dziedzic, released under
the SIL Open Font License. Open apertures, warm but neutral, close to Frutiger in
temperament — and it is the default for both builders in this collection.

### Option 1 — install system-wide

Use your package manager or platform font installer. The renderer recognises these
families by name:

```bash
python3 scripts/make_deck.py deck.md -o deck.pdf --font lato
python3 scripts/make_deck.py deck.md -o deck.pdf --font source-sans
python3 scripts/make_deck.py deck.md -o deck.pdf --font inter
```

If the requested family is missing, the renderer falls through Lato → Source Sans 3 →
Inter → IBM Plex Sans → Fira Sans → Noto Sans → DejaVu Sans, then Helvetica with a
warning.

### Option 2 — drop the TTFs here

Keep the family prefix and a style word in each filename:

```
assets/fonts/
├── Lato-Regular.ttf
├── Lato-Bold.ttf
├── Lato-Italic.ttf
├── Lato-BoldItalic.ttf
└── OFL.txt
```

`.ttf` only: reportlab cannot embed `.otf` files with PostScript (CFF) outlines.

### Option 3 — point at a single file

```bash
python3 scripts/make_deck.py deck.md -o deck.pdf --font /path/to/Font-Regular.ttf
```

Bold and italic then reuse the regular face, so use this only for a quick check.

## Notes

- Variable fonts embed at their default instance; prefer static weights.
- If you commit a font, commit its licence too. Lato and Source Sans 3 are OFL and
  redistributable; most commercial families are not.
- Keep the deck to one family. Mixing is visible immediately at projection size.
