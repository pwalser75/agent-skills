# `knowledge-synthesis`

**Type:** skill · **Requires:** nothing

## What it is

The reasoning step between collected findings and a written knowledge base: normalize
terminology, deduplicate, separate fact from inference, explain how the parts relate,
reconcile or preserve disagreements, and name the trade-offs. It is what turns a pile of
well-sourced notes into an explanation someone can act on.

It also covers the cross-cutting pass — what happens when aspects meet — because
relationships are where most research stops early and where most of the insight is.

## When it triggers

- After a research round, when findings must become one argument.
- After several subagent reports arrive and need merging.
- When two sources disagree and the disagreement must be preserved or resolved.
- When the interactions between aspects matter more than each aspect alone.
- When an aspect document starts duplicating another one.

It should **not** fire while you are still collecting the first evidence. Synthesis of
nothing is a plausible-sounding essay.

## How to use it

Loaded by `researcher` in every round after the first. On its own:

```
@knowledge-synthesis reconcile the throughput and durability notes in
research/kafka/knowledge-base/sources/ and tell me what the trade-off actually is.
```

## What it produces

An integration-ready synthesis:

- the executive answer, in a few sentences;
- canonical terms and definitions, with aliases recorded;
- the mechanisms or arguments that explain the topic;
- relationships, dependencies and trade-offs;
- contradictions, uncertainty, and what would resolve them;
- source-note IDs for load-bearing claims;
- the knowledge documents to create or update, and which ones they supersede.

The `knowledge-base` skill owns where the result is stored; this skill owns the reasoning
that produces it.

## How it thinks

| Material | Structure |
| --- | --- |
| Concept | purpose → mechanism → consequence |
| Component | responsibility → interactions → failure behaviour |
| Decision | problem → alternatives → criteria → trade-offs |
| History | timeline → change → cause → impact |
| Disagreement | claim A vs claim B → scope difference → evidence → conclusion |
| Process | end-to-end flow → stages → state transitions → edge cases |

## Files

| File | When to read it |
| --- | --- |
| `skills/knowledge-synthesis/SKILL.md` | Always, when the skill loads |

## Limitations

- **It cannot manufacture evidence.** Where the notes are thin, the synthesis must be thin
  and say so.
- **It cannot settle a real disagreement.** It can explain what would settle it; it must
  not average the two positions into false consensus.
- **Inference can look like fact.** The skill labels it; a careless writer can remove the
  label. That is a review finding, not a synthesis step.
- **It does not write the knowledge base.** Storage, links, IDs and provenance belong to
  `knowledge-base`.
- **Cross-cutting insight is bounded by coverage.** A relationship nobody researched is a
  gap, not a synthesis.
