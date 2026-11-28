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
| `pdf-builder` | Python 3.9+, `reportlab`; optionally a TrueType font |
| `presentation-builder` | Python 3.9+, `python-pptx` for PPTX and/or `reportlab` for PDF |

The renderers have no system dependencies (no LaTeX, no Cairo, no LibreOffice), so they
work on a bare machine and inside a container.

```bash
python3 -m venv .venv
.venv/bin/pip install -r skills/pdf-builder/scripts/requirements.txt \
                      -r skills/presentation-builder/scripts/requirements.txt
```

For the intended typography, install an open humanist sans — **Lato** first, then
Source Sans 3, Inter, IBM Plex Sans or Fira Sans. Without one, `pdf-builder` and PDF
decks fall back to Helvetica and say so. See `skills/pdf-builder/assets/fonts/README.md`.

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
│   ├── web-research/
│   ├── knowledge-base/
│   ├── research-outputs/
│   ├── pdf-builder/
│   ├── presentation-builder/
│   └── skill-authoring/
└── docs/
    ├── agents/
    └── skills/
```
