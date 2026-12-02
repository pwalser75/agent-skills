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
node scripts/build-html.mjs ../my-report --theme editorial-serif -o ../my-report.pdf

# A fixed-page build with plain Chromium
node scripts/build-html.mjs ../my-report --theme editorial-serif --engine chromium
```

`build-html.mjs` inlines the palette, `base.css` and the theme, copies the fonts
beside the document so Chromium embeds CID TrueType, and writes the PDF beside
the input unless `-o` says otherwise. It picks up `template.css`,
`document.css`, `style.css` or `print.css` from the document's own directory.
`--watch` rebuilds on change.

## Rules

- **Edit the words and the composition, not the type scale.** Sizes, colours and
  spacing live in `design-system/`; changing them here breaks every other
  document.
- **Delete what you do not need.** A two-page memo does not want a cover, a
  contents page and a colophon. Removing sections is the point.
- **Keep the class names.** `chapter`, `prose`, `margin`, `toc`, `cover`, `stat`,
  `callout`, `spec-sheet`, `diagram`, `chart` are what the CSS targets.
- **Theme, then compose.** Pick a theme first; if the composition needs a colour,
  it needs a palette token, not a hex.
- **One variable per series.** If these documents are a family, fix the frame and
  change one thing per document.
- **Office print first.** White paper, no full-bleed, no large colour fields, one
  accent. Band/split covers and plates are press-only. Check with
  `review.py --printer office`.

## Available

| Template | For | Shape |
| --- | --- | --- |
| `report` | Reports, white papers, proposals, annual reviews | Cover, contents, summary, evidence, recommendation |
| `brief` | Decision briefs, product briefs, memos | Title and summary on page 1, one section per page, facts, capabilities, next step |
| `guide` | Handbooks, how-tos, procedures | Numbered steps, checklists, margin notes |
| `cheatsheet` | One- or two-page reference cards | Six key blocks in three columns, one dense table |
| `book` | Book or lecture edition | Ivory cover with navy spine, contents, chapter, field notes, open table, rail |
| `documentation` | Technical reference | Flowing sections, code blocks, API tables, errors |

Start from the closest template and cut it back. For a magazine spread, start
from `design-system/specimen.html` instead.
