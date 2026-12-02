# `source-evaluation`

**Type:** skill · **Requires:** nothing

## What it is

The judgement layer between finding a source and relying on it: grade the claim — not the
site — on authority, relevance, evidence quality, freshness, bias, specificity,
corroboration and traceability. It also defines independence (ten articles quoting one
press release are one source), the recency rules per claim type, and the procedure for
real conflicts.

It is separate from `web-research` on purpose. Search is mechanical and can be delegated;
judging evidence is the part that decides the answer and should be visible as its own
step.

## When it triggers

- Before a source supports a load-bearing claim.
- When two good sources disagree.
- When a claim looks authoritative because it is repeated everywhere.
- When building or auditing a source register, or deciding whether a source is primary,
  secondary, interested or community.
- When a number, price, legal obligation or safety claim rests on one page.

It should **not** fire for your own files, or for a source whose role is already settled
and uncontested.

## How to use it

Usually loaded by `researcher` and `web-researcher` while digesting. On its own:

```
@source-evaluation is this vendor benchmark credible for latency claims about
their own product, and what grade does the 40% figure deserve?
```

It returns a short evaluation:

```
## Claim
<one sentence>

## Grade
A | B | C | D — <why>

## Corroboration
<independent sources, what they share, what is still single-source>

## Caveats
<what this source cannot establish, and what would>
```

The detailed tier table, the signals that discriminate strong from weak sources, the
recency table and the conflict procedure are in `references/grading.md`.

## The grades

| Grade | Meaning | Typical source |
| --- | --- | --- |
| A | Authoritative primary | Law, standard, official docs, the vendor's own spec |
| B | Reputable secondary | Peer-reviewed study, regulator summary, trade press |
| C | Interested party | Vendor marketing, advocacy, sponsored research |
| D | Unverified community | Forum, social post, unreviewed wiki, AI summary |
| — | Inference | Your reasoning; never graded |

A source can hold different grades for different claims. Write the exception down.

## Files

| File | When to read it |
| --- | --- |
| `skills/source-evaluation/SKILL.md` | Always, when the skill loads |
| `skills/source-evaluation/references/grading.md` | Tiers, discriminating signals, recency, conflicts |

## Limitations

- **Grading is judgement, not measurement.** Two careful people can disagree; what matters
  is that the grade is argued and written down.
- **It cannot see a poisoned corpus.** If the whole field repeats one wrong number,
  independence checks will not save you.
- **It does not fetch or verify.** It judges what was opened; a fabricated page still has a
  plausible grade until someone notices.
- **Interest is not disqualification.** A vendor is the best source for its own price and
  the worst for its competitor comparison; the skill records both.
- **Grades are only as good as the locator.** Without a section, heading or page, the claim
  cannot be rechecked.
