/**
 * Colour in OKLCH.
 *
 * Colour follows the subject. The ramps in references/colors.css are a starter,
 * not a gate: a document may use any colour its art direction calls for. This
 * module converts them, audits the contrast of the semantic pairs, and reports
 * what it finds. It never rejects a colour.
 *
 *   node scripts/colors.mjs --audit design-system/base.css design-system/themes/editorial/theme.css
 */

import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const SKILL = resolve(dirname(fileURLToPath(import.meta.url)), "..");
export const COLORS_PATH = join(SKILL, "references", "colors.css");

export function colorsCss() {
  return readFileSync(COLORS_PATH, "utf8");
}

/** A ramp step, expressed the way the CSS uses it. */
export function oklch(lightness, chroma, hue) {
  return `oklch(${Number(lightness).toFixed(1)}% ${Number(chroma).toFixed(3)} ${Number(hue).toFixed(1)})`;
}

const clamp = (v) => Math.max(0, Math.min(1, v));

function hexToRgb(hex) {
  let value = hex.replace("#", "");
  if (value.length === 3) value = [...value].map((c) => c + c).join("");
  if (value.length !== 6) return null;
  return [0, 2, 4].map((i) => parseInt(value.slice(i, i + 2), 16) / 255);
}

/** OKLCH -> sRGB (0..1), using the standard OKLab matrices. */
export function oklchToRgb(lightness, chroma, hue) {
  const h = (hue * Math.PI) / 180;
  const a = chroma * Math.cos(h);
  const b = chroma * Math.sin(h);
  const l_ = lightness + 0.3963377774 * a + 0.2158037573 * b;
  const m_ = lightness - 0.1055613458 * a - 0.0638541728 * b;
  const s_ = lightness - 0.0894841775 * a - 1.291485548 * b;
  const l = l_ ** 3;
  const m = m_ ** 3;
  const s = s_ ** 3;
  const linear = [
    4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
    -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
    -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s,
  ];
  return linear.map((v) => {
    const c = v <= 0.0031308 ? 12.92 * v : 1.055 * v ** (1 / 2.4) - 0.055;
    return clamp(c);
  });
}

/** Parse a CSS colour we understand: #hex, oklch(), rgb(). */
export function parseColour(value) {
  if (!value) return null;
  const text = String(value).trim().toLowerCase();
  if (text.startsWith("#")) {
    const rgb = hexToRgb(text);
    return rgb ? { rgb, css: text } : null;
  }
  const ok = /^oklch\(\s*([\d.]+)(%?)\s+([\d.]+)\s+([\d.]+)/.exec(text);
  if (ok) {
    const l = parseFloat(ok[1]) / (ok[2] === "%" ? 100 : parseFloat(ok[1]) > 1 ? 100 : 1);
    const rgb = oklchToRgb(l, parseFloat(ok[3]), parseFloat(ok[4]));
    return { rgb, css: text };
  }
  const rgb = /^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)/.exec(text);
  if (rgb) return { rgb: [rgb[1], rgb[2], rgb[3]].map((v) => Number(v) / 255), css: text };
  return null;
}

const channel = (v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);

export function luminance(rgb) {
  const [r, g, b] = rgb.map(channel);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

export function contrast(a, b) {
  const la = luminance(a);
  const lb = luminance(b);
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
}

/** Read custom properties, last declaration wins (theme after base). */
export function customProperties(css) {
  const props = new Map();
  for (const match of css.matchAll(/--([\w-]+)\s*:\s*([^;{}]+);/g)) {
    props.set(`--${match[1]}`, match[2].replace(/!important/i, "").trim());
  }
  return props;
}

function resolveVar(value, props, depth = 0) {
  if (depth > 8) return value;
  return value.replace(/var\(\s*(--[\w-]+)\s*(?:,\s*([^()]*(?:\([^()]*\)[^()]*)*))?\)/g, (_, name, fallback) => {
    const found = props.get(name);
    if (found) return resolveVar(found, props, depth + 1);
    return fallback ? resolveVar(fallback.trim(), props, depth + 1) : "";
  });
}

const PAIRS = [
  ["--ink", "--paper", 4.5],
  ["--soft", "--paper", 4.5],
  ["--muted", "--paper", 4.5],
  ["--accent", "--paper", 4.5],
  ["--heading-ink", "--paper", 4.5],
  ["--on-accent", "--accent-800", 4.5],
  ["--on-accent", "--band-bg", 3.0],
];

/**
 * Audit the semantic pairs in a stylesheet. Returns ratios and human-readable
 * warnings; callers print them. Nothing here throws.
 */
export function auditTheme(css) {
  const props = customProperties(css);
  const ratios = [];
  const warnings = [];
  for (const [fgName, bgName, threshold] of PAIRS) {
    const fgValue = resolveVar(`var(${fgName})`, props);
    const bgValue = resolveVar(`var(${bgName})`, props);
    const fg = parseColour(fgValue);
    const bg = parseColour(bgValue);
    if (!fg || !bg) continue;
    const ratio = contrast(fg.rgb, bg.rgb);
    const row = {
      foreground: fgName,
      background: bgName,
      ratio: Math.round(ratio * 10) / 10,
      threshold,
      pass: ratio >= threshold,
    };
    ratios.push(row);
    if (!row.pass) {
      warnings.push(
        `${fgName} on ${bgName} is ${row.ratio}:1 (needs ${threshold}:1). ` +
          `Raise the lightness contrast or use the darker ramp step for text.`,
      );
    }
  }
  return { ratios, warnings };
}

async function main() {
  const args = process.argv.slice(2);
  const files = args.filter((a) => !a.startsWith("-"));
  if (!args.includes("--audit") || files.length === 0) {
    process.stdout.write(
      "usage: colors.mjs --audit <stylesheet.css ...>\n" +
        "       audits --ink/--paper, --soft/--paper, --accent/--paper and the rest\n",
    );
    process.exit(args.includes("--help") ? 0 : 2);
  }
  const css = [colorsCss(), ...files.map((f) => readFileSync(f, "utf8"))].join("\n");
  const { ratios, warnings } = auditTheme(css);
  for (const row of ratios) {
    process.stdout.write(
      `${row.pass ? "pass" : "WARN"}  ${row.foreground} on ${row.background}: ` +
        `${row.ratio}:1 (min ${row.threshold})\n`,
    );
  }
  for (const warning of warnings) process.stdout.write(`colour: ${warning}\n`);
  process.exit(warnings.length ? 1 : 0);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((error) => {
    process.stderr.write(`${error.message}\n`);
    process.exit(1);
  });
}
