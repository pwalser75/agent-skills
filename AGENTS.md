# agent-skills — repository guide

A collection of portable agent definitions and skills, published so other people can
install them into OpenCode, Claude Code, and other agent harnesses.

## What goes where

| Path | Contains | Read by |
| --- | --- | --- |
| `skills/<id>/SKILL.md` | Reusable procedures (knowledge) | Any tool supporting the Agent Skills standard |
| `agents/<name>/agent.md` | Agent source: shared description and body | `scripts/render_agents.py` |
| `agents/<name>/{opencode,claude}.yaml` | Tool-specific agent frontmatter | `scripts/render_agents.py` |
| `agents/opencode/<name>.md` | Rendered OpenCode agent (do not edit) | OpenCode |
| `agents/claude/<name>.md` | Rendered Claude agent (do not edit) | Claude Code |
| `scripts/render_agents.py` | Renders the per-tool agent files | Maintainers |
| `docs/skills/<id>.md` | One page per skill | Humans |
| `docs/agents/<name>.md` | One page per agent | Humans |
| `install.sh` | Symlink installer | Humans |
| `.claude-plugin/` | Plugin + marketplace manifests | Claude Code |

## The one rule that keeps this portable

**Skills are canonical. Agents are adapters.**

Anything reusable — a procedure, a checklist, a rubric, a script — belongs in
`skills/`, written once, with no tool-specific frontmatter. Agent files are thin:
they hold a persona, a model choice, and permissions, and they point at skills
instead of restating them. If you find yourself copying a procedure into an agent
body, move it into a skill.

Agent frontmatter is **not** portable: OpenCode uses `mode` / `permissions[]`,
Claude uses `name` / `tools` / `permissionMode`. So an agent's **body is written
once** in `agents/<name>/agent.md`, and only the frontmatter is per tool, in
`opencode.yaml` and `claude.yaml` beside it. Neither harness supports includes in an
agent file, so `scripts/render_agents.py` concatenates the shared frontmatter and
body with each tool's keys into `agents/opencode/<name>.md` and
`agents/claude/<name>.md`. Those two are generated: edit the source, run the
renderer, and let the linter prove the output is current. Keep the per-tool files
differing in *syntax and policy*, never in instructions.

## Definition of done for a new skill or agent

1. `skills/<id>/SKILL.md` (or `agents/<name>/agent.md` plus its two frontmatter
   overlays) exists, with a `description` that says **what it does and when to use
   it** — that sentence is the entire triggering mechanism, so make it specific and
   slightly pushy. Render the agent files and lint them.
2. `docs/skills/<id>.md` (or `docs/agents/<name>.md`) exists and covers: what it
   is, when it triggers, how to invoke it, inputs, outputs, files, limitations.
3. The agent and skill lists in `README.md` link to that doc page.
4. Skill ID is lowercase kebab-case and matches the directory name. Never rename
   an existing ID — it silently breaks every install that references it.
5. Bump `version` in `.claude-plugin/plugin.json` when behaviour changes.

## Skill writing rules

- Imperative voice. Explain *why* a step matters; don't stack `ALWAYS`/`NEVER`.
- Colour comes from the skill's palette file (`references/color-palette.css`
  where it exists). Never invent a hex value; a skill that ships a palette must
  enforce it in its build.
- `SKILL.md` under ~500 lines. Push detail into `references/` and say when to read it.
- Supporting files are not loaded automatically — reference them by relative path.
- Put anything deterministic in `scripts/`, so runs don't reinvent it.
- Skills must be safe: no destructive defaults, no network calls the description
  doesn't imply, no credentials.

## Testing the scripts

`presentation-builder` needs only PyPI packages; `pdf-builder` needs Node and its pinned Vivliostyle CLI, which downloads a Chromium on first use.

```bash
# pdf-builder: Node + Vivliostyle, then the Python inspection tools
cd skills/pdf-builder && npm ci && pip install -r scripts/requirements.txt
node scripts/render.mjs --help
node scripts/specimen.mjs --themes swiss
cd -

# presentation-builder
python3 -m venv .venv
.venv/bin/pip install -r skills/presentation-builder/scripts/requirements.txt
.venv/bin/python skills/presentation-builder/scripts/make_deck.py --help
```

Both accept Markdown on stdin (`-`) as well as a path, which makes quick checks easy:

```bash
printf '# Title\n\n- one\n- two\n' | .venv/bin/python skills/presentation-builder/scripts/make_deck.py - -o /tmp/t.pptx
```

## Never commit

- Credentials, tokens, API keys, customer data.
- Rendered output from a real research project (`research/`, `out/`, `*.pdf`
  produced during testing). The example in `docs/` is synthetic.

## Repository conventions

- Markdown, LF line endings, no trailing whitespace.
- Prose in English; keep sentences short.
- `CLAUDE.md` is a symlink to this file. Edit `AGENTS.md`, never the symlink.
