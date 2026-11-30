/**
 * The colour contract.
 *
 * references/color-palette.css is the only source of colour. Every build
 * concatenates it and refuses to run if any other hex value appears in the
 * design system or the theme. See AGENTS.md: stick to the palette unless the
 * user explicitly asks otherwise.
 */

import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const SKILL = resolve(dirname(fileURLToPath(import.meta.url)), "..");
export const PALETTE_PATH = join(SKILL, "references", "color-palette.css");

export function paletteCss() {
  return readFileSync(PALETTE_PATH, "utf8");
}

export function paletteHexes() {
  return new Set(
    [...paletteCss().matchAll(/#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b/g)].map((m) => m[0].toLowerCase()),
  );
}

/** Throw if `css` contains a colour that is not in the palette or white. */
export function assertInPalette(css, source = "stylesheet") {
  const allowed = paletteHexes();
  allowed.add("#ffffff");
  allowed.add("#fff");
  const bad = new Map();
  for (const match of css.matchAll(/#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b/g)) {
    const hex = match[0].toLowerCase();
    if (!allowed.has(hex)) bad.set(hex, (bad.get(hex) ?? 0) + 1);
  }
  if (bad.size) {
    const list = [...bad.keys()].join(", ");
    throw new Error(
      `${source}: colour outside references/color-palette.css: ${list}\n` +
        `Use a palette token (e.g. var(--color-blue-700)) or ask before adding a colour.`,
    );
  }
}
