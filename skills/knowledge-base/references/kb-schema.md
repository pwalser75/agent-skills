# Knowledge base schema

Read this when adding a note type, when a frontmatter field's meaning is unclear, or
when writing either index. Field names are deliberately few; do not add fields without a
reason that survives being explained to someone else.

## Directory and naming

```
research/<topic-slug>/
  index.md
  STATUS.md
  run.json
  knowledge-base/
    index.md
    questions.md
    <aspect>.md
    sources/
      index.md
      <source-slug>.md
      raw/<source-slug>.<ext>
    assets/
  output/
```

| Rule | Detail |
| --- | --- |
| Topic slug | Lowercase kebab-case, stable. `eu-ai-act-credit-scoring`, not `EU AI Act` |
| Source slug | Lowercase kebab-case, describes origin and subject: `eur-lex-ai-act-art-6` |
| Aspect slug | Lowercase kebab-case, matches a row in the root index: `enforcement-practice` |
| One note per source | The note ID is the filename stem, without extension |
| Dated re-fetch | `<slug>-YYYY-MM-DD.md` when the same page changes |
| No nesting in `sources/` | Flat except `raw/`; depth in a knowledge base is confusing, not organised |
| Raw files | `sources/raw/<source-slug>.<ext>`; never edited |

## `index.md` (root) — the intake record

```markdown
# <Topic>

**Status:** scoping | researching | blocked | answered | partial | contested
**Created:** 2026-11-28
**Updated:** 2026-11-28
**Knowledge base:** [knowledge-base/index.md](knowledge-base/index.md)
**Budget:** quick | standard | deep

## Requested
> <the initial prompt, verbatim>

## Scope
<what is in and out>

## Clarifications
| Question | Answer |
| --- | --- |
| What exactly within this topic? | <user's answer> |
| What will you do with the answer? | <decision, audience, depth> |
| Boundary? | <recency, jurisdiction, version, sources> |

## Topic map
| Aspect | Why it matters | Candidate questions | Source types |
| --- | --- | --- | --- |

## Must answer
1. <question>

## Nice to have
1. <question>

## Aspects for deep research
| Aspect | Why it matters | Status |

## Boundary
| Dimension | Value |

## Reference material
| Path or URL | What it is | How used |

## Assumptions
## Decisions and session log
## Deliverables
| Artifact | Path | Review |
```

This file records the conversation and the agreements. It must not accumulate findings;
those belong in the knowledge base. When the scope changes, update it and add a dated
line to the log.

## `knowledge-base/index.md` — the answer

```markdown
# <Topic> — knowledge base

**Status:** draft | answered | partial | contested
**As of:** 2026-11-28
**Scope:** [../index.md](../index.md)
**Questions:** [questions.md](questions.md)
**Source register:** [sources/index.md](sources/index.md)

## Bottom line

<Three to five sentences a stranger can act on. The answer first, then the main
uncertainty.>

## Answer
### 1. <Must-answer question>
<One short paragraph, complete sentences.>

*Confidence: high — supported by `note-a` and `note-b` (independent).*

## Confidence
| Question | Confidence | Why | Would change if |

## What the evidence does not support

## Open questions

## Reading path

## Map
| File | Covers |

## Evidence
- [Source register](sources/index.md) — every note, its publisher, grade and date.
```

`Status: draft` is the normal state after Round 1: it means the answer is provisional but
usable. `Status: contested` is a legitimate final outcome and must not be dressed up as
`answered`. A reader who is told "contested" can act; a reader who is told a false
certainty cannot.

### Readability contract

`knowledge-base/index.md` is the entry point, so it is written for a reader, not for a
diff. Keep it to **800–1,500 words**. Use complete sentences; no slash-separated
fragments. Put dense tables, effect-size inventories and nuance in aspect notes. Cite at
most two notes per sentence, using note IDs. After writing it, read it as if you know
nothing about the topic; rewrite any sentence that requires a note to parse.

## `STATUS.md` — the run checkpoint

```markdown
# Status — <topic>

**State:** scoping | researching | blocked | complete
**Updated:** 2026-11-28 16:40
**Round:** 2 of 5
**Sources:** 8 of 12
**Answer:** draft | partial | answered | contested

## What exists
## What is missing
## Next step
```

Update it after every round, before the model call that could fail. A future session reads
it first. `State: blocked` records a provider or tool failure, what exists, what is
missing and the next action.

## `run.json` — the run summary

```json
{
  "topic": "example-topic",
  "status": "partial",
  "budget": "standard",
  "rounds": 3,
  "sources": 12,
  "grades": {"A": 6, "B": 5, "C": 1, "D": 0},
  "updated": "2026-11-28"
}
```

Written at the end, and refreshed when a run is blocked. It answers "how much did this
cost in rounds and sources?" without reading the whole KB.

## Source budget and mixing

Two independent sources per must-answer question, four maximum; 8–12 sources for
`standard`. A third source is worth opening only when it contradicts, adds a number, or is
more authoritative. At least half of the load-bearing sources should be primary or
official. Wikipedia, forums and vendor blogs may define terms or point to sources; they
are not the sole source for a ratio, temperature, price, safety claim or legal obligation.

## `sources/index.md` — the register

```markdown
# Sources

| Note | Publisher | Grade | Published | Used in |
| --- | --- | --- | --- | --- |
| [`note-a`](note-a.md) | <publisher> | A | 2026-03 | <aspect / answer> |
```

One row per source note. It is the fastest way to see what the base rests on and which
claims have only one kind of evidence.

## `sources/<slug>.md` frontmatter

```yaml
---
id: eur-lex-ai-act-art-6            # must equal the filename stem
title: "AI Act, Article 6 — classification rules"
source_url: https://eur-lex.europa.eu/...
source_type: primary                # primary | secondary | vendor | community | internal
publisher: European Union
published: 2024-07-12               # as printed by the source; may be a year or range
accessed: 2026-11-28
version: "Regulation (EU) 2024/1689"
grade: A                            # A-D, see table below
confidence: high                    # high | medium | low
raw_file: raw/eur-lex-ai-act-art-6.pdf   # optional, relative to sources/
tags: [regulation, high-risk, credit-scoring]
---
```

| Field | Required | Notes |
| --- | --- | --- |
| `id` | yes | Filename stem. Mismatch breaks every link to the note |
| `title` | yes | What the source establishes, not the publisher's headline |
| `source_url` | yes* | `internal` and `inference` notes use `n/a` |
| `source_type` | yes | Drives how much weight the claim carries |
| `publisher` | yes | The organisation, not the domain |
| `published` | yes | Unknown is `unknown`, never omitted or guessed |
| `accessed` | yes | ISO date you fetched it |
| `version` | when versioned | Product version, regulation number, standard edition |
| `grade` | yes | See grading below |
| `confidence` | yes | Your confidence in the *digest*, not in the publisher |
| `raw_file` | when stored | Path relative to `sources/`; user files and snapshots |
| `tags` | optional | Lowercase, kebab-case, reused across topics |

\* An `inference` note has no URL: it records reasoning across other notes and must
list `derived_from: [note-id, note-id]` instead.

For every cited web source, save a dated excerpt to
`sources/raw/<slug>-YYYY-MM-DD.md` with the URL, access date and locator, and set
`raw_file: raw/<slug>-YYYY-MM-DD.md`. User-provided files are copied in full. A changed
page gets a new dated file; the old one is never edited.

## `knowledge-base/<aspect>.md` — one synthesis per aspect

An aspect note is optional. Write one when the topic has several slices that deserve
their own argument, or when `index.md` would otherwise exceed a screen per question.

```yaml
---
id: enforcement-practice
title: "How enforcement has actually worked in practice"
confidence: medium
sources: [note-a, note-b]
updated: 2026-11-28
---
```

Body: `## What we know`, `## What is contested`, `## What is unknown`, `## Sources`. Every
load-bearing sentence points at a source note. An aspect note may reason across sources,
but it must label inference and must not present it as reported fact.

## Grades

| Grade | Meaning | Typical source |
| --- | --- | --- |
| A | Authoritative primary | Law, standard, official docs, the vendor's own spec, audited filing |
| B | Reputable secondary | Peer-reviewed study, regulator summary, established trade press |
| C | Interested party | Vendor marketing, advocacy, sponsored research, consultant blog |
| D | Unverified community | Forum, social post, unreviewed wiki, AI-generated summary |
| — | Inference | Your reasoning; never graded |

Grade the **claim**, not the site. A vendor page is grade C on its own product's
superiority and grade A on its own pricing and API limits. Record the exception in the
note so the next reader does not have to rediscover it.

## Weighing several sources on one claim

1. Higher grade first.
2. Then independence: two notes that trace to the same press release are one source.
3. Then recency for fast-moving facts, the consolidated text for law and standards.
4. Then method: the source that says how it counted beats the one that asserts.

Record every source for a load-bearing claim, not just the winner. "Confirmed by three
independent sources" is a result; "three sources" is not, if they share an origin.

## Note body

```markdown
## Summary
Two or three sentences. What this source establishes, in your words.

## Key points
- One idea per bullet.
- Numbers with unit, base, year and definition.

## Quotes
> "exact wording" — §4.2

## Analysis
Your reasoning across *other* sources. Clearly inference, not reported fact.

## Conflicts
Where this source disagrees with another note, and which you find more credible.

## Update
- 2026-11-28: the regulator published the final guidance; §3 changed.

## Retired
- 2026-11-28: earlier reading of §6(3) superseded by the consolidated text.
```

Omit sections that are empty rather than writing "N/A" — absence is information too,
but only if it is not noise.

## `questions.md`

```markdown
## Budget
- Depth: standard
- Rounds: 0 / 5
- Sources: 0 / 12

## Must answer
- [x] Q1 — settled by `sources/note-a`
- [ ] Q2 — no public source; see dead end below

## Nice to have
- [ ] Q3

## Search rounds
### Round 1 — 2026-11-28
- Queries: <the two or three that worked>
- Settled: Q1
- Opened: Q4 (new)
- Next: <the question the next round must answer>

## Dead ends
- 2026-11-28 — searched EUR-Lex, ESAs, three industry surveys. No public data on
  enforcement practice before 2026. Would need an FOI request or a practitioner
  interview.
```

Keep it current. It is the agent's working memory across sessions and the first thing a
successor should read after the KB index.

## Lifecycle

1. Ask Q1, then create the root `index.md`; fill the Clarifications table as answers
   arrive.
2. Add the orientation aspect table and the agreed aspects to it.
3. Create `knowledge-base/` with a **draft** `index.md`, `questions.md`,
   `sources/index.md` and `STATUS.md` after the scope is agreed.
4. Ingest one source note as you go, never in a batch at the end — you lose the context
   that made the extraction meaningful. Save a dated raw excerpt, add one row to
   `sources/index.md`, and update `STATUS.md` after every round.
5. Rewrite the provisional `knowledge-base/index.md` after every round. Write aspect
   notes once their sources exist, then rewrite the index last.
6. Re-read the KB index against the root index and fix what does not answer the question
   asked. Apply the readability contract.
7. Write `run.json` and set `STATUS.md` to `complete` with the final answer status.
8. Outputs go to `output/` on request, via the `research-outputs` skill.
