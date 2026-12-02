#!/usr/bin/env node
/**
 * Markdown -> designed PDF.
 *
 * A thin seam over Vivliostyle: resolve the theme, expand the skill's
 * directives into semantic HTML, add the masthead/cover/contents, and call
 * `vivliostyle build`. Editorial decisions live in design-system/ and
 * references/; this file only wires them to VFM.
 *
 *   node scripts/render.mjs report.md -o report.pdf --theme editorial
 *   node scripts/render.mjs brief.md --theme ink --accent "#183a5b"
 *   node scripts/render.mjs guide.md -o guide.pdf --touch   # bleed + crop marks
 */

import { cpSync, existsSync, readFileSync, readdirSync, rmSync, watchFile, writeFileSync } from "node:fs";
import { basename, dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { spawn } from "node:child_process";

import { auditTheme, colorsCss } from "./colors.mjs";
import { fontCss, resolveFonts, stageFonts, themePacks } from "./fonts.mjs";
import { runVivliostyle } from "./engine.mjs";
import { paperCss, paperGeometry } from "./paper.mjs";

const SKILL = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const THEMES = join(SKILL, "design-system", "themes");
const DEFAULT_THEME = "ink";

/* ------------------------------------------------------------------ args */

function parseArgs(argv) {
  const opts = { theme: null, output: null, accent: null, paper: null, orientation: null, browser: null, font: null, fontDir: null, offline: false, touch: false, toc: false, watch: false, help: false };
  const rest = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "-h" || a === "--help") opts.help = true;
    else if (a === "-o" || a === "--output") opts.output = argv[++i];
    else if (a === "--theme" || a === "--style") opts.theme = argv[++i];
    else if (a === "--accent") opts.accent = argv[++i];
    else if (a === "--paper") opts.paper = argv[++i];
    else if (a === "--orientation") opts.orientation = argv[++i];
    else if (a === "--browser") opts.browser = argv[++i];
    else if (a === "--font" || a === "--font-pack") opts.font = argv[++i];
    else if (a === "--font-dir") opts.fontDir = argv[++i];
    else if (a === "--offline") opts.offline = true;
    else if (a === "--touch") opts.touch = true;
    else if (a === "--toc") opts.toc = true;
    else if (a === "--watch") opts.watch = true;
    else rest.push(a);
  }
  return { opts, input: rest[0] };
}

const themes = () =>
  existsSync(THEMES)
    ? readdirSync(THEMES, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name)
    : [];

/* ------------------------------------------------------------ frontmatter */

function frontmatter(text) {
  const meta = {};
  if (!text.startsWith("---\n")) return { meta, body: text };
  const end = text.indexOf("\n---", 4);
  if (end === -1) return { meta, body: text };
  for (const line of text.slice(4, end).split("\n")) {
    const m = /^([A-Za-z][\w-]*):\s*(.*)$/.exec(line);
    if (!m) continue;
    let v = m[2].trim();
    if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"))) {
      v = v.slice(1, -1);
    }
    meta[m[1].toLowerCase()] = v;
  }
  return { meta, body: text.slice(end + 4).replace(/^\n+/, "") };
}

const truthy = (v) => /^(1|true|yes|on)$/i.test(String(v ?? ""));

/* -------------------------------------------------------------- directives */

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const inline = (s) =>
  esc(s)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)/g, "<em>$1</em>");
const plain = (s) => s.replace(/!\[(.*?)\]\(.*?\)/g, "$1").replace(/\[(.+?)\]\(.*?\)/g, "$1").replace(/[`*_]/g, "").trim();

const CALLOUTS = {
  note: "Note",
  info: "Note",
  tip: "Tip",
  warning: "Warning",
  danger: "Warning",
  takeaway: "Key takeaway",
};

function directive(kind, lines) {
  const body = lines.map((l) => l.trim()).filter(Boolean);
  const rows = body.map((l) => l.split("|").map((p) => p.trim()));

  if (CALLOUTS[kind]) {
    const text = body.filter((l) => !l.startsWith("|")).map(inline).join(" ");
    return `<aside class="callout callout-${kind}"><p class="callout-label">${CALLOUTS[kind]}</p><p>${text}</p></aside>`;
  }
  if (kind === "statement" || kind === "quote") {
    return `<blockquote class="pullquote">${inline(body.join(" "))}</blockquote>`;
  }
  if (kind === "stats") {
    const cells = rows
      .filter((r) => r.length >= 2)
      .map((r) => `<div class="stat"><b>${esc(r[0])}</b><span>${inline(r[1])}</span></div>`);
    return `<div class="stats">${cells.join("")}</div>`;
  }
  if (kind === "bars") {
    const bars = rows
      .filter((r) => r.length >= 3)
      .map((r) => {
        const n = Math.max(0, Math.min(100, parseFloat(r[1].replace(/[^0-9.]/g, "")) || 0));
        return `<div class="bar-row"><span>${inline(r[0])}</span><span class="track"><i style="width:${n}%"></i></span><b>${inline(r[2])}</b></div>`;
      });
    return `<div class="bars">${bars.join("")}</div>`;
  }
  if (kind === "swatches") {
    const sw = rows
      .filter((r) => r.length >= 3)
      .map(
        (r) =>
          `<div class="swatch-item"><div class="swatch" style="background:${esc(r[0])}"><span>${esc(r[0])}</span></div>` +
          `<div class="swatch-name">${inline(r[1])}</div><div class="swatch-role">${inline(r[2])}</div></div>`,
      );
    return `<div class="swatches">${sw.join("")}</div>`;
  }
  if (kind === "spec" || kind === "facts") {
    // Groups start with "Group: Name"; each row is "Label | Value".
    const groups = [];
    let current = { name: null, rows: [] };
    for (const line of body) {
      const heading = /^(?:group|section)\s*:\s*(.+)$/i.exec(line);
      if (heading) {
        if (current.name || current.rows.length) groups.push(current);
        current = { name: heading[1], rows: [] };
      } else {
        const cells = line.split("|");
        if (cells.length >= 2) current.rows.push(cells);
      }
    }
    if (current.name || current.rows.length) groups.push(current);
    return (
      `<div class="spec-sheet">` +
      groups
        .map(
          (group) =>
            `<section class="spec-group">${group.name ? `<h3>${inline(group.name)}</h3>` : ""}<dl>` +
            group.rows
              .map(
                (r) =>
                  `<div class="spec-row"><dt>${inline(r[0])}</dt>` +
                  `<dd>${inline(r.slice(1).join(" | "))}</dd></div>`,
              )
              .join("") +
            `</dl></section>`,
        )
        .join("") +
      `</div>`
    );
  }
  if (kind === "specimen") {
    const [glyph = "Aa", family = "", ...note] = body;
    return (
      `<div class="specimen"><span class="specimen-glyph">${esc(glyph)}</span>` +
      `<span class="specimen-family">${esc(family)}</span></div>` +
      (note.length ? `<p class="note">${inline(note.join(" "))}</p>` : "")
    );
  }
  return "";
}

/* ----------------------------------------------------------------- slugs */

const slugify = (text) =>
  plain(text)
    .toLowerCase()
    .replace(/[^a-z0-9\s-]/g, "")
    .trim()
    .replace(/\s+/g, "-") || "section";

/* ----------------------------------------------------------- expansion --- */

function expand(markdown) {
  const src = markdown.split("\n");
  const out = [];
  const headings = [];
  const used = new Set();

  for (let i = 0; i < src.length; i++) {
    const line = src[i];

    const d = /^:::+\s*([a-z][\w-]*)\s*$/.exec(line.trim());
    if (d) {
      const buf = [];
      i++;
      while (i < src.length && !/^:::+\s*$/.test(src[i].trim())) buf.push(src[i++]);
      out.push("", directive(d[1], buf), "");
      continue;
    }

    const h = /^(#{1,3})\s+(.+?)\s*$/.exec(line);
    if (h && !h[2].endsWith("}")) {
      const level = h[1].length;
      let id = slugify(h[2]);
      let n = 1;
      while (used.has(id)) id = `${slugify(h[2])}-${n++}`;
      used.add(id);
      headings.push({ level, text: plain(h[2]), id });
      out.push(`${h[1]} ${h[2]} {#${id}}`);
      continue;
    }
    out.push(line);
  }
  return { markdown: out.join("\n"), headings };
}

/* ------------------------------------------------------------- chrome ---- */

function cover(meta) {
  const kicker = meta.kicker || meta.subtitle || "";
  const title = meta.title || "Untitled";
  const metaLine = [meta.author, meta.date].filter(Boolean).join(" · ");
  return (
    `<section class="cover">` +
    `<p class="cover-kicker">${esc(kicker)}</p>` +
    `<h1 class="cover-title">${esc(title)}</h1>` +
    `<p class="cover-meta">${esc(metaLine)}</p>` +
    `</section>\n\n`
  );
}

function masthead(meta) {
  const line = [meta.author, meta.date].filter(Boolean).join(" · ");
  return (
    `<header class="masthead"><span class="masthead-title">${esc(meta.title || "")}</span>` +
    `<span>${esc(line)}</span></header>\n\n`
  );
}

function toc(headings) {
  const items = headings
    .map((h) => `<li class="l${h.level}"><a href="#${h.id}">${esc(h.text)}</a></li>`)
    .join("");
  return `<nav class="toc"><h1 class="toc-title">Contents</h1><ol>${items}</ol></nav>\n\n`;
}

/* VFM reads its own frontmatter. Only the keys it understands belong here;
   the skill's keys (theme, toc, cover) are consumed above. */
function vfmHeader(meta) {
  const lines = ["---", `title: ${JSON.stringify(meta.title || "Untitled")}`];
  if (meta.author) lines.push(`author: ${JSON.stringify(meta.author)}`);
  lines.push(`lang: ${JSON.stringify(meta.lang || meta.language || "en")}`);
  lines.push("vfm:", "  footnote: gcpm", "---", "");
  return lines.join("\n");
}

/* ------------------------------------------------------------------ build */

function css(theme, accent, font, fontDirRel, geometry) {
  const base = readFileSync(join(SKILL, "design-system", "base.css"), "utf8");
  const themePath = join(THEMES, theme, "theme.css");
  const themeCss = existsSync(themePath) ? readFileSync(themePath, "utf8") : "";
  // Fonts must be served from the document's own origin. Chromium embeds
  // file:// fonts as Type 3; same-origin TTFs stay CID TrueType.
  const localise = (s) => s.replaceAll("__SKILL_ROOT__", pathToFileURL(SKILL).href);
  let text =
    colorsCss() + "\n" + fontCss(font, fontDirRel + "/") + "\n" +
    localise(base) + "\n" + localise(themeCss);
  if (accent) text += `\n:root { --accent: ${accent}; }\n`;
  text += `\n${paperCss(geometry)}\n`;
  const audit = auditTheme(text);
  for (const warning of audit.warnings) console.warn(`colour: ${warning}`);
  return text;
}

async function runOnce(argv) {
  const { opts, input } = parseArgs(argv);
  if (opts.help || !input) {
    process.stdout.write(
      `usage: render.mjs <input.md> [-o out.pdf] [--theme name] [--accent #hex]\n` +
        `                  [--paper A4] [--browser /path/to/chrome] [--font-pack fira,serif]\n` +
        `                  [--font-dir DIR] [--offline] [--toc] [--touch] [--watch] [--help]\n\n` +
        `themes: ${themes().map((t) => (t === DEFAULT_THEME ? `${t} (default)` : t)).join(", ")}\n`,
    );
    process.exit(opts.help ? 0 : 2);
  }
  if (input === "-") {
    console.error("render.mjs needs a file, not stdin: VFM resolves images relative to the source.");
    process.exit(2);
  }

  const src = resolve(input);
  if (!existsSync(src)) {
    console.error(`no such file: ${src}`);
    process.exit(2);
  }

  const { meta, body } = frontmatter(readFileSync(src, "utf8"));
  const theme = opts.theme || meta.theme || DEFAULT_THEME;
  if (!existsSync(join(THEMES, theme))) {
    console.error(`unknown theme "${theme}"; available: ${themes().join(", ")}`);
    process.exit(2);
  }

  const { markdown, headings } = expand(body);
  const wantsToc = opts.toc || truthy(meta.toc);
  const hasCover = truthy(meta.cover);

  const chrome = hasCover ? cover(meta) : wantsToc && headings.length ? toc(headings) : masthead(meta);

  const output = resolve(opts.output || src.replace(/\.md$/i, "") + ".pdf");
  const geometry = paperGeometry(
    meta.paper || opts.paper || "A4",
    opts.orientation || meta.orientation,
  );

  // VFM resolves relative assets from the Markdown file, so the expanded
  // source must live beside the original.
  const dir = dirname(src);
  const stem = basename(src, ".md");
  const tmpMd = join(dir, `.build-${stem}-${process.pid}.md`);
  const tmpCss = join(dir, `.build-${stem}-${process.pid}.css`);
  const fontDirName = `.build-${stem}-${process.pid}-fonts`;
  const fontDir = join(dir, fontDirName);

  const packs = opts.font
    ? String(opts.font).split(",")
    : meta.font
      ? String(meta.font).split(",")
      : (await themePacks(join(THEMES, theme))) ?? ["fira"];
  const font = await resolveFonts({ packs, dir: opts.fontDir || null, offline: opts.offline });
  for (const warning of font.warnings) console.warn(`font: ${warning}`);
  // Copy the resolved faces beside the document so they share its origin.
  stageFonts(font, fontDir);

  writeFileSync(tmpMd, vfmHeader(meta) + chrome + markdown, "utf8");
  writeFileSync(tmpCss, css(theme, opts.accent || meta.accent || null, font, fontDirName, geometry), "utf8");

  const args = [
    "build",
    tmpMd,
    "-o",
    output,
    "--style",
    tmpCss,
    "-s",
    geometry.cli,
    "--title",
    meta.title || basename(src, ".md"),
    "--language",
    meta.lang || meta.language || "en",
    "--log-level",
    "info",
  ];
  if (meta.author) args.push("--author", meta.author);
  if (opts.touch || truthy(meta.bleed)) args.push("-m", "--bleed", meta.bleed || "3mm");
  if (opts.browser || meta.browser) args.push("--executable-browser", opts.browser || meta.browser);

  // The working directory must be the source directory so Vivliostyle serves
  // (and resolves) the document's assets.
  try {
    await runVivliostyle(args, dir, { offline: opts.offline });
  } finally {
    rmSync(tmpMd, { force: true });
    rmSync(tmpCss, { force: true });
    rmSync(fontDir, { recursive: true, force: true });
  }

  console.log(
    `\n${output}\ntheme: ${theme} · paper: ${geometry.name} ${geometry.orientation}` +
      `${wantsToc ? " · toc" : ""}`,
  );
}

async function main() {
  const argv = process.argv.slice(2);
  const watch = argv.includes("--watch");
  const clean = argv.filter((a) => a !== "--watch");
  await runOnce(clean);

  if (!watch) return;
  const { input } = parseArgs(clean);
  if (!input || input === "-") return;
  const src = resolve(input);
  const dir = dirname(src);
  let timer = null;
  const rebuild = () => {
    clearTimeout(timer);
    timer = setTimeout(() => {
      console.log(`\n— rebuilt from ${basename(src)} —`);
      const child = spawn(process.execPath, [fileURLToPath(import.meta.url), ...clean], {
        stdio: "inherit",
      });
      child.on("close", (code) => {
        if (code !== 0) console.error(`build exited ${code}`);
      });
    }, 350);
  };
  const assets = readdirSync(dir, { withFileTypes: true })
    .filter((d) => d.isFile() && /\.(png|jpe?g|svg|webp|gif)$/i.test(d.name))
    .map((d) => join(dir, d.name));
  for (const file of [src, ...assets]) watchFile(file, { interval: 300 }, rebuild);
  console.log(`watching ${basename(src)}${assets.length ? ` and ${assets.length} image(s)` : ""} — Ctrl-C to stop`);
  process.on("SIGINT", () => process.exit(0));
}

main().catch((err) => {
  console.error(err.message);
  process.exit(1);
});
