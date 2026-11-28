# The agent contract

Read this when you have decided the thing is an agent, and before writing either
variant. A skill can be suggestive; an agent needs boundaries, because it acts over
many turns with tools.

## Five mandatory fields

| Field | Content | Why |
| --- | --- | --- |
| **Role** | Name and decision scope | Stops work outside competence |
| **Objective** | Verifiable deliverable | "Merged PR that passes CI" beats "responsible for quality" |
| **Read scope** | Files, records, tools it may read | Prevents overload and leakage |
| **Write scope** | Files, records, branches it may modify | Prevents conflicts |
| **Handoff** | Output schema, recipient, triggers | Parseable, auditable transfer |

Write all five into the agent body under `## Contract`, in one or two lines each. A
reader should be able to tell from that section alone whether this agent is allowed to
change anything.

## A contract is only real if the harness enforces it

"You are read-only" in the body is a preference. These are controls:

- a tool list without `Write`/`Edit`,
- a deny rule for `edit`, `shell`, or `subagent`,
- a read-only mount or container,
- a turn cap (`steps` in OpenCode, `maxTurns` in Claude Code),
- a branch or review gate outside the agent.

State the boundary in prose as well, so the model does not waste a turn discovering
it — but never rely on the prose alone.

## Permission tiers

| Tier | Can do | Needs | Example |
| --- | --- | --- | --- |
| **Read-write** | Modify code or state | Isolated worktree, scoped credentials | Developer |
| **Read-only** | Read and report | No write tools, no mutation endpoints | Reviewer, auditor |
| **Proposal** | Produce a patch or plan, not apply | Write to a proposal file only | Architect |

**One writer per artefact.** Two agents editing the same branch produce conflicts no
prompt can resolve. Parallelise reads, search and review; serialise writes.

A verifier must not share the writer's context. Self-review in the same window repeats
the same assumptions; a fresh context reviewing the diff and the spec catches what the
author rationalised. That is also why the reviewer gets the spec, not the rationale.

## A subagent definition

Claude Code form, shortened. In this repository the body is written once in
`agents/<name>/agent.md`, and only the keys below are per tool: `opencode.yaml` gets
`description`, `mode`, `model`, `permissions` and `steps`, `claude.yaml` gets `tools`,
`model`, `maxTurns` and `color`. `scripts/render_agents.py` writes the file each
harness reads.

```markdown
---
name: reviewer
description: Reviews changed files against the spec. Use before opening a PR.
tools: Read, Grep, Glob
model: sonnet
maxTurns: 12
---

You are reviewing code you did not write. You receive a diff and a spec.
Check every requirement and the listed edge cases. Skip style.
Return findings as JSON: id, severity, file, line, issue, evidence.
If the spec is missing or ambiguous, stop and say what you need.
```

The design choices matter more than the wording: no write tools, a model tier suited to
the job, a turn cap, and a description short enough for a parent to decide when to
delegate.

## The delegation brief

A subagent does not inherit the parent's conversation. Every brief needs:

1. **Objective** — the deliverable and its acceptance test.
2. **Inputs** — paths, artefact references, the spec, the failing test.
3. **Boundaries** — what not to touch, which tools, when to stop and ask.
4. **Return contract** — exact shape; long output goes to a file, not the reply.

Make "ask for clarification" a legitimate outcome with a clear trigger: a missing
input, a contradiction between artefacts, or a decision above the agent's authority.
An agent that cannot ask will guess. For a primary agent, say what to ask and in which
order; for a subagent, say what to assume and what to refuse to assume.

## Design choices worth making deliberately

| Choice | Default | Change it when |
| --- | --- | --- |
| Model tier | Inherit | The job is extraction (small) or hard verification (frontier) |
| Tools | Minimal set that can finish the job | Rarely; widening is easier to justify than narrowing later |
| Turn cap | 8–15 for a subagent | A research or migration task genuinely needs more |
| Output | Structured JSON or a file path | Only if a human is the only consumer |
| Context | Clean per delegation | Long-running work needs a durable artefact, not a longer window |

Long output goes to a file, and the reply contains the path plus a summary. A 5,000-token
report pasted into a parent's context is worse than a 300-token pointer to it.

## Before you call it done

- [ ] Role, objective, read scope, write scope and handoff are written down
- [ ] Tools and permissions match the contract; a denial returns an observation, not silence
- [ ] Model, turn/step limit and isolation chosen deliberately
- [ ] Description says when to delegate; body says how to work
- [ ] Output schema is explicit; long output goes to a file
- [ ] "Ask for clarification" has a trigger
- [ ] No self-review in the same context
- [ ] Both variants exist, read the same, and differ only in frontmatter
- [ ] Tested with the real tool set and permissions, on a real task

## Sources

- Anthropic, [Create custom subagents](https://code.claude.com/docs/en/sub-agents) (2026)
- Anthropic, [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices) (2026)
- Cognition, [Don't build multi-agents](https://cognition.ai/blog/dont-build-multi-agents) (2025)
- OpenCode, [Agents](https://opencode.ai/docs/agents)
