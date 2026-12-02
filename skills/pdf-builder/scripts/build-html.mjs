#!/usr/bin/env node
/**
 * Build a page-level HTML document against the design system.
 *
 * Templates are HTML, not Markdown: they need a real page model for covers,
 * spreads and figures. This script inlines the palette, base.css and the theme,
 * stages the fonts beside the document (so Chromium embeds CID TrueType), and
 * renders with Vivliostyle — or, for a hand-composed fixed-page layout, with
 * plain Chromium (`--engine chromium`).
 *
 * Local CSS is picked up automatically, in this order, from the document's
 * directory: template.css, document.css, style.css, print.css.
 *
 *   node scripts/build-html.mjs templates/report/template.html --theme editorial
 *   node scripts/build-html.mjs brief --theme editorial-serif --engine chromium
 *   node scripts/build-html.mjs brief --watch
 */

import { existsSync, readdirSync, readFileSync, rmSync, statSync, watchFile, writeFileSync } from "node:fs";
import { basename, dirname, extname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

import { auditTheme, colorsCss } from "./colors.mjs";
import { fontCss, resolveFonts, stageFonts, themePacks } from "./fonts.mjs";
import { findChromium, runChromium, runVivliostyle } from "./engine.mjs";
import { paperCss, paperGeometry } from "./paper.mjs";

const SKILL = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const THEMES = join(SKILL, "design-system", "themes");
const DEFAULT_THEME = "ink";

const LOCAL_CSS = ["template.css", "document.css", "style.css", "print.css"];

function parseArgs(argv) {
  const o = {
    input: null, out: null, theme: null, paper: null, orientation: null, browser: null,
    font: null, fontDir: null, offline: false, engine: "vivliostyle", watch: false, help: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "-h" || a === "--help") o.help = true;
    else if (a === "-o" || a === "--out" || a === "--output") o.out = argv[++i];
    else if (a === "--theme" || a === "--style") o.theme = argv[++i];
    else if (a === "--paper") o.paper = argv[++i];
    else if (a === "--orientation") o.orientation = argv[++i];
    else if (a.startsWith("--orientation=")) o.orientation = a.split("=", 1)[1];
    else if (a === "--browser") o.browser = argv[++i];
    else if (a === "--font-pack" || a === "--font") o.font = argv[++i];
    else if (a === "--font-dir") o.fontDir = argv[++i];
    else if (a === "--engine") o.engine = argv[++i];
    else if (a === "--offline") o.offline = true;
    else if (a === "--watch") o.watch = true;
    else if (!a.startsWith("-")) o.input = a;
  }
  return o;
}

function usage() {
  return (
    `usage: build-html.mjs <file.html | directory> [options]\n\n` +
    `  --theme NAME         theme id (default: ${DEFAULT_THEME})\n` +
    `  --engine NAME        vivliostyle (default) or chromium (fixed pages)\n` +
    `  --paper SIZE         A4 (default), A5, Letter, 16:9, or "210mm,297mm"\n` +
    `  --orientation NAME   portrait or landscape\n` +
    `  -o, --out FILE       output path (default: beside the input)\n` +
    `  --font-pack LIST     fira, serif, or "fira,serif" (default: the theme's packs)\n` +
    `  --font-dir DIR       use a local family instead of a pack\n` +
    `  --browser PATH       Chromium/Chrome binary (both engines)\n` +
    `  --offline            never download fonts or the CLI\n` +
    `  --watch              rebuild when the document or its CSS changes\n`
  );
}

async function build(o, input, htmlPath, dir) {
  const html = readFileSync(htmlPath, "utf8");
  const meta = (name) => {
    const match = new RegExp(`<meta\\s+name=["']${name}["']\\s+content=["']([^"']*)["']`, "i").exec(html);
    return match ? match[1] : null;
  };
  // The source can remember its own build settings, so a revision is one command.
  const theme = o.theme || meta("pdf-theme") || DEFAULT_THEME;
  const paper = o.paper || meta("pdf-paper") || "A4";
  const orientation = o.orientation || meta("pdf-orientation") || null;
  if (!existsSync(join(THEMES, theme))) {
    throw new Error(`unknown theme "${theme}"; available: ${themes().join(", ")}`);
  }
  const stem = statSync(input).isDirectory() ? basename(dir) : basename(htmlPath, extname(htmlPath));
  const token = `${process.pid}`;
  const tmpHtml = join(dir, `.build-${stem}-${token}.html`);
  const fontDirName = `.build-${stem}-${token}-fonts`;
  const fontDir = join(dir, fontDirName);

  const fromTheme = (await themePacks(join(THEMES, theme))) ?? ["lato"];
  const font = await resolveFonts({
    packs: o.font ? String(o.font).split(",") : fromTheme,
    dir: o.fontDir || null,
    offline: o.offline,
  });
  for (const warning of font.warnings) console.warn(`font: ${warning}`);

  const geometry = paperGeometry(paper, orientation);
  const localCss = LOCAL_CSS.map((n) => join(dir, n)).find(existsSync);
  const css = [
    colorsCss(),
    fontCss(font, fontDirName + "/"),
    readFileSync(join(SKILL, "design-system", "base.css"), "utf8"),
    readFileSync(join(THEMES, theme, "theme.css"), "utf8"),
    localCss ? readFileSync(localCss, "utf8") : "",
    paperCss(geometry),
  ]
    .join("\n")
    .replaceAll("__SKILL_ROOT__", ".");
  const audit = auditTheme(css);
  for (const warning of audit.warnings) console.warn(`colour: ${warning}`);
  if (localCss) console.log(`css: ${localCss}`);

  const withCss = html.includes("</head>")
    ? html.replace("</head>", `<style>\n${css}\n</style>\n</head>`)
    : `<style>\n${css}\n</style>\n` + html;

  const out = resolve(o.out || join(dir, `${stem}.pdf`));

  try {
    stageFonts(font, fontDir);
    writeFileSync(tmpHtml, withCss, "utf8");
    if (o.engine === "chromium") {
      if (!findChromium(o.browser)) throw new Error("no Chromium found; pass --browser /path/to/chrome");
      await runChromium({ input: tmpHtml, output: out, browser: o.browser });
      console.warn(
        "chromium: fixed-page mode — running heads, folios, bookmark outlines, " +
          "target-counter and footnotes are not rendered. Check every page for clipped text.",
      );
    } else {
      const args = [
        "build", tmpHtml, "-o", out,
        "-s", geometry.cli,
        "--title", (html.match(/<title>([^<]*)<\/title>/i) || [, stem])[1],
        "--author", (html.match(/name="author" content="([^"]*)"/i) || [, ""])[1],
        "--language", (html.match(/<html[^>]*lang="([^"]*)"/i) || [, "en"])[1],
        "--log-level", "info",
      ];
      if (o.browser) args.push("--executable-browser", o.browser);
      await runVivliostyle(args, dir, { offline: o.offline });
    }
  } finally {
    rmSync(tmpHtml, { force: true });
    rmSync(fontDir, { recursive: true, force: true });
  }
  console.log(
    `\n${out}\ntheme: ${theme} · engine: ${o.engine} · ` +
      `paper: ${geometry.name} ${geometry.orientation} · fonts: ${font.families.join("+")}`,
  );
  return out;
}

const themes = () =>
  existsSync(THEMES)
    ? readdirSync(THEMES, { withFileTypes: true })
        .filter((d) => d.isDirectory())
        .map((d) => d.name)
    : [];

async function main() {
  const o = parseArgs(process.argv.slice(2));
  if (o.help || !o.input) {
    process.stdout.write(usage());
    process.exit(o.help ? 0 : 2);
  }
  if (!["vivliostyle", "chromium"].includes(o.engine)) {
    console.error(`unknown engine "${o.engine}"; use vivliostyle or chromium`);
    process.exit(2);
  }
  const input = resolve(o.input);
  if (!existsSync(input)) {
    console.error(`no such path: ${input}`);
    process.exit(2);
  }
  const dir = statSync(input).isDirectory() ? input : dirname(input);
  const pick = (names) => names.map((n) => join(dir, n)).find(existsSync);
  const htmlPath = statSync(input).isDirectory()
    ? pick(["template.html", "document.html", "index.html"])
    : input;
  if (!htmlPath || !existsSync(htmlPath)) {
    console.error(`no template.html, document.html or index.html in ${dir}`);
    process.exit(2);
  }
  await build(o, input, htmlPath, dir);

  if (o.watch) {
    const assets = (() => {
      try {
        return readdirSync(dir, { withFileTypes: true })
          .filter((d) => d.isFile() && /\.(png|jpe?g|svg|webp|gif)$/i.test(d.name))
          .map((d) => join(dir, d.name));
      } catch {
        return [];
      }
    })();
    const watched = [htmlPath, ...LOCAL_CSS.map((n) => join(dir, n)).filter(existsSync), ...assets];
    let timer = null;
    let running = false;
    const rebuild = () => {
      clearTimeout(timer);
      timer = setTimeout(async () => {
        if (running) return;
        running = true;
        try {
          await build(o, input, htmlPath, dir);
        } catch (error) {
          console.error(error.message);
        } finally {
          running = false;
        }
      }, 350);
    };
    for (const file of watched) watchFile(file, { interval: 300 }, rebuild);
    console.log(`watching ${watched.length} file(s) — Ctrl-C to stop`);
    process.on("SIGINT", () => process.exit(0));
  }
}

main().catch((err) => {
  console.error(err.message);
  process.exit(1);
});
