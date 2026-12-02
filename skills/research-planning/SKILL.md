---
name: Research Planning
description: Turn a research request into a scoped, prioritized plan — aspects, questions, depth, rounds, boundaries and completion criteria — before any search happens, and revise it when the scope changes. Use when starting a topic, when a request is as vague as "research X", when deciding which aspects deserve depth, or when a research run needs its scope and success criteria written into research/<topic>/process/plan.md.
---

# Research planning

Plan before searching. The expensive mistakes are made before the first query: the
wrong question, an aspect nobody needed, a boundary never stated. Ten minutes of
planning is worth an hour of retrieval, and a plan is the artifact a reviewer can hold
the research against.

## Inputs

- Topic and context: why this is being researched, and what decision it feeds.
- Objectives and questions the user stated, in their words.
- Depth, audience, deadline, and constraints.
- An existing knowledge base, if this is an extension, refresh or verification.

If the user supplied only a topic, that is normal: the agent's scoping interview fills
the rest. If you are running headless, take what the brief gives you, state assumptions,
and proceed.

## Procedure

1. **Normalize the topic.** Write what the topic includes and excludes in one short
   paragraph. Resolve ambiguity now: same-name concepts, product vs general concept,
   current vs historical, jurisdiction, edition. A stable lowercase kebab-case slug is
   fixed here and never renamed.

2. **Classify the domain.** Technology, science, history, policy, business, health,
   craft. This selects the source hierarchy and the freshness rules that apply — a
   standard is stable for a decade, a price list is stale in a quarter.

3. **Build an aspect map.** Do not copy a fixed checklist. Consider, and keep only what
   applies:
   - definition, purpose, origins, context, terminology;
   - principles, theory, components, architecture;
   - mechanisms, workflows, lifecycle, implementation;
   - users, stakeholders, operating context, use cases;
   - benefits, limitations, risks, failure modes;
   - alternatives, comparisons, trade-offs;
   - adoption, operations, governance, direction.

   Five to seven aspects is the working range. Each row names the aspect, why it
   matters, one or two candidate questions, and the source types that would answer it.

4. **Map questions to aspects.** Every user question gets one or more aspects. Add
   only the questions needed to make the topic understandable or to close a material
   gap. Separate **must answer** from **nice to have**; the must-answer list is what
   the run is judged on.

5. **Choose the depth, then the rounds.** Depth sets the budget, not the enthusiasm.
   Use the table below. Plan rounds by purpose, not by query count:

   | Depth | Rounds | Sources | Subagents |
   | --- | --- | --- | --- |
   | `quick` | 1–2 | ≤6 | ≤1 |
   | `standard` | 3–5 | ≤12 | ≤2 |
   | `deep` | up to 10 | ≤25 | ≤4 |

   The default sequence is overview, deep aspect research, cross-cutting synthesis,
   then targeted follow-up rounds. A `quick` run may be the overview plus one aspect;
   a `deep` run adds more follow-up rounds, not more breadth for its own sake.

6. **Set the boundaries.** State recency, version or edition, geography or
   jurisdiction, technical level, audience, and what is explicitly out. An unstated
   boundary becomes an argument later.

7. **Define completion criteria.** Write the test the run must pass: which questions
   answered, which aspects covered, what evidence counts as enough, which limitations
   are acceptable. "Complete" is a coverage judgement, never "the round limit was
   reached".

8. **Record assumptions.** Ask only where ambiguity would materially change the
   answer. Every assumption is a line the user can correct before the expensive part.

## The plan artifact

Write `research/<topic-slug>/process/plan.md` from `templates/plan.md`:

```markdown
# Research Plan: <Topic>

## Request and Context
## Scope and Boundaries
## Research Objectives
## Questions to Answer
| # | Question | Priority | Aspect | Status |
## Proposed Aspects
| Aspect | Scope | Depth | Priority | Questions |
## Research Strategy
## Parallel Work Packages
## Source Strategy
## Assumptions and Exclusions
## Completion Criteria
```

The plan is a working document. Update it when the scope changes or when the research
shows the original framing was wrong, and record the change in
`process/research-log.md`. Keep the same file; do not fork a second plan.

## Approval

- **Interactive:** present a short proposal — scope, aspects, depth, completion
  criteria — and wait before launching extensive research, unless the user already said
  to proceed.
- **Autonomous or headless:** approve a reasonable plan yourself, write it down, and
  continue. Never block on a question the brief can answer; never silently widen the
  scope.

If the user declines to choose aspects, take the three highest-value rows from the map,
say which you chose and why, and proceed.

## Failure modes

| Symptom | What went wrong |
| --- | --- |
| Twenty aspects, no priorities | A taxonomy, not a plan; the run will skim all of them |
| Questions that cannot be answered by evidence | Reframe as testable questions or mark them out of scope |
| No completion criteria | The run cannot stop, so it stops when the budget dies |
| The plan is written after the research | It is a rationalisation; write it first, revise it honestly |
| Depth chosen by ambition, not by use | `deep` on a question that needs one number wastes the budget |
