---
name: Source Evaluation
description: Decide how much weight a source and a specific claim deserve — authority, relevance, freshness, evidence quality, bias, independence and corroboration — and record the grade so a reader can recheck it. Use before trusting a source for a load-bearing claim, when two sources disagree, when a claim looks authoritative only because it is repeated, or when building or auditing a source register.
---

# Source evaluation

A source is not a truth value. It is evidence for one claim, in one context, at one
moment. Grade the **claim**, not the site: a regulator is authoritative on what the
regulation says and has no special authority on whether it works; a vendor is grade A
on its own price list and grade C on its competitor comparison.

## Dimensions

Judge each source on all of these, in context, and write down the ones that changed
your mind:

1. **Authority** — is the author or publisher qualified, and do they own the fact?
   Is this a primary record or a description of one?
2. **Relevance** — does it address the exact question, version, population,
   jurisdiction and time period? A study of a different population is not corroboration.
3. **Evidence quality** — data, citations, reproducible method, specification, direct
   observation? Or assertion with a confident tone?
4. **Freshness** — current enough for this claim? Foundational sources stay valid;
   prices, roles, versions and enforcement practice do not.
5. **Bias and incentives** — commercial, political, institutional, personal. An
   interested source can still be right; it cannot be the only source.
6. **Specificity** — does it explain the mechanism, or only the conclusion?
7. **Corroboration** — is the claim independently supported? Independence is about
   origin, not count.
8. **Traceability** — can a reader locate the exact passage? A locator is what makes
   the claim auditable.

`references/grading.md` carries the tier table, the signals that discriminate, the
recency rules and the conflict procedure. Read it when the grade is not obvious.

## Procedure

1. **Identify the claim.** Write it as one sentence before judging the source. "The
   source is good" is not an evaluation; "this source supports this claim, at this
   grade" is.
2. **Classify the source type.** Primary, authoritative secondary, interested,
   community — then check whether the type is actually right for this claim.
3. **Ask the claim-level questions.** Does the source support this exact claim, or a
   narrower/broader one? Is it fact, inference, recommendation or opinion? Is it
   version-specific? Could it be stale?
4. **Test independence.** Trace one hop. If two sources converge on the same press
   release, dataset or summary, they are one source. Say so in the note.
5. **Assign the grade.** `A` primary, `B` reputable secondary, `C` interested party,
   `D` unverified community. Inference gets no grade, ever.
6. **Record the caveat.** When a source is authoritative on one claim and interested on
   another, write both down rather than splitting it into two notes: `grade` is the
   dominant grade, and `grade_exceptions` in the frontmatter carries the rest.
7. **Escalate only for load-bearing claims.** Grading every incidental sentence is
   wasted effort; grading the sentence the answer rests on is the whole job.

## Calibrated language

Match the verb to the evidence. These distinctions survive into the knowledge base and
the final document:

| Evidence | Write |
| --- | --- |
| Normative text | "The specification requires…" |
| Official product behaviour | "The documentation describes…" |
| Study result | "The study found…" |
| Your reasoning across sources | "This suggests…" (also mark it as inference) |
| Common practice | "A common recommendation is…" |
| Thin or conflicting evidence | "Evidence is limited…" |

Flattening "may" into "will" is a fabrication, not a style choice.

## Independence and corroboration

- **Two independent sources for every load-bearing claim**, four maximum. A third is
  worth opening only when it contradicts, adds a number, or is more authoritative.
- **Agreement is not independence.** Ten articles quoting one press release are one
  source. Two analysts using one dataset are one source, twice. Two documents from the
  same publisher are one voice unless they record genuinely different facts — a vendor's
  API spec and status page corroborate scope, not independence.
- **A low-grade source can be the only evidence for lived experience.** Label it as
  such; do not promote it to fact or discard it as useless.
- **Consensus in a poisoned corpus still looks like consensus.** Recency and
  independence checks help; they do not prove the field is right.

## When sources disagree

1. Check they answer the same question — different definitions, populations or windows
   are not a conflict.
2. Compare methods, not conclusions. The source that says how it counted usually wins.
3. Prefer primary, then more recent, then the less interested party.
4. If it remains unresolved, report both with their numbers, say which you would act
   on and why, and what evidence would settle it.
5. Never average figures into a number no source published. That is a new number with
   no provenance.

## Registry metadata

Record enough that the note can be rechecked without reopening the source:

| Field | Notes |
| --- | --- |
| Stable ID | The note slug; never renumbered or renamed |
| Title | What the source establishes, not the publisher's headline |
| Author / publisher | The organisation, not the domain |
| URL | Canonical, stable form |
| Source type | primary / secondary / vendor / community / internal |
| Published / updated | As printed; `unknown` rather than guessed |
| Accessed | The date you actually fetched it |
| Version / jurisdiction | When the claim is versioned or legal |
| Grade | A–D for the claim, not the site |
| Inspection status | Inspected, or discovered but not opened |
| Supported claims | Which aspects and questions it serves |
| Limitations | Bias, sample, age, paywall, translation |

Never invent metadata. A source you did not open is marked as discovered, not verified.

## AI-generated and summary content

Treat it as a pointer, not a source. Use it to find vocabulary and candidate citations,
then open the citations. A page that summarises other summaries is one hop away from
the evidence, not evidence.

## Output

A short evaluation, not an essay:

```
## Claim
<one sentence>

## Grade
A | B | C | D — <one line why>

## Corroboration
<independent sources, what they share, and what is still single-source>

## Caveats
<what this source cannot establish, and what would>
```

When you are grading a whole source rather than one claim, say which claims the grade
applies to and which are exceptions.
