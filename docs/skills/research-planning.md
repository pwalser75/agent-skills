# `research-planning`

**Type:** skill · **Requires:** nothing

## What it is

The planning step that happens before the first search: normalize the topic, map the
aspects that matter, attach the user's questions to them, choose the depth and rounds,
set the boundaries, and write the completion criteria the run will be judged against.

It exists because the expensive research mistakes are made before retrieval starts — the
wrong question, an aspect nobody needed, a boundary nobody stated. It produces
`research/<topic>/process/plan.md`, the document a reviewer and a later session
can hold the work against.

## When it triggers

- Starting a new research topic, or a request as vague as "research X".
- Deciding which aspects deserve depth and which are background.
- Revising scope after the research shows the original framing was wrong.
- Handing a research brief to `researcher` from another agent.

It should **not** fire for a single fact lookup, or once the plan exists and the work is
just executing it. It plans; it does not search.

## How to use it

Usually loaded by `researcher` during intake. On its own:

```
@research-planning scope research/kubernetes-cost-tuning: which knobs save money,
for a platform team, current Kubernetes versions.
```

It will produce, or fill in, a plan with:

| Section | Contents |
| --- | --- |
| Request and context | Why the research exists, who reads it |
| Scope and boundaries | In, out, recency, jurisdiction, version, audience |
| Questions | Must-answer vs nice-to-have, mapped to aspects |
| Aspects | 5–7 rows with scope, depth, priority, questions |
| Strategy | Search modes, source types, parallel packages |
| Assumptions | Every gap in the brief turned into a correctable line |
| Completion criteria | What evidence and coverage would be enough |

## What it produces

`research/<topic-slug>/process/plan.md` from `templates/plan.md`. The plan is a
working document: revise it in place, and record the revision in
`process/research-log.md`.

Interactive runs present the plan in five lines and wait; autonomous runs approve it
internally, write it down and continue. If the user declines to choose aspects, take the
three highest-value rows, say which and why, and proceed.

## Files

| File | When to read it |
| --- | --- |
| `skills/research-planning/SKILL.md` | Always, when the skill loads |
| `skills/research-planning/templates/plan.md` | Writing or revising the plan |

## Limitations

- **It cannot invent the user's intent.** A brief with no objective gets assumptions, not
  certainty; the assumptions are visible in the plan for a reason.
- **Aspect maps are judgement.** Two careful planners will slice a topic differently. What
  matters is that the choice is explicit and tied to the questions.
- **It does not validate the plan against evidence.** A plausible aspect can turn out to
  have no public sources; that is discovered in the first round, and the plan is revised.
- **Depth presets are conventions, not cost control.** The harness cannot enforce a token
  budget; the plan counts rounds and sources.
- **A plan can become theatre.** If it is written after the research to look organised, it
  is worthless. Write it first, revise it honestly.
