#!/usr/bin/env python3
"""Validate this skill collection before publishing.

Checks structure, not quality: a clean run means the files are consistent and
complete, not that the procedure inside them is any good.

    python3 skills/skill-authoring/scripts/lint_collection.py
    python3 skills/skill-authoring/scripts/lint_collection.py --strict
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PATH_REF_RE = re.compile(r"(?:references|scripts|templates)/[A-Za-z0-9_./-]*[A-Za-z0-9_-]")
DOC_HEADINGS = ("## What it is", "## When it triggers", "## How to use")
PLACEHOLDERS = ("TODO", "FIXME", "<insert", "<placeholder", "example.com")
SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{30,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)
OPENCODE_KEYS = {"description", "mode", "model", "permissions", "steps", "hidden",
                 "color", "request", "disabled", "system"}
CLAUDE_KEYS = {"name", "description", "tools", "disallowedTools", "model",
               "permissionMode", "maxTurns", "skills", "mcpServers", "hooks",
               "memory", "background", "effort", "color", "isolation",
               "omitClaudeMd", "initialPrompt", "experimental"}
DANGEROUS_SCRIPT_PATTERNS = (
    (re.compile(r"\b(?:curl|wget)\b[^\n|]*\|\s*(?:ba|z)?sh\b"),
     "pipes a download into a shell"),
    (re.compile(r"base64\s+(?:-d|--decode)[^\n|]*\|\s*(?:ba|z)?sh\b"),
     "decodes a payload into a shell"),
)
FIRST_PERSON_RE = re.compile(r"^\s*(?:I|We)\b|\bI can help\b|\bI'll help\b",
                             re.IGNORECASE)


class Report:
    def __init__(self) -> None:
        self.items: list[tuple[str, str, bool]] = []

    def error(self, path, msg: str) -> None:
        self.items.append((str(path), msg, True))

    def warn(self, path, msg: str) -> None:
        self.items.append((str(path), msg, False))

    def ok(self) -> bool:
        return not any(err for _, _, err in self.items)

    def counts(self) -> tuple[int, int]:
        errors = sum(1 for _, _, err in self.items if err)
        return errors, len(self.items) - errors


def frontmatter(path: Path) -> tuple[dict[str, str], str]:
    """Parse flat `key: value` frontmatter. Nested YAML is ignored by design."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 4)
    if end == -1:
        return {}, text
    meta: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line[0] in " \t#-" or ":" not in line:
            continue
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip().strip("'\"")
    return meta, text


def rel(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def check_secrets_and_placeholders(path: Path, text: str, rep: Report, root: Path) -> None:
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            rep.error(rel(path, root), f"looks like a secret ({pattern.pattern[:18]}…)")
    if path.name == Path(__file__).name:
        return  # this file defines the placeholder tokens
    for token in PLACEHOLDERS:
        if token in text:
            rep.warn(rel(path, root), f"placeholder left behind: {token!r}")


def check_path_refs(skill_dir: Path, text: str, rep: Report, root: Path) -> None:
    for match in set(PATH_REF_RE.findall(text)):
        if "*" in match:
            continue
        # Repository-level tools (scripts/render_agents.py) are legitimate targets for a
        # maintainer-facing skill, so a path counts as resolved if it exists either
        # inside the skill or from the repository root.
        if not (skill_dir / match).exists() and not (root / match).exists():
            rep.error(rel(skill_dir / "SKILL.md", root),
                      f"references missing file: {match}")


def check_docs(path: Path, rep: Report, root: Path, readme: str, what: str, ident: str) -> None:
    if not path.exists():
        rep.error(rel(path, root), f"docs page missing for {what} '{ident}'")
        return
    text = path.read_text(encoding="utf-8")
    for heading in DOC_HEADINGS:
        if heading not in text:
            rep.error(rel(path, root), f"docs page missing heading: {heading!r}")
    if "## Limitations" not in text:
        rep.warn(rel(path, root), "docs page does not say what the thing cannot do")
    if rel(path, root) not in readme:
        rep.error(rel(path, root), "docs page not linked from README.md")


def check_scripts(skill_dir: Path, rep: Report, root: Path) -> None:
    scripts_dir = skill_dir / "scripts"
    if not scripts_dir.is_dir():
        return
    for script in sorted(p for p in scripts_dir.rglob("*") if p.is_file()):
        if script.suffix not in {".sh", ".bash", ".zsh", ".py", ".js", ".ts"}:
            continue
        text = script.read_text(encoding="utf-8", errors="ignore")
        for pattern, what in DANGEROUS_SCRIPT_PATTERNS:
            if pattern.search(text):
                rep.error(rel(script, root), f"unsafe install pattern: {what}")
        if script.suffix in {".sh", ".bash", ".zsh"} and not text.startswith("#!"):
            rep.warn(rel(script, root), "shell script has no shebang; how it runs is a guess")


def check_reference_depth(skill_dir: Path, rep: Report, root: Path) -> None:
    ref_dir = skill_dir / "references"
    if not ref_dir.is_dir():
        return
    for ref in sorted(ref_dir.glob("*.md")):
        text = ref.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"\]\((?:\.\./)?references/", text):
            rep.warn(rel(ref, root),
                     "reference links to another reference; keep one level from SKILL.md")


def check_reference_reachability(skill_dir: Path, text: str, rep: Report, root: Path) -> None:
    ref_dir = skill_dir / "references"
    if not ref_dir.is_dir():
        return
    for ref in sorted(ref_dir.glob("*.md")):
        if ref.name not in text:
            rep.warn(rel(ref, root),
                     "not mentioned in SKILL.md; link it or remove it")


def check_skills(root: Path, rep: Report, readme: str) -> None:
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        rep.error("skills/", "no skills directory")
        return
    for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        ident = skill_dir.name
        skill_md = skill_dir / "SKILL.md"
        if not SLUG_RE.match(ident):
            rep.error(rel(skill_dir, root), "skill id is not lowercase kebab-case")
        if not skill_md.exists():
            rep.error(rel(skill_dir, root), "missing SKILL.md")
            continue

        meta, text = frontmatter(skill_md)
        if not meta:
            rep.error(rel(skill_md, root), "missing or unparsable frontmatter")
        desc = meta.get("description", "")
        if not desc:
            rep.error(rel(skill_md, root), "missing description (this is the trigger)")
        elif len(desc) < 40:
            rep.error(rel(skill_md, root), f"description too short to discriminate ({len(desc)} chars)")
        elif len(desc) > 1024:
            rep.error(rel(skill_md, root),
                      f"description exceeds the 1,024-character portable cap ({len(desc)} chars)")
        elif len(desc) > 600:
            rep.warn(rel(skill_md, root), f"description long, may be truncated ({len(desc)} chars)")
        if desc and FIRST_PERSON_RE.search(desc):
            rep.warn(rel(skill_md, root),
                     "description is first person; write it third person for the selector")

        name = meta.get("name", "")
        if not name:
            rep.warn(rel(skill_md, root), "no 'name' in frontmatter")
        elif len(name) > 64:
            rep.error(rel(skill_md, root), "name exceeds the 64-character portable limit")
        elif re.search(r"anthropic|claude", name, re.IGNORECASE):
            rep.error(rel(skill_md, root), "name uses a reserved vendor word")

        lines = text.count("\n") + 1
        if lines > 500:
            rep.error(rel(skill_md, root), f"{lines} lines; move detail into references/")
        elif lines > 350:
            rep.warn(rel(skill_md, root), f"{lines} lines and growing")

        if meta.get("name", "").strip().lower().replace(" ", "-") != ident and \
                meta.get("name") and SLUG_RE.match(meta.get("name", "")):
            rep.warn(rel(skill_md, root),
                     f"frontmatter name '{meta['name']}' differs from directory id '{ident}'")

        check_path_refs(skill_dir, text, rep, root)
        check_scripts(skill_dir, rep, root)
        check_reference_depth(skill_dir, rep, root)
        check_reference_reachability(skill_dir, text, rep, root)
        check_secrets_and_placeholders(skill_md, text, rep, root)
        for extra in skill_dir.rglob("*"):
            if extra.is_file() and extra.suffix in {".md", ".py", ".sh"} and extra != skill_md:
                check_secrets_and_placeholders(extra, extra.read_text(encoding="utf-8", errors="ignore"),
                                               rep, root)

        check_docs(root / "docs" / "skills" / f"{ident}.md", rep, root, readme, "skill", ident)


def check_agent_rendering(root: Path, rep: Report) -> None:
    """Every agents/<tool>/<name>.md must be the rendered output of agents/<name>/.

    The per-tool files are generated, so editing one by hand is how the two copies
    drift apart again. The renderer owns that check; this just surfaces its verdict.
    """
    script = root / "scripts" / "render_agents.py"
    if not script.exists():
        rep.warn(rel(script, root), "missing; agents are not rendered from source")
        return
    proc = subprocess.run([sys.executable, str(script), "--check"],
                          capture_output=True, text=True, cwd=root)
    if proc.returncode == 0:
        return
    lines = [line for line in (proc.stdout + proc.stderr).splitlines() if line.strip()]
    for line in lines or ["render_agents.py --check failed"]:
        rep.error("agents/", line.removeprefix("error: ").strip())


def check_agents(root: Path, rep: Report, readme: str) -> None:
    seen_docs: set[str] = set()
    for tool, allowed in (("opencode", OPENCODE_KEYS), ("claude", CLAUDE_KEYS)):
        agent_dir = root / "agents" / tool
        if not agent_dir.is_dir():
            rep.warn(rel(agent_dir, root), f"no agents/{tool} directory")
            continue
        for path in sorted(agent_dir.glob("*.md")):
            stem = path.stem
            meta, text = frontmatter(path)
            if not meta:
                rep.error(rel(path, root), "missing or unparsable frontmatter")
                continue

            if "description" not in meta or len(meta["description"]) < 20:
                rep.error(rel(path, root), "missing or too-short description")
            elif FIRST_PERSON_RE.search(meta["description"]):
                rep.warn(rel(path, root),
                         "description is first person; write it third person for the selector")

            unknown = set(meta) - allowed
            if unknown:
                rep.error(rel(path, root), f"keys not valid for {tool}: {', '.join(sorted(unknown))}")

            if tool == "opencode":
                if meta.get("mode", "primary") not in {"primary", "subagent", "all"}:
                    rep.error(rel(path, root), f"invalid mode: {meta.get('mode')!r}")
            else:
                if meta.get("name") != stem:
                    rep.error(rel(path, root), f"name must equal filename stem '{stem}'")

            counterpart = root / "agents" / ("claude" if tool == "opencode" else "opencode") / f"{stem}.md"
            if not counterpart.exists():
                rep.warn(rel(path, root), f"no counterpart agents/{counterpart.parent.name}/{stem}.md")

            check_secrets_and_placeholders(path, text, rep, root)
            if stem not in seen_docs:
                check_docs(root / "docs" / "agents" / f"{stem}.md", rep, root, readme, "agent", stem)
                seen_docs.add(stem)


def check_plugin(root: Path, rep: Report) -> None:
    plugin = root / ".claude-plugin" / "plugin.json"
    market = root / ".claude-plugin" / "marketplace.json"
    version = None
    if plugin.exists():
        try:
            data = json.loads(plugin.read_text(encoding="utf-8"))
            version = data.get("version")
            for key in ("name", "version", "description"):
                if not data.get(key):
                    rep.error(rel(plugin, root), f"missing '{key}'")
        except json.JSONDecodeError as exc:
            rep.error(rel(plugin, root), f"invalid JSON: {exc}")
    else:
        rep.warn(rel(plugin, root), "no plugin.json; /plugin install will not work")

    if market.exists():
        try:
            data = json.loads(market.read_text(encoding="utf-8"))
            if not data.get("plugins"):
                rep.error(rel(market, root), "no plugins listed")
            for entry in data.get("plugins", []):
                if version and entry.get("version") and entry["version"] != version:
                    rep.warn(rel(market, root),
                             f"version {entry['version']} != plugin.json {version}")
                source = entry.get("source", "./")
                if not (root / source).exists():
                    rep.error(rel(market, root), f"source does not exist: {source}")
        except json.JSONDecodeError as exc:
            rep.error(rel(market, root), f"invalid JSON: {exc}")
    else:
        rep.warn(rel(market, root), "no marketplace.json; /plugin marketplace add will not work")


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate the skill collection.")
    ap.add_argument("--root", default=None, help="repository root (default: auto)")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = ap.parse_args()

    root = Path(args.root).resolve() if args.root else ROOT
    rep = Report()

    readme_path = root / "README.md"
    if not readme_path.exists():
        rep.error("README.md", "missing")
        readme = ""
    else:
        readme = readme_path.read_text(encoding="utf-8")

    claude_md = root / "CLAUDE.md"
    if not claude_md.exists():
        rep.warn("CLAUDE.md", "missing (should point at AGENTS.md)")
    elif not claude_md.is_symlink():
        rep.warn("CLAUDE.md", "not a symlink to AGENTS.md; content will drift")

    check_skills(root, rep, readme)
    check_agent_rendering(root, rep)
    check_agents(root, rep, readme)
    check_plugin(root, rep)

    for path, msg, is_error in rep.items:
        print(f"{'ERROR' if is_error else 'warn '}  {path}: {msg}")

    errors, warnings = rep.counts()
    if args.strict:
        errors += warnings
    print()
    print(f"{errors} error(s), {warnings} warning(s) in {root}")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
