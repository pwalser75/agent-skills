# Knowledge base schema

Read this when adding a note type, when a frontmatter field's meaning is unclear, or
when writing the index. Field names are deliberately small in number; do not add
fields without a reason that survives being explained to someone else.

## Directory and naming

```
research/<topic-slug>/
  brief.md
  index.md
  questions.md
  notes/<source-slug>.md
  sources/<source-slug>.<ext>
  deliverables/
```

| Rule | Detail |
| --- | --- |
| Topic slug | Lowercase kebab-case, stable. `eu-ai-act-credit-scoring`, not `EU AI Act` |
| Source slug | Lowercase kebab-case, describes origin and subject: `eur-lex-ai-act-art-6` |
| One note per source | The note ID is the filename stem, without extension |
| Dated re-fetch | `<slug>-YYYY-MM-DD.md` when the same page changes |
| No nesting | Keep `notes/` flat. Depth in a knowledge base is confusing, not organised |

## `notes/<slug>.md` frontmatter

```yaml
---
id: eur-lex-ai-act-art-6            # must equal the filename stem
title: "AI Act, Article 6 — classification rules"
source_url: https://eur-lex.europa.eu/...
source_type: primary                # primary | secondary | vendor | community | internal
publisher: European Union
published: 2024-07-12               # as printed by the source; may be a year or range
accessed: 2026-03-14
version: "Regulation (EU) 2024/1689"
grade: A                            # A-D, see table below
confidence: high                    # high | medium | low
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
| `tags` | optional | Lowercase, kebab-case, reused across topics |

\* An `inference` note has no URL: it records reasoning across other notes and must
list `derived_from: [note-id, note-id]` instead.

## Grades

| Grade | Meaning | Typical source |
| --- | --- | --- |
| A | Authoritative primary | Law, standard, official docs, the vendor's own spec, audited filing |
| B | Reputable secondary | Peer-reviewed study, regulator summary, established trade press |
| C | Interested party | Vendor marketing, advocacy, sponsored research, consultant blog |
| D | Unverified community | Forum, social post, unreviewed wiki, AI-generated summary |
| — | Inference | Your reasoning; never graded |

Grade the **claim**, not the site. A vendor page is grade C on its own product's
superiority and grade A on its own pricing and API limits. Record the exception in
the note so the next reader does not have to rediscover it.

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

## Retired
- 2026-03-14: earlier reading of §6(3) superseded by the consolidated text.
```

Omit sections that are empty rather than writing "N/A" — absence is information
too, but only if it is not noise.

## `index.md` contract

```markdown
# <Topic>

**Status:** answered | partial | contested
**As of:** 2026-03-14
**Brief:** [brief.md](brief.md)

## Answer
For each question in the brief, in the order asked. One short paragraph each,
ending with confidence and the note IDs it rests on.

## Confidence
| Question | Confidence | Why | Would change if |
| --- | --- | --- | --- |

## Open questions
What remains unknown and why — no source, paywalled, contradictory, out of scope.

## Reading path
For someone new: brief → these two notes → index again.
```

`Status: contested` is a legitimate outcome and must not be dressed up as
`answered`. A reader who is told "contested" can act; a reader who is told a
false certainty cannot.

## `questions.md`

```markdown
## Must answer
- [x] Q1 — settled by `eur-lex-ai-act-art-6`
- [ ] Q2 — no public source; see dead end below

## Nice to have
- [ ] Q3

## Dead ends
- 2026-03-14 — searched EUR-Lex, ESAs, three industry surveys. No public data on
  enforcement practice before 2026. Would need an FOI request or a practitioner
  interview.
```

Keep it current. It is the agent's working memory across sessions and the first
thing a successor should read after `index.md`.

## Lifecycle

1. Create `brief.md` from the template before searching.
2. Add a `questions.md` entry per sub-question.
3. Ingest one note per source as you go, never in a batch at the end — you lose
   the context that made the extraction meaningful.
4. Close questions as notes land; record dead ends as they happen.
5. Write `index.md` last, then re-read it against the brief and fix what does not
   answer the question asked.
