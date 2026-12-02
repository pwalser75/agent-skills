# Icons

An icon is a mark with a job. If the job is decoration, remove it. The house
position is a small, consistent line set used at two scales: large part marks and
large card heads. No icon fonts, no tiny glyphs in table cells, no mixed sets.

## Libraries

| Library | Licence | Shape | Use when |
| --- | --- | --- | --- |
| **Lucide** | ISC | 24×24, 2 pt stroke, ~1,500 icons | Default. Consistent, plain, easy to redraw |
| **Iconoir** | MIT | 24×24, 1.5 pt stroke | A finer, more delicate line for a book |
| **Phosphor** | MIT | 24×24, six weights | You need the same mark in thin/regular/bold |

Lucide and Iconoir are the best fit for a printed book. Phosphor is useful when
the icon must match a weight hierarchy. Do not mix libraries in one document.

## Size and placement

- **Part marks:** 18–24 mm, 12–18 % opacity, in the outer margin or at the top
  corner of the part-opening page. They are a watermark, not a bullet.
- **Card heads:** 9–12 mm, 40–60 % opacity, above the card title. One per card.
- **Diagram nodes:** 6–8 mm only when the label is short and the mark repeats.
- **Never:** 3–5 mm glyphs in table cells, inline body icons, or an icon for every
  heading. At that size they read as noise.

## Drawing rules

- Inline SVG, `stroke="currentColor"`, `fill="none"`, `stroke-width="1.25–1.5"`.
- Square corners by default. Remove `rx` from a rounded source icon.
- One colour: navy or brass. Do not introduce a second accent for icons.
- One optical size per role; do not scale a 24×24 icon to 4 mm and call it done.
- Add `aria-hidden="true"` in HTML. The label carries the meaning.
- Record the licence and the library in the colophon or sources page. ISC and
  MIT require the notice; a line is enough.

## Example

```html
<span class="part-symbol" aria-hidden="true">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"
       stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
    <circle cx="12" cy="12" r="10"/>
    <path d="m16.24 7.76-1.804 5.411a2 2 0 0 1-1.265 1.265L7.76 16.24l1.804-5.411a2 2 0 0 1 1.265-1.265z"/>
  </svg>
</span>
```

```css
.part-symbol { position: absolute; top: -4mm; right: -5mm; width: 22mm; height: 22mm;
  color: var(--brass); opacity: .16; }
.part-symbol svg { width: 100%; height: 100%; }
```

## Sources

- Lucide, ISC licence, https://lucide.dev
- Iconoir, MIT licence, https://iconoir.com
- Phosphor, MIT licence, https://phosphoricons.com
