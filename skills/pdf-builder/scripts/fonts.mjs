#!/usr/bin/env node
/**
 * Font acquisition.
 *
 * The skill ships no font files. A build asks this module for a family; the
 * module reuses a cached copy or downloads a pinned, checksummed pack. Fira is
 * the default because it is a modern humanist sans with real italics at every
 * weight, and because it is the family the design system was drawn for.
 *
 *   node scripts/fonts.mjs               # prefetch the default pack
 *   node scripts/fonts.mjs fira --print  # print the font directory
 *
 * Cache: $PDF_BUILDER_CACHE, else $XDG_CACHE_HOME/pdf-builder/fonts,
 * else ~/.cache/pdf-builder/fonts.
 */

import { createHash } from "node:crypto";
import { existsSync } from "node:fs";
import { mkdir, readFile, readdir, rename, rm, writeFile } from "node:fs/promises";
import { homedir } from "node:os";
import { basename, join, resolve } from "node:path";

const FIRA_BASE = "https://raw.githubusercontent.com/mozilla/Fira/4.202/ttf/";

/** Pinned packs. Every file has a sha256; a mismatch is a failed build, not a warning. */
export const PACKS = {
  fira: {
    label: "Fira Sans",
    licence: {
      url: "https://raw.githubusercontent.com/mozilla/Fira/4.202/LICENSE",
      sha256: "3d70884eedc6b82c9563e1848bc2a8189aacf1743e39d8fc4afb860c6da031a5",
      file: "OFL.txt",
    },
    files: [
      { name: "FiraSans-Regular.ttf", family: "sans", weight: 400, style: "normal", sha256: "a389cef71891df1232370fcebd7cfde5f74e741967070399adc91fd069b2094b" },
      { name: "FiraSans-Italic.ttf", family: "sans", weight: 400, style: "italic", sha256: "246d934f92e1c3c05284072097978e8a791c3107c0ad830d80cf7e2bc2e52aae" },
      { name: "FiraSans-Medium.ttf", family: "sans", weight: 500, style: "normal", sha256: "1fe7499bd5d53879025c7d3f1220ba975b820eb214176cfb7d9e423ec671f28d" },
      { name: "FiraSans-MediumItalic.ttf", family: "sans", weight: 500, style: "italic", sha256: "b03693dca8f61b47e0384ba04dd303189a23c957d6d7a47be6bfc5a65a6e0241" },
      { name: "FiraSans-SemiBold.ttf", family: "sans", weight: 600, style: "normal", sha256: "95386ec5d6fe6c9e670a61412a29b835e2911b2c263a1092f60c2a947ccc9211" },
      { name: "FiraSans-SemiBoldItalic.ttf", family: "sans", weight: 600, style: "italic", sha256: "e48e10778acb6e1974b977a7b6e41f5e75a67b782ffafb776e47d2cda9313435" },
      { name: "FiraSans-Bold.ttf", family: "sans", weight: 700, style: "normal", sha256: "12b632bf96ea4e760691f345ef7743c549ca387a018681e11094fcf6146244f1" },
      { name: "FiraSans-BoldItalic.ttf", family: "sans", weight: 700, style: "italic", sha256: "3edde006491de81cfb88b8af4a7a374016782351b7eb0206e989ae7206a2239c" },
      { name: "FiraMono-Regular.ttf", family: "mono", weight: 400, style: "normal", sha256: "8c86f2963208a353c3435e28ecb38a99ab68f14d7433ba00c1822cef9a9c1b44" },
      { name: "FiraMono-Bold.ttf", family: "mono", weight: 700, style: "normal", sha256: "2a28efd740e8da1da75d40ac79f0db4f60a0f1aead0b15ca16b4694a11b45fc6" },
    ],
  },
};

export const WEIGHTS = [400, 500, 600, 700];

export function cacheRoot() {
  if (process.env.PDF_BUILDER_CACHE) return resolve(process.env.PDF_BUILDER_CACHE);
  const xdg = process.env.XDG_CACHE_HOME;
  return join(xdg ? resolve(xdg) : join(homedir(), ".cache"), "pdf-builder", "fonts");
}

const sha256 = (buffer) => createHash("sha256").update(buffer).digest("hex");

async function download(url, destination, expected) {
  process.stderr.write(`font: fetching ${basename(destination)}\n`);
  const response = await fetch(url, { redirect: "follow" });
  if (!response.ok) throw new Error(`${response.status} ${response.statusText} for ${url}`);
  const buffer = Buffer.from(await response.arrayBuffer());
  const digest = sha256(buffer);
  if (expected && digest !== expected) {
    throw new Error(
      `checksum mismatch for ${basename(destination)}\n  expected ${expected}\n  got      ${digest}\n` +
        `Upstream changed. Nothing was written; update scripts/fonts.mjs with the new hash.`,
    );
  }
  const tmp = `${destination}.part`;
  await writeFile(tmp, buffer);
  await rename(tmp, destination);
}

async function ensureFile(dir, file, url, offline) {
  const destination = join(dir, file.name);
  if (existsSync(destination)) {
    const digest = sha256(await readFile(destination));
    if (!file.sha256 || digest === file.sha256) return;
    await rm(destination, { force: true });
  }
  if (offline) {
    throw new Error(
      `font file missing and --offline was requested: ${destination}\n` +
        `  curl -L ${url} -o ${destination}`,
    );
  }
  await download(url, destination, file.sha256);
}

/** Read a directory of TTFs and describe the faces by file name. */
async function describeDirectory(dir) {
  const files = (await readdir(dir)).filter((f) => /\.(ttf|otf)$/i.test(f));
  const faces = [];
  for (const name of files) {
    const m = /(Regular|Italic|Medium|MediumItalic|SemiBold|SemiBoldItalic|Bold|BoldItalic|Light|LightItalic|Black|BlackItalic)\.(ttf|otf)$/i.exec(name);
    if (!m) continue;
    const token = m[1].toLowerCase();
    const style = token.includes("italic") ? "italic" : "normal";
    const weightToken = token.replace("italic", "") || "regular";
    const weight =
      { regular: 400, light: 300, medium: 500, semibold: 600, bold: 700, black: 900 }[weightToken] ?? 400;
    const family = /mono|code/i.test(name) ? "mono" : "sans";
    faces.push({ name, family, weight, style });
  }
  return faces;
}

export function fontCss(font, urlPrefix = "") {
  return font.faces
    .map(
      (f) =>
        `@font-face { font-family: "${f.family === "mono" ? "Document Mono" : "Document Sans"}"; ` +
        `src: url("${urlPrefix}${f.name}") format("truetype"); ` +
        `font-weight: ${f.weight}; font-style: ${f.style}; }`,
    )
    .join("\n");
}

function checkCoverage(faces) {
  // Only the faces the design system actually asks for. Mono is used at 400 and
  // 700 only; sans needs all four weights in both styles, or Chromium fakes one.
  const needed = { sans: WEIGHTS, mono: [400, 700] };
  const missing = [];
  for (const [family, weights] of Object.entries(needed)) {
    if (!faces.some((f) => f.family === family)) continue;
    for (const weight of weights) {
      const styles = family === "mono" ? ["normal"] : ["normal", "italic"];
      for (const style of styles) {
        if (!faces.some((f) => f.family === family && f.weight === weight && f.style === style)) {
          missing.push(`${family} ${weight} ${style}`);
        }
      }
    }
  }
  return missing;
}

/**
 * Resolve a font source.
 * @returns {{ dir: string, css: string, family: string, warnings: string[] }}
 */
export async function resolveFont({ name = "fira", dir = null, offline = false } = {}) {
  const warnings = [];

  if (dir) {
    const local = resolve(dir.replace(/^~(?=\/)/, homedir()));
    if (!existsSync(local)) throw new Error(`no such font directory: ${local}`);
    const faces = await describeDirectory(local);
    if (!faces.length) throw new Error(`no usable .ttf/.otf files in ${local}`);
    const missing = checkCoverage(faces);
    if (missing.length) {
      warnings.push(
        `font directory ${local} lacks ${missing.join(", ")}; the browser will synthesise those faces, ` +
          `which Chromium may embed as Type 3.`,
      );
    }
    return { dir: local, faces, family: basename(local), warnings };
  }

  const pack = PACKS[name];
  if (!pack) {
    throw new Error(`unknown font pack "${name}"; available: ${Object.keys(PACKS).join(", ")}, or use --font-dir`);
  }
  const target = join(cacheRoot(), name);
  await mkdir(target, { recursive: true });

  for (const file of pack.files) {
    await ensureFile(target, file, FIRA_BASE + file.name, offline);
  }
  await ensureFile(
    target,
    { name: pack.licence.file, sha256: pack.licence.sha256 },
    pack.licence.url,
    offline,
  );

  const manifest = {
    pack: name,
    family: pack.label,
    source: FIRA_BASE,
    files: Object.fromEntries(pack.files.map((f) => [f.name, f.sha256])),
  };
  await writeFile(join(target, "manifest.json"), JSON.stringify(manifest, null, 2) + "\n");

  const faces = pack.files.map((f) => ({ name: f.name, family: f.family, weight: f.weight, style: f.style }));
  const missing = checkCoverage(faces);
  if (missing.length) warnings.push(`font pack ${name} lacks ${missing.join(", ")}`);
  return { dir: target, faces, family: pack.label, warnings };
}

async function main() {
  const args = process.argv.slice(2);
  const print = args.includes("--print");
  const offline = args.includes("--offline");
  const dirIndex = args.indexOf("--font-dir");
  const name = args.find((a) => !a.startsWith("-") && a !== args[dirIndex + 1]) ?? "fira";
  const font = await resolveFont({
    name,
    dir: dirIndex >= 0 ? args[dirIndex + 1] : null,
    offline,
  });
  for (const warning of font.warnings) process.stderr.write(`warning: ${warning}\n`);
  process.stdout.write(print ? `${font.dir}\n` : `${font.family}: ${font.dir}\n`);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((error) => {
    process.stderr.write(`${error.message}\n`);
    process.exit(1);
  });
}
