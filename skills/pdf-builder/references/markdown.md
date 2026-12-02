# Markdown input

`render.mjs` reads VFM (Vivliostyle Flavored Markdown): headings, lists, tables,
fenced code, footnotes, figure captions, cross-references, raw HTML and math.

| Frontmatter | Effect |
| --- | --- |
| `title`, `author`, `subtitle` / `kicker`, `date` | Masthead or cover text and PDF metadata |
| `theme` | `ink` (default), `swiss`, `editorial`, `technical`, `editorial-serif` |
| `accent` | A hex or `oklch()` value; audited for contrast |
| `direction`, `concept`, `signature`, `profile` | Art-direction record; `profile` also sets the lint thresholds |
| `orientation` | `portrait` or `landscape` |
| `paper` | `A4` (default), `A5`, `Letter`, `16:9`, or `210mm,297mm` |
| `toc` | Contents page with live page numbers |
| `cover` | Separate cover page instead of a masthead |
| `bleed` | Crop marks and a 3 mm bleed |
| `font` | A font pack list, e.g. `lato,serif` |

Directives (VFM has no containers, so `render.mjs` expands these):

```markdown
::: stats
66 | characters per line
1.55 | body leading
:::

::: spec
Group: Product
Role | Streaming integration platform
Since | 2016
Group: Integration
Inbound | JDBC, MQ, Kafka
:::
```
