# Fonts

Fira Sans and Fira Mono ship with the skill and are embedded in every PDF, so a
document looks identical on every machine. No installed font is required.

## Bundled

| Directory | Family | Files | Licence |
| --- | --- | --- | --- |
| `fira/` | Fira Sans | Regular, Italic, Medium, Medium Italic, SemiBold, SemiBold Italic, Bold, Bold Italic | SIL OFL 1.1 |
| `fira/` | Fira Mono | Regular, Bold | SIL OFL 1.1 |

`OFL.txt` sits beside them. Fira Sans is the body, heading and display face;
Fira Mono is used for code and figures in code blocks.

## Why this family

Fira Sans is a humanist sans with a large x-height, open apertures and a real
italic at every weight. It is slightly wider and darker than the average report
face, so the measure runs to 60–70 characters and body size sits at 9.6–10 pt.

It has **no true small caps**. Labels are set in uppercase with 0.08–0.14 em
tracking; `font-variant-caps: small-caps` synthesises a shrunken capital and
looks wrong at 8 pt.

## Using another family

The design system loads `@font-face` rules from `design-system/base.css`. To
change the family, add the files here and edit those rules — there is no
runtime font switch.

```css
@font-face {
  font-family: "My Face";
  src: url("__SKILL_ROOT__/assets/fonts/my-face/MyFace-Regular.ttf") format("truetype");
  font-weight: 400; font-style: normal;
}
```

Then set `font-family` on `html` in `base.css`, or override it in a theme.
`render.mjs` replaces `__SKILL_ROOT__` at build time and copies the directory
beside the document so Chromium embeds it as CID TrueType rather than Type 3.

## Notes

- **`.ttf` only.** Chromium embeds OpenType/CFF fonts as Type 3 subsets, which
  the inspector flags; a TrueType build keeps real glyph outlines.
- **Variable fonts** embed at their default instance. Prefer static weights.
- **Licensing:** if you commit a font, commit its licence. Fira is OFL 1.1 and
  redistributable; most commercial families are not.
- **Check embedding** with `pdffonts document.pdf`, or
  `python3 scripts/inspect_pdf.py document.pdf --palette`.
