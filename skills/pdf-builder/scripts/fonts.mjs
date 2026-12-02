#!/usr/bin/env node
/**
 * Font acquisition.
 *
 * The skill ships no font files. A build asks this module for one or more
 * packs; each is reused from cache or downloaded from a pinned, checksummed
 * source. Packs carry roles, and the design system addresses them as
 * "Document Sans", "Document Serif" and "Document Mono":
 *
 *   lato    Lato sans (300–900 + italics) and Fira Mono — the default body
 *   fira    Fira Sans (400–700 + italics) and Fira Mono — technical body
 *   serif   Spectral (300–600 + italics) — display only, static faces
 *
 * A theme opts into extra packs with `"font_packs": ["lato", "serif"]` in
 * theme.json, or set `--font-pack lato,serif`. A theme that does not ask for
 * it never downloads it.
 *
 *   node scripts/fonts.mjs                  # prefetch the default pack
 *   node scripts/fonts.mjs serif --print    # print the font directory
 *
 * Cache: $PDF_BUILDER_CACHE, else $XDG_CACHE_HOME/pdf-builder/fonts,
 * else ~/.cache/pdf-builder/fonts.
 */

import { createHash } from "node:crypto";
import { cpSync, existsSync, mkdirSync } from "node:fs";
import { mkdir, readFile, readdir, rename, rm, writeFile } from "node:fs/promises";
import { homedir } from "node:os";
import { basename, join, resolve } from "node:path";

const FIRA_BASE = "https://raw.githubusercontent.com/mozilla/Fira/4.202/ttf/";
const LATO_BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl/lato/";
const SPECTRAL_BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl/spectral/";

/** Pinned packs. Every file has a sha256; a mismatch is a failed build, not a warning. */
export const PACKS = {
  lato: {
    label: "Lato",
    base: LATO_BASE,
    licence: {
      url: LATO_BASE + "OFL.txt",
      sha256: "74ba064d03f1f1c4a952da936c3eb71866c34404916734de3cae73b34357e59e",
      file: "OFL.txt",
    },
    // Lato has 300, 400, 700, 900. The 400 and 700 files are declared twice so
    // the system's 500/600 requests resolve to a real cut rather than synthesis.
    files: [
      { name: "Lato-Light.ttf", family: "sans", weight: "300", style: "normal", sha256: "cf2a774503baf418d584f49967bd160e1e03f087c13b25602f28024ec7788f08" },
      { name: "Lato-LightItalic.ttf", family: "sans", weight: "300", style: "italic", sha256: "700e6722fd14a10e7646347a6b14c486d4c364a373ba61c70e0b5ccee7811635" },
      { name: "Lato-Regular.ttf", family: "sans", weight: "400", style: "normal", sha256: "d636e4683231f931eda222d588e944d082bfd3bdba02f928bee461c0f185b251" },
      { name: "Lato-Regular.ttf", family: "sans", weight: "500", style: "normal", sha256: "d636e4683231f931eda222d588e944d082bfd3bdba02f928bee461c0f185b251" },
      { name: "Lato-Italic.ttf", family: "sans", weight: "400", style: "italic", sha256: "e399c44efe1387100531d26c7e4800c5d12251b890d6654a3098c7c679cb1786" },
      { name: "Lato-Italic.ttf", family: "sans", weight: "500", style: "italic", sha256: "e399c44efe1387100531d26c7e4800c5d12251b890d6654a3098c7c679cb1786" },
      { name: "Lato-Bold.ttf", family: "sans", weight: "600", style: "normal", sha256: "8a0aace75d33794eece4b28187bfc1df0bbd2888b5d8a56e01788c8d65d16be1" },
      { name: "Lato-Bold.ttf", family: "sans", weight: "700", style: "normal", sha256: "8a0aace75d33794eece4b28187bfc1df0bbd2888b5d8a56e01788c8d65d16be1" },
      { name: "Lato-BoldItalic.ttf", family: "sans", weight: "600", style: "italic", sha256: "62c1b7f0d2e74b45960154c3520efc337b553db0961bfdc950d5618334596cc8" },
      { name: "Lato-BoldItalic.ttf", family: "sans", weight: "700", style: "italic", sha256: "62c1b7f0d2e74b45960154c3520efc337b553db0961bfdc950d5618334596cc8" },
      { name: "Lato-Black.ttf", family: "sans", weight: "900", style: "normal", sha256: "808c62839c62dbce7de689af7603666fc7f8b81e0df537d8a5212c87580d4337" },
      { name: "Lato-BlackItalic.ttf", family: "sans", weight: "900", style: "italic", sha256: "3214f75bf96783a571bd25338c867c669e7c5e7c08a227f18a7b63766d6e6cbe" },
      { name: "FiraMono-Regular.ttf", family: "mono", weight: "400", style: "normal", sha256: "8c86f2963208a353c3435e28ecb38a99ab68f14d7433ba00c1822cef9a9c1b44" },
      { name: "FiraMono-Bold.ttf", family: "mono", weight: "700", style: "normal", sha256: "2a28efd740e8da1da75d40ac79f0db4f60a0f1aead0b15ca16b4694a11b45fc6" },
    ],
  },
  fira: {
    label: "Fira Sans",
    base: FIRA_BASE,
    licence: {
      url: "https://raw.githubusercontent.com/mozilla/Fira/4.202/LICENSE",
      sha256: "3d70884eedc6b82c9563e1848bc2a8189aacf1743e39d8fc4afb860c6da031a5",
      file: "OFL.txt",
    },
    files: [
      { name: "FiraSans-Regular.ttf", family: "sans", weight: "400", style: "normal", sha256: "a389cef71891df1232370fcebd7cfde5f74e741967070399adc91fd069b2094b" },
      { name: "FiraSans-Italic.ttf", family: "sans", weight: "400", style: "italic", sha256: "246d934f92e1c3c05284072097978e8a791c3107c0ad830d80cf7e2bc2e52aae" },
      { name: "FiraSans-Medium.ttf", family: "sans", weight: "500", style: "normal", sha256: "1fe7499bd5d53879025c7d3f1220ba975b820eb214176cfb7d9e423ec671f28d" },
      { name: "FiraSans-MediumItalic.ttf", family: "sans", weight: "500", style: "italic", sha256: "b03693dca8f61b47e0384ba04dd303189a23c957d6d7a47be6bfc5a65a6e0241" },
      { name: "FiraSans-SemiBold.ttf", family: "sans", weight: "600", style: "normal", sha256: "95386ec5d6fe6c9e670a61412a29b835e2911b2c263a1092f60c2a947ccc9211" },
      { name: "FiraSans-SemiBoldItalic.ttf", family: "sans", weight: "600", style: "italic", sha256: "e48e10778acb6e1974b977a7b6e41f5e75a67b782ffafb776e47d2cda9313435" },
      { name: "FiraSans-Bold.ttf", family: "sans", weight: "700", style: "normal", sha256: "12b632bf96ea4e760691f345ef7743c549ca387a018681e11094fcf6146244f1" },
      { name: "FiraSans-BoldItalic.ttf", family: "sans", weight: "700", style: "italic", sha256: "3edde006491de81cfb88b8af4a7a374016782351b7eb0206e989ae7206a2239c" },
      { name: "FiraMono-Regular.ttf", family: "mono", weight: "400", style: "normal", sha256: "8c86f2963208a353c3435e28ecb38a99ab68f14d7433ba00c1822cef9a9c1b44" },
      { name: "FiraMono-Bold.ttf", family: "mono", weight: "700", style: "normal", sha256: "2a28efd740e8da1da75d40ac79f0db4f60a0f1aead0b15ca16b4694a11b45fc6" },
    ],
  },
  serif: {
    label: "Spectral",
    base: SPECTRAL_BASE,
    licence: {
      url: SPECTRAL_BASE + "OFL.txt",
      sha256: "501d6ceca8e552630fe3aa9442b9a818565680a1a2f79f3fb8c13d6f309a9e98",
      file: "OFL.txt",
    },
    // Static faces, not a variable font: Chromium embeds variable instances as
    // Type 3, which the preflight rejects. 300 is the display weight.
    files: [
      { name: "Spectral-Light.ttf", family: "serif", weight: "300", style: "normal", sha256: "a2a530303d326473b69ab7863b879e9203ec747e51d5fa7c7b19e0e975e00740" },
      { name: "Spectral-LightItalic.ttf", family: "serif", weight: "300", style: "italic", sha256: "4cb424aeb1d6b822e9ce6213789afeabd403c6765fc7339e184c27ae4d6a6b01" },
      { name: "Spectral-Regular.ttf", family: "serif", weight: "400", style: "normal", sha256: "c89021dc20720c8d0dcf40b0b2f6e00c13665fa8041717f581396f51b8c78f5d" },
      { name: "Spectral-Italic.ttf", family: "serif", weight: "400", style: "italic", sha256: "7ec97244259db4008c4b1224c7914e5371c797c0044af9d85c2d761ba0e5f787" },
      { name: "Spectral-Medium.ttf", family: "serif", weight: "500", style: "normal", sha256: "f385bc588599c879112272711d4acecc126674009d747a27284f59e93a240e83" },
      { name: "Spectral-MediumItalic.ttf", family: "serif", weight: "500", style: "italic", sha256: "82388c41e76d6417ce9947418fa2cda1ed99f24d4ff295b2f05572178127663f" },
      { name: "Spectral-SemiBold.ttf", family: "serif", weight: "600", style: "normal", sha256: "5f86915a744832ecf6e4a17ab04bea091b9fa992ef5164ff65ae34c1da2fe94b" },
      { name: "Spectral-SemiBoldItalic.ttf", family: "serif", weight: "600", style: "italic", sha256: "46ad3a9f93b98dc2dbdeee265e76eb846c5be912aa8f09f42e3692706c6f563b" },
    ],
  },
};

export const ROLES = { sans: "Document Sans", mono: "Document Mono", serif: "Document Serif" };
export const DEFAULT_PACKS = ["lato"];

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
      { regular: "400", light: "300", medium: "500", semibold: "600", bold: "700", black: "900" }[weightToken] ?? "400";
    // A file names its role: mono/code, serif/display, or sans by default.
    const family = /mono|code/i.test(name) ? "mono" : /serif|display|slab/i.test(name) ? "serif" : "sans";
    faces.push({ name, family, weight, style, dir });
  }
  return faces;
}

export function fontCss(font, urlPrefix = "") {
  return font.faces
    .map(
      (f) =>
        `@font-face { font-family: "${ROLES[f.family] ?? ROLES.sans}"; ` +
        `src: url("${urlPrefix}${f.name}") format("truetype"); ` +
        `font-weight: ${f.weight}; font-style: ${f.style}; font-display: block; }`,
    )
    .join("\n");
}

/** Copy the resolved faces beside the document (same origin: CID TrueType, not Type 3). */
export function stageFonts(font, destination) {
  mkdirSync(destination, { recursive: true });
  for (const face of font.faces) cpSync(join(face.dir, face.name), join(destination, face.name));
}

function covers(faces, family, weight, style) {
  return faces.some(
    (f) =>
      f.family === family &&
      f.style === style &&
      (String(f.weight).includes(" ") ||
        String(f.weight) === String(weight) ||
        Number(f.weight) === Number(weight)),
  );
}

function checkCoverage(faces) {
  // Only the faces the design system actually asks for. Mono is used at 400 and
  // 700 only; sans needs four weights in both styles. A variable serif covers
  // its whole range with one file per style.
  const needed = {
    sans: { weights: [400, 500, 600, 700], styles: ["normal", "italic"] },
    mono: { weights: [400, 700], styles: ["normal"] },
    serif: { weights: [400, 600], styles: ["normal", "italic"] },
  };
  const missing = [];
  for (const [family, want] of Object.entries(needed)) {
    if (!faces.some((f) => f.family === family)) continue;
    for (const weight of want.weights) {
      for (const style of want.styles) {
        if (!covers(faces, family, weight, style)) missing.push(`${family} ${weight} ${style}`);
      }
    }
  }
  return missing;
}

async function pack(name, offline) {
  const entry = PACKS[name];
  if (!entry) {
    throw new Error(`unknown font pack "${name}"; available: ${Object.keys(PACKS).join(", ")}, or use --font-dir`);
  }
  const target = join(cacheRoot(), name);
  await mkdir(target, { recursive: true });

  for (const file of entry.files) {
    await ensureFile(target, file, file.url || entry.base + file.name, offline);
  }
  await ensureFile(
    target,
    { name: entry.licence.file, sha256: entry.licence.sha256 },
    entry.licence.url,
    offline,
  );

  const manifest = {
    pack: name,
    family: entry.label,
    source: entry.base,
    files: Object.fromEntries(entry.files.map((f) => [f.name, f.sha256])),
  };
  await writeFile(join(target, "manifest.json"), JSON.stringify(manifest, null, 2) + "\n");

  return entry.files.map((f) => ({
    name: f.name,
    family: f.family,
    weight: f.weight,
    style: f.style,
    variable: Boolean(f.variable),
    dir: target,
  }));
}

/**
 * Resolve one or more font packs, or a local directory.
 * @returns {Promise<{faces: object[], dirs: string[], families: string[], warnings: string[]}>}
 */
export async function resolveFonts({ packs = DEFAULT_PACKS, dir = null, offline = false } = {}) {
  const warnings = [];
  const wanted = [...new Set(packs.flatMap((p) => String(p).split(",")).map((p) => p.trim()).filter(Boolean))];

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
    return { faces, dirs: [local], families: [...new Set(faces.map((f) => f.family))], warnings };
  }

  if (!wanted.length) wanted.push(...DEFAULT_PACKS);
  const all = [];
  for (const name of wanted) all.push(...(await pack(name, offline)));
  const missing = checkCoverage(all);
  if (missing.length) warnings.push(`font packs lack ${missing.join(", ")}`);
  return {
    faces: all,
    dirs: [...new Set(all.map((f) => f.dir))],
    families: [...new Set(all.map((f) => f.family))],
    warnings,
  };
}

/** Read `font_packs` from a theme directory; null when the theme does not say. */
export async function themePacks(themeDir) {
  const file = join(themeDir, "theme.json");
  if (!existsSync(file)) return null;
  try {
    const json = JSON.parse(await readFile(file, "utf8"));
    if (Array.isArray(json.font_packs)) return json.font_packs;
    if (typeof json.font_packs === "string") return json.font_packs.split(",").map((s) => s.trim());
  } catch {
    /* a broken theme.json is caught by the theme build, not here */
  }
  return null;
}

async function main() {
  const args = process.argv.slice(2);
  const print = args.includes("--print");
  const offline = args.includes("--offline");
  const dirIndex = args.indexOf("--font-dir");
  const packIndex = args.indexOf("--font-pack");
  const name =
    packIndex >= 0
      ? args[packIndex + 1]
      : args.find((a) => !a.startsWith("-") && a !== args[dirIndex + 1]) ?? "lato";
  const font = await resolveFonts({
    packs: String(name).split(","),
    dir: dirIndex >= 0 ? args[dirIndex + 1] : null,
    offline,
  });
  for (const warning of font.warnings) process.stderr.write(`warning: ${warning}\n`);
  const where = font.dirs.join("\n");
  process.stdout.write(print ? `${where}\n` : `${font.families.join(", ")}: ${where}\n`);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((error) => {
    process.stderr.write(`${error.message}\n`);
    process.exit(1);
  });
}
