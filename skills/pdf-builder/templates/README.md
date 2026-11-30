# Templates

A template is a page-level HTML document plus the small CSS it needs. The design
system does the typography, colour and page model; the template supplies the
composition — where the cover sits, which chapters exist, what the summary page
looks like.

```
templates/
└── report/
    ├── template.html     structure you edit
    ├── template.css      composition only; tokens come from the theme
    └── README.md
```

## Using one

```bash
# Build as shipped, in any theme
node scripts/build-html.mjs templates/report/template.html --theme editorial

# Copy it for a real document, then edit the copy
cp -r templates/report ../my-report
node scripts/build-html.mjs ../my-report --theme swiss -o ../my-report.pdf
```

`build-html.mjs` inlines the palette, `base.css` and the theme, copies the fonts
beside the document so Chromium embeds CID TrueType, and writes the PDF to
`out/pdf-builder/` unless `-o` says otherwise.

## Rules

- **Edit the words and the composition, not the type scale.** Sizes, colours and
  spacing live in `design-system/`; changing them here breaks every other
  document.
- **Delete what you do not need.** A two-page memo does not want a cover, a
  contents page and a colophon. Removing sections is the point.
- **Keep the class names.** `chapter`, `prose`, `margin`, `toc`, `cover`, `stat`,
  `callout` are what the CSS targets.
- **Theme, then compose.** Pick a theme first; if the composition needs a colour,
  it needs a palette token, not a hex.

## Available

| Template | For | Pages |
| --- | --- | --- |
| `report` | Reports, white papers, proposals, annual reviews | 6–20 |

More are planned (guide, cheatsheet, documentation). Until they land, start from
`report` and cut it back, or from `design-system/specimen.html` for a magazine
spread.
