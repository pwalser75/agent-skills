# `agent-builder`

**Type:** agent · **Mode:** primary · **Requires:** `researcher`, `skill-authoring`

## What it is

The maintainer. It turns "I want an agent that does X" into a reviewed, documented,
validated addition to this collection — files in both tool formats, a docs page, a
README row, and a clean linter run.

It is an orchestrator, not a generator. It does not invent the domain knowledge a
specialist needs; it sends `researcher` to gather it, then distils the notes into
`references/`. That is the difference between a skill backed by citations and a skill
that confidently restates the model's priors.

## When it triggers

- "I want an agent that reviews Terraform changes before apply."
- "Turn my release checklist into a skill."
- "Port this Claude agent to OpenCode."
- "This skill never fires — figure out why."
- "Add a specialist for Kubernetes cost tuning."

Not for: writing an agent for a one-off task in a project (just write the file), or
changing an existing skill's behaviour without a review (edit it directly, then lint).

## How to use it

```
Use the agent-builder agent to create a specialist for <job>.
```

It will run this loop, and tell you which step it is on:

1. **Intake** — trigger sentences, the result, the audience, the boundaries, and what
   the specialist must know that a general model does not.
2. **Search** — check the collection for an existing skill worth extending instead.
3. **Decide** — skill, agent, or both. A skill unless isolation, permissions, model, or
   a selectable persona justify an agent.
4. **Research** — write a brief, spawn `researcher`, distil notes into `references/`.
5. **Write** — `SKILL.md`, references, scripts, both agent variants, docs, README row.
6. **Validate** — run `lint_collection.py`, then a smoke test of the bundled scripts.
7. **Report** — assumptions, trigger prompts to try, what it did not verify.

Nothing is committed. `git diff` is the review.

## What it produces

```
skills/<id>/SKILL.md
skills/<id>/references/*.md
skills/<id>/scripts/*            (only if something is deterministic)
agents/opencode/<name>.md        (only if it is an agent)
agents/claude/<name>.md
docs/skills/<id>.md | docs/agents/<name>.md
README.md                        (one new table row)
```

## Files

| File | Purpose |
| --- | --- |
| `agents/opencode/agent-builder.md` | OpenCode definition; only `researcher` may be spawned |
| `agents/claude/agent-builder.md` | Claude Code definition |
| `skills/skill-authoring/` | The spec it follows |
| `skills/skill-authoring/scripts/lint_collection.py` | Structural validation |

## Limitations

- **It writes, it does not publish.** No commit, no push, no version tag.
- **It does not judge quality.** The linter proves the files are consistent; only you
  can decide whether the procedure is any good.
- **Trigger testing is manual.** It proposes five prompts; you run the three positives
  and confirm they fire. There is no automated eval harness in this repository.
- **Research costs time.** For a domain with no public literature, expect a long
  intake and a short reference section — that is a signal, not a failure.
- **It will refuse to proceed** if the repository has no `AGENTS.md`/`README.md`, or if
  the request duplicates an existing skill. Both refusals are deliberate.

## How the pieces relate

```
agent-builder  → decides what to build, writes it
researcher     → knows things, produces cited notes
web-researcher → fetches one thing, returns text
```

Each layer only talks downward. `agent-builder` never researches directly, and
`researcher` never edits the collection. That is what keeps the collection
maintainable as it grows.
