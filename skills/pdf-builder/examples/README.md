# Examples

Three finished documents, each with its source and its PDF. They are the visual
argument for the design system: different formats, different themes, different
page rhythms.

| Example | Theme | Format | Pages | The move |
| --- | --- | --- | --- | --- |
| `01-long-view` | editorial | A4 | 4 | Dark cover, stat row, one table per page, a marginal note |
| `02-night-shift` | swiss | A4 | 2 | No cover: masthead, 44 pt title, two-column essay, drop cap |
| `03-field-notes` | technical | A5 | 3 | Small page, note cards, a test table, a checklist |

The content is synthetic. The design decisions are the point.

## Build

```bash
cd skills/pdf-builder
node scripts/build-html.mjs examples/01-long-view --theme editorial
node scripts/build-html.mjs examples/02-night-shift --theme swiss
node scripts/build-html.mjs examples/03-field-notes --theme technical --paper A5
```

Each example is `document.html` + `document.css`; the script inlines the palette,
`base.css` and the theme, and writes to `out/pdf-builder/`.

## Rules these examples follow

- **One signature per document.** A cover, a masthead, or a card grid — never two.
- **Interior pages white.** Only the cover carries a dark field.
- **One table, one reading.** Every table has a caption that states the takeaway.
- **The cover is opt-in.** `02-night-shift` starts with a masthead, which is the
  better default for anything under ten pages.
- **Theme, then compose.** The same system produces all three; no document
  redefines a token.

The PDFs are committed because they are the reference a reader will compare
against. Regenerate them after changing a theme.
