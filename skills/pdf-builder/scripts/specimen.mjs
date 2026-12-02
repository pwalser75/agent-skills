#!/usr/bin/env node
/**
 * Render the design specimen for one or more themes, then build preview sheets.
 *
 *   node scripts/specimen.mjs                 # every theme
 *   node scripts/specimen.mjs --themes editorial,swiss
 *   node scripts/specimen.mjs --out out/pdf-builder
 */

import { spawn } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

import { auditTheme, colorsCss } from "./colors.mjs";
import { fontCss, resolveFonts, stageFonts, themePacks } from "./fonts.mjs";
import { runVivliostyle } from "./engine.mjs";

const SKILL = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const ROOT = resolve(SKILL, "..", "..");
const THEMES = join(SKILL, "design-system", "themes");
const PYTHON = process.env.PDF_PYTHON || "python3";

function args() {
  const o = { themes: null, out: join(ROOT, "out", "pdf-builder"), preview: true, font: null, fontDir: null, offline: false };
  const argv = process.argv.slice(2);
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--themes") o.themes = argv[++i].split(",").map((s) => s.trim()).filter(Boolean);
    else if (argv[i] === "--out") o.out = resolve(argv[++i]);
    else if (argv[i] === "--no-preview") o.preview = false;
    else if (argv[i] === "--font") o.font = argv[++i];
    else if (argv[i] === "--font-pack") o.font = argv[++i];
    else if (argv[i] === "--font-dir") o.fontDir = argv[++i];
    else if (argv[i] === "--offline") o.offline = true;
  }
  if (!o.themes) {
    o.themes = readdirSync(THEMES, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name);
  }
  return o;
}

function run(cmd, argv, cwd) {
  return new Promise((res, rej) => {
    const p = spawn(cmd, argv, { cwd, stdio: ["ignore", "inherit", "inherit"] });
    p.on("error", rej);
    p.on("close", (code) => (code === 0 ? res() : rej(new Error(`${cmd} exited ${code}`))));
  });
}

function inlineCss(theme, font, fontDirName) {
  const base = readFileSync(join(SKILL, "design-system", "base.css"), "utf8");
  const themePath = join(THEMES, theme, "theme.css");
  const themeCss = existsSync(themePath) ? readFileSync(themePath, "utf8") : "";
  // The temporary document sits at the skill root, so relative asset URLs work
  // and the fonts stay same-origin (Chromium would embed file:// fonts as Type 3).
  const text =
    colorsCss() + "\n" + fontCss(font, fontDirName + "/") + "\n" +
    (base + "\n" + themeCss).replaceAll("__SKILL_ROOT__", ".");
  const audit = auditTheme(text);
  for (const warning of audit.warnings) console.warn(`colour: ${warning}`);
  return text;
}

async function main() {
  const o = args();
  mkdirSync(o.out, { recursive: true });

  // The specimen renders every theme; resolve the union of the packs they ask
  // for, so the serif theme never renders with a synthesised face.
  const packs = new Set(o.font ? String(o.font).split(",") : []);
  if (!o.font) {
    for (const theme of o.themes) {
      for (const pack of (await themePacks(join(THEMES, theme))) ?? ["fira"]) packs.add(pack);
    }
    packs.add("fira");
  }
  const font = await resolveFonts({
    packs: [...packs],
    dir: o.fontDir || null,
    offline: o.offline,
  });
  for (const warning of font.warnings) console.warn(`font: ${warning}`);
  const fontDirName = ".specimen-fonts";
  stageFonts(font, join(SKILL, fontDirName));

  const source = readFileSync(join(SKILL, "design-system", "specimen.html"), "utf8");
  const built = [];

  for (const theme of o.themes) {
    if (!existsSync(join(THEMES, theme))) {
      console.error(`unknown theme "${theme}"`);
      process.exit(2);
    }
    const tmp = join(SKILL, `.specimen-${theme}.html`);
    const pdf = join(o.out, `specimen-${theme}.pdf`);
    writeFileSync(
      tmp,
      source.replace("</head>", `<style>\n${inlineCss(theme, font, fontDirName)}\n</style>\n</head>`),
      "utf8",
    );
    try {
      await runVivliostyle(
        ["build", tmp, "-o", pdf, "--title", "PDF Builder — design specimen",
         "--author", "pdf-builder", "--language", "en", "--log-level", "info"],
        SKILL,
        { offline: o.offline },
      );
    } finally {
      rmSync(tmp, { force: true });
    }
    built.push({ theme, pdf });
    console.log(`specimen  ${pdf}`);
  }

  rmSync(join(SKILL, fontDirName), { recursive: true, force: true });

  if (o.preview) {
    for (const { pdf } of built) {
      try {
        await run(PYTHON, [join(SKILL, "scripts", "preview.py"), pdf, "--out", o.out, "--grey"], SKILL);
      } catch {
        console.warn(
          `preview skipped for ${pdf}: install pillow (pip install -r scripts/requirements.txt) ` +
            `or set PDF_PYTHON to an interpreter that has it.`,
        );
      }
    }
  }
}

main().catch((err) => {
  console.error(err.message);
  process.exit(1);
});
