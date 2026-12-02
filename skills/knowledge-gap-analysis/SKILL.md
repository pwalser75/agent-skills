---
name: Knowledge Gap Analysis
description: Assess how complete a research run actually is — coverage per question and aspect, evidence strength, freshness, contradictions and remaining information gain — and decide whether another round is justified. Use after a round, before declaring research complete, when the user asks "is this enough", or when a run reaches its round or source budget with questions still open.
---

# Knowledge gap analysis

Coverage is not completion. A run can have fifty notes and no answer, or two notes and a
settled question. This skill replaces the feeling of being finished with a judgement you
can show someone.

Run it after the aspect rounds and before any follow-up round, and again before
declaring the research done.

## Evaluate each question and aspect

Score the dimensions separately. Do not collapse them into a single number: a
well-covered question with weak evidence and a thinly covered question with a primary
source are different problems with different fixes.

| Dimension | Values | The question it answers |
| --- | --- | --- |
| Coverage | not started / partial / sufficient | Is there enough material to answer? |
| Evidence | weak / moderate / strong | Is the material grade A–B and independent? |
| Confidence | low / medium / high | Would you act on the answer today? |
| Importance | critical / high / medium / low | Does the request depend on it? |
| Freshness | current / possibly stale / stale / n/a | Is the claim about yesterday's product or law? |

## Gap categories

1. Unanswered original questions.
2. High-priority aspects with thin or missing coverage.
3. Load-bearing claims with weak or single-source evidence.
4. Sources that contradict each other, or a contradiction never investigated.
5. Relationships between aspects that were never examined.
6. Unclear version, date, jurisdiction or population.
7. Practical, operational or failure-mode gaps a reader would hit immediately.
8. Primary evidence that exists but was not accessible.
9. Claims that were imported from an assumption rather than a note.

## Decide whether to resolve them

For each gap, write the search that would close it and what the answer would change.
Recommend another round only when that expected value is real:

- it is critical or high importance, **and**
- a specific search or source could plausibly resolve it, **and**
- the answer would change the conclusion, the confidence, or the advice.

Do not spend a round on:

- low-value trivia;
- re-confirming a fact that two independent sources already settle;
- a gap with no accessible evidence — record the dead end instead;
- an interesting side question the user did not ask.

## Output

```markdown
# Gap analysis — <topic>, round <n>

| Gap / question | Importance | Coverage | Evidence | Freshness | Proposed search | Expected value |
| --- | --- | --- | --- | --- | --- | --- |
| Q3: <...> | critical | partial | weak (one C) | current | <query or source> | would settle the answer |

## Verdict
continue | stop — <one sentence>

## Next round
1. <precise research question and expected information gain>
2. <...>

## Stop conditions
<what would make the next round unnecessary>
```

`continue` means another round is worth its budget. `stop` means the requested coverage
is sufficient, or the remaining gaps are not resolvable within the budget — in which
case say which.

## Completion rubric

Research is complete only when:

- every must-answer question is answered, or explicitly unresolved with a reason;
- every high-priority aspect has sufficient coverage;
- the core model and the relationships between aspects are explained;
- load-bearing claims have independent, traceable evidence;
- contradictions and limitations are visible in the answer, not buried;
- further searching has low expected information gain.

Reaching the round cap is **not** a completion criterion. Nor is exhausting the source
budget. If the budget stops the run first, the status is `partial` and the open gaps are
named.

## Honest statuses

| Status | Means |
| --- | --- |
| `answered` | The must-answer questions are settled and the gaps do not change the answer |
| `partial` | The answer is usable, but named gaps remain (budget, access, or missing evidence) |
| `contested` | Good sources disagree and the disagreement is the finding |
| `blocked` | A tool, provider or access failure stopped the run |

A `contested` result is a result. Dressing it up as `answered` is the one failure this
skill exists to prevent.
