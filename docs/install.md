# Installation

## Option 1 — symlink from the clone (recommended)

Clone once, then link every skill, agent, and instruction file into your tool config.
Edits and `git pull` take effect immediately, with no restart.

```bash
git clone git@github.com:pwalser75/agent-skills.git ~/idx-workspace/agent-skills
cd ~/idx-workspace/agent-skills
./install.sh
```

Check what is linked, or undo it:

```bash
./install.sh status
./install.sh uninstall
```

Where things land:

| Source | Linked to | Read by |
| --- | --- | --- |
| `skills/<id>/` | `~/.claude/skills/<id>` | Claude Code directly; OpenCode natively as a compatibility source |
| `agents/opencode/*.md` | `~/.config/opencode/agents/` | OpenCode |
| `agents/claude/*.md` | `~/.claude/agents/` | Claude Code |
| `AGENTS.md` | `~/.config/opencode/AGENTS.md` and `~/.claude/CLAUDE.md` | OpenCode / Claude Code |

All skills go into the single hub `~/.claude/skills` on purpose: both tools read it,
and linking into a second directory would register every skill twice.

The files under `agents/opencode/` and `agents/claude/` are generated from one source
per agent, `agents/<name>/agent.md` plus its two frontmatter overlays. `install.sh`
re-renders them before linking, so a fresh clone and an edited one install the same
thing. Edit the source, not the generated file.

## Option 2 — install as a Claude Code plugin

```
/plugin marketplace add pwalser75/agent-skills
/plugin install agent-skills@agent-skills
```

Skills become `/agent-skills:<skill>`; agents land in the plugin's agent list.

## Option 3 — manual or per-project

```bash
# Whole collection, this project only
ln -s ~/idx-workspace/agent-skills/skills .claude/skills

# One skill, without touching your global config
cp -r ~/idx-workspace/agent-skills/skills/web-research ~/.claude/skills/
```

For OpenCode only, you can skip symlinks and point at the checkout:

```jsonc
// ~/.config/opencode/opencode.jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["~/idx-workspace/agent-skills/skills"]
}
```

Claude Code has no equivalent config key, so it still needs the symlink.

## Requirements

| Piece | Needs |
| --- | --- |
| Skills, agents | Nothing beyond the harness |
| `pdf-builder` | Node 22.12+ (the Vivliostyle CLI is fetched through npx, pinned to 11.6.0); Python 3.9+ with `pypdf` and `pillow` for inspection |
| `presentation-builder` | Python 3.9+, `python-pptx` for PPTX and/or `reportlab` for PDF |

Neither renderer needs LaTeX, Cairo or LibreOffice. `pdf-builder` does need Node and
its pinned Vivliostyle CLI, which brings its own Chromium on first use.

```bash
# pdf-builder: no install step, the CLI arrives through npx on first build
cd skills/pdf-builder && pip install -r scripts/requirements.txt

# presentation-builder
python3 -m venv .venv
.venv/bin/pip install -r skills/presentation-builder/scripts/requirements.txt
```

`pdf-builder` ships no font files: its first build downloads the Lato pack (with
Fira Mono) into `~/.cache/pdf-builder/fonts` (checksum-verified) and embeds
subsets, so it needs no installed font but does need network once. Serif themes
also fetch Spectral. PDF decks from `presentation-builder`
still look for a system humanist sans — **Lato** first, then Source Sans 3, Inter,
IBM Plex Sans or Fira Sans — and fall back to Helvetica with a warning.

## Compatibility

| Capability | OpenCode | Claude Code | Other harnesses |
| --- | --- | --- | --- |
| `skills/` | Yes | Yes | Yes, if they implement Agent Skills |
| `agents/*` | Own format | Own format | Not portable, by design |
| Slash invocation | `@skill-id` | `/skill-name` | Depends |
| Plugin install | No | Yes | No |

## Repository layout

```
.
├── AGENTS.md                  # maintainer guide (CLAUDE.md is a symlink to it)
├── README.md
├── install.sh
├── scripts/
│   └── render_agents.py       # one agent body + per-tool frontmatter -> two files
├── .claude-plugin/            # plugin + marketplace manifests
├── agents/
│   ├── researcher/            # agent.md + opencode.yaml + claude.yaml
│   ├── research-reviewer/
│   ├── web-researcher/
│   ├── agent-builder/
│   ├── opencode/              # rendered, do not edit
│   └── claude/                # rendered, do not edit
├── skills/
│   ├── research-planning/
│   ├── web-research/
│   ├── source-evaluation/
│   ├── knowledge-synthesis/
│   ├── knowledge-base/
│   ├── knowledge-gap-analysis/
│   ├── research-outputs/
│   ├── pdf-builder/
│   ├── presentation-builder/
│   └── skill-authoring/
└── docs/
    ├── agents/
    └── skills/
```
