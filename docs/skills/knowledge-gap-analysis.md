# `knowledge-gap-analysis`

**Type:** skill · **Requires:** nothing

## What it is

The honest answer to "are we done yet". It scores coverage, evidence strength,
confidence, importance and freshness separately, lists the gap categories that matter,
and decides whether another round has enough expected value to justify its cost. It ends
with `continue` or `stop`, the next round's precise questions, and the stop conditions.

It replaces the two bad endings: stopping because the round cap was reached, and
continuing because the searching feels productive.

## When it triggers

- After the aspect rounds, and before any follow-up round.
- Before declaring research complete.
- When the user asks "is this enough?" or "what's still missing?".
- When the run reaches its round or source budget with questions still open.
- When a contradiction or a single-source claim is blocking confidence.

It should **not** fire before there is a knowledge base to analyse.

## How to use it

Loaded by `researcher` before a follow-up round and before the final answer. On its own:

```
@knowledge-gap-analysis research/eu-ai-act — what is still weak enough to
change the answer, and is another round worth it?
```

## What it produces

```
# Gap analysis — <topic>, round <n>

| Gap / question | Importance | Coverage | Evidence | Freshness | Proposed search | Expected value |
| --- | --- | --- | --- | --- | --- | --- |

## Verdict
continue | stop — <one sentence>

## Next round
1. <question and expected information gain>

## Stop conditions
<what would make the next round unnecessary>
```

## The dimensions

| Dimension | Values |
| --- | --- |
| Coverage | not started / partial / sufficient |
| Evidence | weak / moderate / strong |
| Confidence | low / medium / high |
| Importance | critical / high / medium / low |
| Freshness | current / possibly stale / stale / n/a |

They are deliberately not collapsed into one score: a well-covered question with weak
evidence and a thinly covered question with one primary source need different fixes.

## Honest statuses

`answered`, `partial`, `contested`, `blocked`. A `contested` result is a result; dressing
it up as `answered` is the failure this skill exists to prevent.

## Files

| File | When to read it |
| --- | --- |
| `skills/knowledge-gap-analysis/SKILL.md` | Always, when the skill loads |

## Limitations

- **The scores are judgement.** They make the reasoning visible; they do not measure
  quality.
- **It cannot find evidence that does not exist.** For niche or private topics the honest
  verdict is `stop` with a named dead end.
- **It does not search.** It names the search; `web-research` runs it.
- **Importance is inherited from the plan.** If the plan put the wrong aspect first, a
  perfectly executed gap analysis will still be aimed at the wrong target.
- **Budget is a convention.** The harness cannot enforce rounds or sources; the skill
  counts what happened.
