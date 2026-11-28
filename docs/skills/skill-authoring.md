# `skill-authoring`

**Type:** skill · **Requires:** nothing · **Bundles:** `scripts/lint_collection.py`

## What it is

The specification for adding to this collection: intake questions, the research
hand-off, the file layout, the frontmatter differences between tools, how to write a
description that actually triggers, the docs requirements, and the linter that proves
the result is structurally complete.

It is the knowledge that makes `agent-builder` thin. The agent decides *what* to
build; this skill defines *what good looks like*.

## When it triggers

- Adding a new skill or agent.
- Fixing a skill that never fires, or fires on everything.
- Porting an agent between OpenCode and Claude Code.
- Reviewing a contribution before publishing.
- Deciding whether something should be a skill or an agent at all.

## How to use it

Loaded by `agent-builder` automatically. On its own:

| Harness | Invocation |
| --- | --- |
| OpenCode | `@skill-authoring` |
| Claude Code | `/skill-authoring` |

Useful direct prompts:

```
@skill-authoring this skill never triggers — here's the description, fix it.
@skill-authoring review skills/pdf-builder against the quality bar.
@skill-authoring I want to port this agent to OpenCode.
```

Run the validator at any time:

```bash
python3 skills/skill-authoring/scripts/lint_collection.py
python3 skills/skill-authoring/scripts/lint_collection.py --strict
```

## What it produces

Guidance, plus a pass/fail on structure:

- skill ID is kebab-case and matches its directory
- `description` present, discriminating, not truncated
- `SKILL.md` under 500 lines
- every `references/…`, `scripts/…`, `templates/…` path resolves
- docs page exists with the required headings, and is linked from the README
- agent frontmatter uses only keys valid for its tool, and `name` matches the filename
- OpenCode and Claude variants exist in pairs
- no placeholders, no obvious secrets
- plugin and marketplace manifests parse and agree on version

## Files

| File | When to read it |
| --- | --- |
| `skills/skill-authoring/SKILL.md` | Always, when the skill loads |
| `skills/skill-authoring/references/quality-bar.md` | Judging a draft, or diagnosing bad triggering |
| `skills/skill-authoring/templates/SKILL.md.tmpl` | Starting a skill |
| `skills/skill-authoring/templates/agent.md.tmpl` | Starting an agent pair |
| `skills/skill-authoring/scripts/lint_collection.py` | Validation |

## Limitations

- **The linter checks structure, not quality.** A clean run means the files are
  consistent; it cannot tell you the procedure is wrong or the description is dull.
- **Trigger testing is manual.** Five prompts are proposed — three positives, two
  near-misses — but you run them.
- **Frontmatter parsing is flat.** Multi-line YAML values (`description: >`) are not
  supported by the linter, so keep descriptions on one line.
- **It encodes this repository's conventions.** The docs headings, README table, and
  pair rule are local choices. Forking the skill means rewiring the linter.
- **No automatic version bump.** It reminds you to bump `plugin.json`; it does not
  decide whether a change is patch, minor, or major.

## Why a skill and not an agent

Because it is knowledge that any agent might need — `agent-builder` today, your main
session tomorrow, a contributor's own agent next month. Turning it into an agent would
mean it is only available when that agent is selected, and the rules would be
invisible to anyone reviewing a pull request.

The one thing that is *not* knowledge — the validation — is a script, so it produces
the same answer every time and can run in CI.
