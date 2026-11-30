# Fonts

The renderer searches this directory first, so a font kept here travels with the
skill and renders identically on every machine.

## Bundled

| Directory | Family | Weights | Licence |
| --- | --- | --- | --- |
| `source-sans-3/` | Source Sans 3 | Regular, Italic, Semibold, Semibold Italic, Bold, Bold Italic | SIL OFL 1.1 |
| `source-code-pro/` | Source Code Pro | Regular, Bold | SIL OFL 1.1 |

Source Sans 3 is the default body and heading face. It is a humanist sans in the
spirit of Frutiger: open apertures, a generous x-height, real italics, and enough
weights for a complete document without a second family. Source Code Pro is used
only for code.

The OFL licences are in each directory (`OFL.txt`). Both families can be embedded
and redistributed with a document.

## Alternatives

The renderer recognises these family names and will use them if installed or placed
in this directory:

```
source-sans → hind → fira → pt-sans → istok → lato → open-sans
→ inter → plex → noto → dejavu
```

| Name | `--font` | Notes |
| --- | --- | --- |
| Source Sans 3 | `source-sans` | Default; closest all-round free Frutiger alternative |
| Hind | `hind` | Very close in temperament; signage-friendly |
| Fira Sans | `fira` | Humanist, slightly more technical |
| PT Sans | `pt-sans` | Warm, open, good Cyrillic |
| Istok Web | `istok` | Quiet, compact humanist |
| Lato | `lato` | Warm and polished, slightly more geometric |
| Open Sans | `open-sans` | Neutral, ubiquitous |
| Inter | `inter` | Neo-grotesque, more UI than document |
| IBM Plex Sans | `plex` | Technical, distinctive |
| Noto Sans | `noto` | Wide language coverage |
| DejaVu Sans | `dejavu` | Fallback with broad glyph coverage |

Install one system-wide, or drop the static `.ttf` files here. Keep the family
prefix and a style word in each file name:

```
assets/fonts/
├── Hind-Regular.ttf
├── Hind-SemiBold.ttf
├── Hind-Bold.ttf
└── OFL.txt
```

The renderer matches by file name: `Regular`, `Italic`, `Semibold`, `Bold`,
`BoldItalic`. A missing italic or bold face reuses the closest available weight.

```bash
python3 scripts/make_pdf.py guide.md --font hind
python3 scripts/make_pdf.py guide.md --font /path/to/MyFont-Regular.ttf
```

## Notes

- **`.ttf` only.** reportlab cannot embed `.otf` files with PostScript (CFF)
  outlines; it fails with `postscript outlines are not supported`.
- **Variable fonts** embed at their default instance. Prefer static weights for
  predictable output.
- **Licensing:** if you commit a font, commit its licence. OFL families are
  redistributable; most commercial families are not.
- **Fallback order:** this directory, `~/.local/share/fonts`, `~/.fonts`,
  `/usr/share/fonts`, `/usr/local/share/fonts`, then the macOS and Windows font
  directories. If nothing matches, the renderer warns and uses Helvetica.
- **Check embedding** with `pdffonts document.pdf` or
  `python3 scripts/inspect_pdf.py document.pdf`.
