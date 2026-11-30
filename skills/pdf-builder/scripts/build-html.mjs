#!/usr/bin/env node
/**
 * Build a page-level HTML document against the design system.
 *
 * Templates are HTML, not Markdown: they need a real page model for covers,
 * spreads and figures. This script inlines the design system, copies the fonts
 * beside the document (so Chromium embeds CID TrueType), and calls Vivliostyle.
 *
 *   node scripts/build-html.mjs templates/report/template.html --theme editorial
 *   node scripts/build-html.mjs templates/report -o out/report.pdf
 */

import { spawn } from "node:child_process";
import { cpSync, existsSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { basename, dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

import { assertInPalette, paletteCss } from "./palette.mjs";
import { fontCss, resolveFont } from "./fonts.mjs";

const SKILL = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const THEMES = join(SKILL, "design-system", "themes");
const ROOT = resolve(SKILL, "..", "..");
const DEFAULT_THEME = "swiss";

function parseArgs(argv) {
  const o = { input: null, out: null, theme: DEFAULT_THEME, paper: "A4", browser: null, font: null, fontDir: null, offline: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "-o" || a === "--out") o.out = argv[++i];
    else if (a === "--theme") o.theme = argv[++i];
    else if (a === "--paper") o.paper = argv[++i];
    else if (a === "--browser") o.browser = argv[++i];
    else if (a === "--font") o.font = argv[++i];
    else if (a === "--font-dir") o.fontDir = argv[++i];
    else if (a === "--offline") o.offline = true;
    else if (!a.startsWith("-")) o.input = a;
  }
  return o;
}

function run(cmd, args, cwd) {
  return new Promise((res, rej) => {
    const p = spawn(cmd, args, { cwd, stdio: ["ignore", "inherit", "inherit"] });
    p.on("error", rej);
    p.on("close", (code) => (code === 0 ? res() : rej(new Error(`${cmd} exited ${code}`))));
  });
}

async function main() {
  const o = parseArgs(process.argv.slice(2));
  if (!o.input) {
    console.error("usage: build-html.mjs <file.html | directory> [--theme name] [-o out.pdf]");
    process.exit(2);
  }
  const input = resolve(o.input);
  if (!existsSync(input)) {
    console.error(`no such path: ${input}`);
    process.exit(2);
  }
  const dir = statSync(input).isDirectory() ? input : dirname(input);
  const pick = (names) => names.map((n) => join(dir, n)).find(existsSync);
  const htmlPath = statSync(input).isDirectory() ? pick(["template.html", "document.html", "index.html"]) : input;
  if (!htmlPath || !existsSync(htmlPath)) {
    console.error(`no template.html, document.html or index.html in ${dir}`);
    process.exit(2);
  }
  if (!existsSync(join(THEMES, o.theme))) {
    console.error(`unknown theme "${o.theme}"`);
    process.exit(2);
  }

  const stem = basename(dir);
  const tmpHtml = join(dir, `.build-${stem}.html`);
  const fontDirName = `.build-${stem}-fonts`;
  const font = await resolveFont({
    name: o.font || "fira",
    dir: o.fontDir || null,
    offline: o.offline,
  });
  for (const warning of font.warnings) console.warn(`font: ${warning}`);
  cpSync(font.dir, join(dir, fontDirName), { recursive: true });

  const localCss = ["template.css", "document.css", "style.css"]
    .map((n) => join(dir, n))
    .find(existsSync);
  const css = [
    paletteCss(),
    fontCss(font, fontDirName + "/"),
    readFileSync(join(SKILL, "design-system", "base.css"), "utf8"),
    readFileSync(join(THEMES, o.theme, "theme.css"), "utf8"),
    existsSync(localCss ?? "") ? readFileSync(localCss, "utf8") : "",
  ]
    .join("\n")
    // Fonts sit beside the document to stay same-origin (CID TrueType).
    .replaceAll("__SKILL_ROOT__", ".");
  assertInPalette(css, `${basename(dir)} with theme ${o.theme}`);

  const html = readFileSync(htmlPath, "utf8");
  const withCss = html.includes("</head>")
    ? html.replace("</head>", `<style>\n${css}\n</style>\n</head>`)
    : `<style>\n${css}\n</style>\n` + html;

  const out = resolve(
    o.out || join(ROOT, "out", "pdf-builder", `${stem}-${o.theme}.pdf`),
  );

  try {
    writeFileSync(tmpHtml, withCss, "utf8");
    const cli = join(SKILL, "node_modules", ".bin", "vivliostyle");
    const args = [
      "build", tmpHtml, "-o", out,
      "-s", o.paper,
      "--title", (html.match(/<title>([^<]*)<\/title>/i) || [, stem])[1],
      "--author", (html.match(/name="author" content="([^"]*)"/i) || [, ""])[1],
      "--language", (html.match(/<html[^>]*lang="([^"]*)"/i) || [, "en"])[1],
      "--log-level", "info",
    ];
    if (o.browser) args.push("--executable-browser", o.browser);
    await run(cli, args, dir);
  } finally {
    rmSync(tmpHtml, { force: true });
    rmSync(join(dir, fontDirName), { recursive: true, force: true });
  }
  console.log(`\n${out}\ntheme: ${o.theme}`);
}

main().catch((err) => {
  console.error(err.message);
  process.exit(1);
});
