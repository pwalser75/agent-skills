#!/usr/bin/env node
/**
 * The rendering engines.
 *
 * Vivliostyle is the default: it adds paged-media features (margin boxes,
 * running heads, footnotes, bookmarks) on top of Chromium. A plain Chromium
 * path exists for hand-composed, fixed-page layouts where those features are
 * not used — see `--engine chromium`.
 *
 * No lockfile and no install step ship with the skill. The CLI is looked up in
 * this order, so `--offline` works whenever any copy is already cached:
 *
 *   1. <skill>/node_modules/.bin/vivliostyle
 *   2. the npx cache (~/.npm/_npx/<hash>/node_modules/@vivliostyle/cli)
 *   3. a `vivliostyle` on PATH (a global install)
 *   4. npx, which fetches the pinned version
 *
 * If npx fails on an npm config error (bad registry credentials, offline
 * registry), the build retries once against registry.npmjs.org and otherwise
 * prints the one command that fixes it.
 */

import { spawn } from "node:child_process";
import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const SKILL = resolve(dirname(fileURLToPath(import.meta.url)), "..");

export const CLI_VERSION = "11.6.0";
const PUBLIC_REGISTRY = "https://registry.npmjs.org/";
const AUTH = /E401|E403|incorrect or missing password|authentication token|unauthorized/i;
const NETWORK = /EAI_AGAIN|ENOTFOUND|ETIMEDOUT|ECONNREFUSED|ECONNRESET|network|socket hang up|registry unreachable/i;

/* ------------------------------------------------------------------ lookup */

function npxCaches() {
  const caches = [];
  for (const key of ["NPM_CONFIG_CACHE", "npm_config_cache"]) {
    if (process.env[key]) caches.push(resolve(process.env[key]));
  }
  caches.push(join(homedir(), ".npm"));
  return [...new Set(caches)].map((cache) => join(cache, "_npx"));
}

function cachedCli() {
  const found = [];
  for (const root of npxCaches()) {
    if (!existsSync(root)) continue;
    for (const entry of readdirSync(root, { withFileTypes: true })) {
      if (!entry.isDirectory()) continue;
      const pkgPath = join(root, entry.name, "node_modules", "@vivliostyle", "cli", "package.json");
      if (!existsSync(pkgPath)) continue;
      try {
        const pkg = JSON.parse(readFileSync(pkgPath, "utf8"));
        if (pkg.version !== CLI_VERSION) continue;
        const bin = typeof pkg.bin === "string" ? pkg.bin : pkg.bin?.vivliostyle;
        const cli = join(dirname(pkgPath), bin || "dist/cli.js");
        if (existsSync(cli)) found.push({ cli, mtime: statSync(pkgPath).mtimeMs });
      } catch {
        /* a half-written cache entry is not a candidate */
      }
    }
  }
  found.sort((a, b) => b.mtime - a.mtime);
  return found[0]?.cli ?? null;
}

function findGlobal() {
  for (const dir of (process.env.PATH || "").split(":")) {
    const candidate = join(dir, "vivliostyle");
    if (dir && existsSync(candidate)) return candidate;
  }
  return null;
}

function command() {
  const local = join(SKILL, "node_modules", ".bin", "vivliostyle");
  if (existsSync(local)) return { cmd: local, prefix: [], via: "local" };

  // Running the cached entry point through node avoids shebang and exec-bit
  // differences between cache installs.
  const cached = cachedCli();
  if (cached) return { cmd: process.execPath, prefix: [cached], via: "cache" };

  const global = findGlobal();
  if (global) return { cmd: global, prefix: [], via: "global" };

  return { cmd: "npx", prefix: ["--yes", `@vivliostyle/cli@${CLI_VERSION}`], via: "npx" };
}

/* ---------------------------------------------------------------- registry */

function readNpmrc(file) {
  if (!existsSync(file)) return {};
  const values = {};
  for (const line of readFileSync(file, "utf8").split("\n")) {
    const m = /^\s*([^#;=\s][^=]*?)\s*=\s*(.*?)\s*$/.exec(line);
    if (m) values[m[1].toLowerCase()] = m[2].replace(/^["']|["']$/g, "");
  }
  return values;
}

/** The registry npm would use here: env, then project .npmrc, then user .npmrc. */
export function npmRegistry(cwd = process.cwd()) {
  for (const key of ["NPM_CONFIG_REGISTRY", "npm_config_registry"]) {
    if (process.env[key]) return process.env[key];
  }
  const project = readNpmrc(join(cwd, ".npmrc")).registry;
  const user = readNpmrc(join(homedir(), ".npmrc")).registry;
  const value = project || user || PUBLIC_REGISTRY;
  return value.endsWith("/") ? value : `${value}/`;
}

/* ------------------------------------------------------------------- spawn */

function execute({ cmd, prefix }, args, cwd, env = process.env) {
  return new Promise((res, rej) => {
    const p = spawn(cmd, [...prefix, ...args], {
      cwd,
      env,
      stdio: ["ignore", "inherit", "pipe"],
    });
    let stderr = "";
    p.stderr.on("data", (chunk) => (stderr += chunk.toString()));
    p.on("error", (error) => rej(Object.assign(error, { stderr, code: null })));
    p.on("close", (code) => {
      if (code === 0) return res({ code, stderr });
      const error = new Error(`vivliostyle exited ${code}`);
      Object.assign(error, { stderr, code });
      rej(error);
    });
  });
}

const lastLines = (text, count = 6) =>
  text.trim().split("\n").filter(Boolean).slice(-count).join("\n");

function hint() {
  return (
    `Fix the CLI once, then builds work offline:\n` +
    `  npm config set registry ${PUBLIC_REGISTRY}\n` +
    `  npm i -g @vivliostyle/cli@${CLI_VERSION}\n` +
    `Or point --browser at an existing Chrome and set NPM_CONFIG_REGISTRY for this build.`
  );
}

async function attempt(args, cwd, offline, target = command()) {
  if (offline && target.via === "npx") {
    throw new Error(
      `--offline was requested but no cached Vivliostyle CLI ${CLI_VERSION} was found.\n` +
        `Looked in node_modules, ~/.npm/_npx and PATH. Install it once:\n` +
        `  npm i -g @vivliostyle/cli@${CLI_VERSION}`,
    );
  }
  return execute(target, args, cwd);
}

/**
 * Run `vivliostyle <args>` in `cwd`.
 * `offline` prevents npx from reaching the network; a cached or global CLI still works.
 */
export async function runVivliostyle(args, cwd, { offline = false } = {}) {
  const target = command();
  if (target.via === "npx" && !offline) {
    process.stderr.write(`vivliostyle: fetching @vivliostyle/cli@${CLI_VERSION} with npx (first run only)\n`);
  }
  try {
    return await attempt(args, cwd, offline, target);
  } catch (error) {
    const output = error.stderr || "";
    if (target.via !== "npx" || offline) {
      if (error.code === null) throw new Error(`${error.message}\n${hint()}`);
      throw new Error(`${error.message}\n${lastLines(output)}\n${hint()}`);
    }
    const auth = AUTH.test(output);
    const network = NETWORK.test(output);
    if (!auth && !network) {
      throw new Error(`${error.message}\n${lastLines(output)}\n${hint()}`);
    }

    const registry = npmRegistry(cwd);
    if (registry !== PUBLIC_REGISTRY) {
      process.stderr.write(
        `registry ${registry} ${auth ? "rejected the request" : "is unreachable"}; ` +
          `retrying once against ${PUBLIC_REGISTRY}\n`,
      );
      try {
        return await execute(target, args, cwd, {
          ...process.env,
          NPM_CONFIG_REGISTRY: PUBLIC_REGISTRY,
        });
      } catch (retry) {
        throw new Error(`${retry.message}\n${lastLines(retry.stderr || "")}\n${hint()}`);
      }
    }
    throw new Error(
      `${error.message}\n${lastLines(output)}\n` +
        `The npm registry could not serve @vivliostyle/cli@${CLI_VERSION}. ${hint()}`,
    );
  }
}

/* --------------------------------------------------------------- chromium */

function vivliostyleBrowsers() {
  const root = join(homedir(), ".cache", "vivliostyle", "browsers", "chrome");
  if (!existsSync(root)) return [];
  return readdirSync(root, { withFileTypes: true })
    .filter((d) => d.isDirectory())
    .flatMap((d) => [
      join(root, d.name, "chrome-linux64", "chrome"),
      join(root, d.name, "chrome-linux", "chrome"),
    ])
    .filter(existsSync);
}

/** A Chromium binary: explicit path, CHROME_PATH, common names, then Vivliostyle's cached browser. */
export function findChromium(explicit = null) {
  const candidates = [
    explicit,
    process.env.CHROME_PATH,
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/snap/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ...vivliostyleBrowsers(),
  ].filter(Boolean);
  return candidates.find(existsSync) ?? null;
}

/**
 * Print an HTML file to PDF with plain Chromium.
 * Fixed-page layouts only: no margin boxes, running heads, target-counter or
 * bookmarks. Returns the browser path used.
 */
export function runChromium({ input, output, browser = null, timeout = 120000 } = {}) {
  const chrome = findChromium(browser);
  if (!chrome) {
    throw new Error(
      "no Chromium found for --engine chromium.\n" +
        "Pass --browser /path/to/chrome, set CHROME_PATH, or run a Vivliostyle build once " +
        "to fetch its managed browser.",
    );
  }
  const args = [
    "--headless",
    "--disable-gpu",
    "--no-sandbox",
    "--allow-file-access-from-files",
    "--no-pdf-header-footer",
    "--run-all-compositor-stages-before-draw",
    "--virtual-time-budget=10000",
    `--print-to-pdf=${resolve(output)}`,
    pathToFileURL(resolve(input)).href,
  ];
  return new Promise((res, rej) => {
    const p = spawn(chrome, args, { stdio: ["ignore", "ignore", "pipe"] });
    const timer = setTimeout(() => p.kill("SIGKILL"), timeout);
    let stderr = "";
    p.stderr.on("data", (chunk) => (stderr += chunk.toString()));
    p.on("error", (error) => {
      clearTimeout(timer);
      rej(error);
    });
    p.on("close", (code) => {
      clearTimeout(timer);
      if (code === 0 && existsSync(output)) return res(chrome);
      if (/failed to write file/i.test(stderr)) {
        return rej(
          new Error(
            `chromium could not write ${resolve(output)}\n` +
              `A snap-confined Chromium can only write inside your home directory. ` +
              `Choose an output path there, or pass --browser with an unconfined Chrome.`,
          ),
        );
      }
      rej(new Error(`chromium exited ${code}\n${stderr.slice(-1200)}`));
    });
  });
}
