#!/usr/bin/env node
/**
 * The rendering engine.
 *
 * No lockfile and no install step ship with the skill. If a local
 * node_modules/.bin/vivliostyle exists it is used as-is; otherwise npx fetches
 * the pinned CLI into the npm cache (~/.npm/_npx), outside the repository.
 *
 *   NPM_CONFIG_REGISTRY=https://registry.npmjs.org/   # if the default registry fails
 *   npm i -g @vivliostyle/cli@11.6.0                  # for an offline setup
 */

import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const SKILL = resolve(dirname(fileURLToPath(import.meta.url)), "..");

export const CLI_VERSION = "11.6.0";

function findGlobal() {
  for (const dir of (process.env.PATH || "").split(":")) {
    const candidate = join(dir, "vivliostyle");
    if (dir && existsSync(candidate)) return candidate;
  }
  return null;
}

function command() {
  const local = join(SKILL, "node_modules", ".bin", "vivliostyle");
  if (existsSync(local)) return { cmd: local, prefix: [] };
  const global = findGlobal();
  if (global) return { cmd: global, prefix: [] };
  return {
    cmd: "npx",
    prefix: ["--yes", `@vivliostyle/cli@${CLI_VERSION}`],
  };
}

/**
 * Run `vivliostyle <args>` in `cwd`.
 * `offline` prevents npx from reaching the network; a cached or global CLI still works.
 */
export function runVivliostyle(args, cwd, { offline = false } = {}) {
  const { cmd, prefix } = command();
  if (offline && cmd === "npx") {
    return Promise.reject(
      new Error(
        `--offline was requested but no local or global Vivliostyle CLI is installed.\n` +
          `  npm i -g @vivliostyle/cli@${CLI_VERSION}`,
      ),
    );
  }
  return new Promise((res, rej) => {
    const p = spawn(cmd, [...prefix, ...args], {
      cwd,
      stdio: ["ignore", "inherit", "inherit"],
    });
    p.on("error", (error) => {
      rej(
        new Error(
          `${error.message}\n` +
            `The CLI is fetched with npx on first use. If the registry is unreachable, set\n` +
            `  NPM_CONFIG_REGISTRY=https://registry.npmjs.org/\n` +
            `or install it once: npm i -g @vivliostyle/cli@${CLI_VERSION}`,
        ),
      );
    });
    p.on("close", (code) => {
      if (code === 0) return res();
      const hint =
        cmd === "npx"
          ? `\nIf the registry could not be reached, either set\n` +
            `  NPM_CONFIG_REGISTRY=https://registry.npmjs.org/\n` +
            `or install the CLI once: npm i -g @vivliostyle/cli@${CLI_VERSION}`
          : "";
      rej(new Error(`vivliostyle exited ${code}${hint}`));
    });
  });
}
