# The design system

```
design-system/
├── base.css                  page model, type, layout, components, tokens
├── specimen.html             every component once — the visual contract
└── themes/<name>/
    ├── theme.css             token overrides only
    └── theme.json            name, version, status, paper, font_packs
```

- **Tokens, not rules.** Themes change `--accent-50…900`, `--paper`, `--body`,
  `--leading`, `--mx`, `--my`, `--font-display`, `--cover-*`, `--band-*`.
  Structure stays in `base.css`.
- **Colour is OKLCH.** `references/colors.css` ships starter ramps in OKLCH,
  but they are a starting point, not a gate. Choose a hue from the subject,
  build 50–900 steps, and declare them in the theme. The build audits the
  semantic pairs (`--ink/--paper`, `--accent/--paper`, `--on-accent/--accent-800`)
  and prints the ratios; it never rejects a colour. Aim for 4.5:1 for text.
- **The house default is `ink`.** It uses the navy ramp in `references/colors.css`
  and Lato; use it unless the brief asks for another colour or voice.
- **Type roles, not one typeface.** `--font-body`, `--font-display`,
  `--font-lead`, `--font-label`, `--font-mono`. A theme may put a serif on
  display and keep the sans for text; that is two voices, one hierarchy. The
  serif pack is downloaded only for themes that declare it in `theme.json`.
- **Sizes are ranges.** The tokens are starting points, not a cage: a cover may
  run to 96 pt, body from 9 to 11.5 pt, captions to 7 pt. What must hold is the
  ratio between steps and the measure.
- **Fonts.** No font files ship with the skill. Packs are pinned and
  checksummed into `~/.cache/pdf-builder/fonts`: **Lato** (default) + Fira Mono,
  **Fira Sans** for technical work, and **Spectral** for display. Themes declare
  their packs; `--font-pack lato,serif` adds the serif, `--font-dir` uses a local
  family (name files `*-Serif.ttf` / `*-Mono.ttf` to set the role).
- **Approval.** Theme status is `approved`, `experimental` or `review`.
  Production uses approved themes; `experimental` is allowed with a stated
  reason; `review` is for a theme no one has looked at yet. New visual work
  happens in a theme, not inline in a document.
