# `skill-authoring`

**Type:** skill · **Requires:** nothing · **Bundles:** `scripts/lint_collection.py`

## What it is

The specification for adding to this collection: choosing the mechanism, intake, the
mandatory research hand-off, the file layout, the frontmatter differences between tools,
how to write a description that actually triggers, how to evaluate the result, the docs
requirements, and the linter that proves it is structurally complete.

It treats domain expertise as a deliverable, not a tone. Every skill gets a `researcher`
pass — the model cannot tell from the inside which of its beliefs are wrong for the
domain — and the references must carry what an expert has: the reason behind each rule,
the canonical patterns and the conditions that select them, the antipatterns with
symptom and fix, the contested cases, and the limits.

It is the knowledge that makes `agent-builder` thin. The agent decides *what* to
build; this skill defines *what good looks like*, and the four references carry the
depth: mechanism choice with the multi-agent evidence, the agent contract, evaluation,
and the quality bar.

## When it triggers

- Adding a new skill or agent.
- Deciding whether a request should be a skill, an agent, a slash command or a hook.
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
@skill-authoring should this be a skill or a hook?
```

Run the validator at any time:

```bash
python3 skills/skill-authoring/scripts/lint_collection.py
python3 skills/skill-authoring/scripts/lint_collection.py --strict
```

## What it produces

Guidance, plus a pass/fail on structure:

- skill ID is kebab-case and matches its directory
- `description` present, discriminating, third person, under the 1,024-character cap
- `SKILL.md` under 500 lines
- every `references/…`, `scripts/…`, `templates/…` path resolves
- references are one level deep from `SKILL.md` and mentioned there
- scripts have no download-and-execute pattern; shell scripts have a shebang
- docs page exists with the required headings and a limitations section, linked from the README
- agent frontmatter uses only keys valid for its tool, and `name` matches the filename
- every `agents/<tool>/<name>.md` is the current output of `scripts/render_agents.py`
  from `agents/<name>/` — hand-edited or stale output fails the run
- no placeholders, no obvious secrets
- plugin and marketplace manifests parse and agree on version

It also prescribes the evaluation the linter cannot run: five trigger prompts minimum,
twenty queries before publishing to strangers, and three real tasks judged on outcome
rather than on the agent's claim.

## Files

| File | When to read it |
| --- | --- |
| `skills/skill-authoring/SKILL.md` | Always, when the skill loads |
| `skills/skill-authoring/references/mechanisms.md` | Choosing skill vs agent vs hook vs command; justifying "not several agents" |
| `skills/skill-authoring/references/agent-contract.md` | Designing an agent: contract fields, permissions, delegation brief |
| `skills/skill-authoring/references/evaluation.md` | Before calling anything tested |
| `skills/skill-authoring/references/quality-bar.md` | Judging a draft, or diagnosing bad triggering |
| `skills/skill-authoring/templates/SKILL.md.tmpl` | Starting a skill |
| `skills/skill-authoring/templates/agent.md.tmpl` | Starting an agent: one body, two frontmatters |
| `skills/skill-authoring/scripts/lint_collection.py` | Validation |
| `scripts/render_agents.py` | Rendering the per-tool agent files from `agents/<name>/` |

## Limitations

- **The linter checks structure, not quality.** A clean run means the files are
  consistent; it cannot tell you the procedure is wrong or the description is dull.
- **Trigger and behavioural testing is manual.** The skill defines the protocol — five
  prompts, three real tasks, twenty queries for a public release — but someone has to
  run it. There is no eval harness in this repository.
- **Frontmatter parsing is flat.** Multi-line YAML values (`description: >`) are not
  supported by the linter, so keep descriptions on one line. The renderer preserves
  YAML lists (`permissions:`) but not block scalars.
- **It encodes this repository's conventions.** The docs headings, README table, one
  body plus two frontmatters, and version file are local choices. Forking the skill
  means rewiring the linter.
- **No automatic version bump.** It reminds you to bump `plugin.json` and to state
  whether the change is patch, minor or major; it does not decide for you.
- **The multi-agent evidence is partly vendor research.** The mechanism reference
  labels the Anthropic and Cognition numbers as such; treat them as direction, not law.

## Why a skill and not an agent

Because it is knowledge that any agent might need — `agent-builder` today, your main
session tomorrow, a contributor's own agent next month. Turning it into an agent would
mean it is only available when that agent is selected, and the rules would be
invisible to anyone reviewing a pull request.

The one thing that is *not* knowledge — the structural validation — is a script, so it
produces the same answer every time and can run in CI.
