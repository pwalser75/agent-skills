# `agent-builder`

**Type:** agent · **Mode:** primary · **Requires:** `researcher`, `skill-authoring`

## What it is

The maintainer. It turns "I want an agent that does X" into a reviewed, documented,
validated addition to this collection — the right mechanism, one body with per-tool
frontmatter, a docs page, a README row, a version bump and a clean linter run.

It is an orchestrator, not a generator. It does not invent the domain knowledge a
specialist needs; it sends `researcher` to gather it, then distils the notes into
`references/`. That is the difference between a skill backed by citations and a skill
that confidently restates the model's priors. Every build gets that pass, however
familiar the domain feels — the priors are usually what the research corrects.

It also refuses more often than it used to. If nothing fails today, or the request is
really a rule that must always hold, it says so and proposes a memory file, a command,
a hook or a script instead of a skill nobody needs.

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

1. **Frame** — trigger sentences, result, what fails today, audience, inputs,
   boundaries, determinism, domain knowledge; plus the five agent contract fields when
   the thing is an agent.
2. **Baseline** — name the specific failure, from three real tasks run without the new
   skill. Nothing fails, nothing gets built.
3. **Search** — check the collection for an existing skill worth extending instead.
4. **Decide the mechanism** — skill, agent, both, command, hook or script, with one
   sentence of reasoning before any file is written.
5. **Research** — always. Write a topic intake index, spawn `researcher` with questions
   about why, best practices, patterns and antipatterns, then distil the knowledge base
   into `references/` as an expert brief.
6. **Write** — `SKILL.md`, references, scripts, for an agent the shared body plus the
   two frontmatter overlays and the render, docs, README row, version and changelog
   reason.
7. **Validate** — run `lint_collection.py`, then smoke-test the bundled scripts.
8. **Evaluate** — five trigger prompts and three real tasks; check outcomes, not the
   agent's claim that it worked.
9. **Report** — the mechanism chosen, assumptions, what was and was not tested, the
   version bump, and what to check before publishing.

Nothing is committed. `git diff` is the review.

## What it produces

```
skills/<id>/SKILL.md
skills/<id>/references/*.md
skills/<id>/scripts/*            (only if something is deterministic)
agents/<name>/agent.md           (only if it is an agent: the shared body)
agents/<name>/opencode.yaml      (its frontmatter, per tool)
agents/<name>/claude.yaml
agents/opencode/<name>.md        (rendered, do not edit)
agents/claude/<name>.md          (rendered, do not edit)
docs/skills/<id>.md | docs/agents/<name>.md
README.md                        (one new table row)
.claude-plugin/plugin.json       (version bump)
```

## Files

| File | Purpose |
| --- | --- |
| `agents/agent-builder/agent.md` | Shared description and body |
| `agents/agent-builder/opencode.yaml` | OpenCode frontmatter; only `researcher` may be spawned |
| `agents/agent-builder/claude.yaml` | Claude Code frontmatter |
| `scripts/render_agents.py` | Renders the per-tool files; `--check` proves they are current |
| `skills/skill-authoring/` | The spec it follows |
| `skills/skill-authoring/references/mechanisms.md` | Mechanism and multi-agent evidence |
| `skills/skill-authoring/references/agent-contract.md` | Contract, permissions, delegation |
| `skills/skill-authoring/references/evaluation.md` | Trigger and behavioural testing |
| `skills/skill-authoring/scripts/lint_collection.py` | Structural validation |

## Limitations

- **It writes, it does not publish.** No commit, no push, no version tag.
- **It does not judge quality.** The linter proves the files are consistent; only you
  can decide whether the procedure is any good.
- **Testing is manual and honest about it.** It runs five trigger prompts and three
  real tasks where it can, but there is no automated eval harness in this repository,
  and it is instructed to say "not run" rather than imply otherwise.
- **The twenty-query trigger eval is proposed, not executed.** For a public release you
  still have to collect the positives, near-misses and explicit invocations.
- **Research costs time, and it is not optional.** Depth scales with the domain — one
  scoped question for a single-step skill, several aspects for a broad one — but the
  pass always runs. For a domain with no public literature, expect a short reference
  section and a long assumptions list; that is a signal, not a failure.
- **It cannot make a domain expert by itself.** The researcher supplies the evidence;
  you still have to judge whether the distilled reference is good.
- **It will refuse to proceed** if the repository has no `AGENTS.md`/`README.md`, if the
  request duplicates an existing skill, or if the problem is a rule that belongs in a
  hook rather than a prompt. All three refusals are deliberate.

## How the pieces relate

```
agent-builder  → decides what to build, writes and evaluates it
researcher     → knows things, produces cited notes
web-researcher → fetches one thing, returns text
```

Each layer only talks downward. `agent-builder` never researches directly, and
`researcher` never edits the collection. That is what keeps the collection
maintainable as it grows.
