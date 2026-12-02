# `web-research`

**Type:** skill · **Requires:** web search and fetch tools on the harness

## What it is

The method behind every factual claim in this collection: how to frame a question,
how to search past SEO noise, how to grade a source, how to reconcile two sources
that disagree, and how to write a note someone else can file.

It is a skill rather than an agent because it changes *how* the current worker
thinks, not *where* it works. Any agent can load it — `researcher`, `agent-builder`,
or your main session.

## When it triggers

The description is deliberately broad, because under-triggering is the common failure:

- "What's the current status of X?"
- "Compare A and B for our use case."
- "Is this vendor's claim about Y credible?"
- "Find the actual regulation behind this news article."
- "Has this changed since last year?"
- "I need a source for this number."

It should **not** fire for: reading files in a repository, recalling something from the
conversation, or a task with a fixed procedure. If it fires on those, the description
has become too greedy.

## Modes

The mode decides the search plan:

| Mode | Use when | Shape |
| --- | --- | --- |
| Landscape discovery | You need the map | Broad queries, one aspect table |
| Focused investigation | One mechanism must be answered | Narrow queries, claim notes |
| Primary-source tracing | A secondary source asserts something you must rely on | Follow citations to the document |
| Comparative research | A vs B, or several options | Same criteria, equivalent versions |
| Verification | A claim needs corroboration, or two sources conflict | Search for disconfirming evidence |
| Temporal research | Something changed, or recency matters | Explicit dates and versions |

## How to use it

You rarely invoke it explicitly — the harness advertises it and a capable agent loads
it when the description matches. To force it:

| Harness | Invocation |
| --- | --- |
| OpenCode | `@web-research` in the prompt |
| Claude Code | `/web-research` |

Typical direct use:

```
@web-research check whether the 2024 threshold in the AI Act was
amended, and give me the consolidated citation.
```

## What it produces

Notes, not prose:

```
## <sub-question>
**Answer.** ... (confidence: high|medium|low)

| Claim | Source | Locator | Published | Grade | Confidence |
| ----- | ------ | ------- | --------- | ----- | ---------- |

**Conflicts.** ...
**Gaps.** ...
**Raw excerpt.** <exact passage + URL + access date + locator>
**Search log.** queries that worked, what changed, dead ends
```

A delegated sub-question also returns its scope, relationships to other aspects, and
access limitations, so the parent can file the note without asking a second time.

Plus a search log per round — the queries that worked, what changed, and the dead ends —
which is the cheapest possible gift to the next session.

## Rounds, budget and weighting

Research is iterative, not one search deep. A round is: choose the open questions, search
and open, digest into notes, then name what the next round must settle. Ten rounds is the
`deep` ceiling; two consecutive rounds with no load-bearing change are a stop signal.

Two independent sources per load-bearing question, four maximum; 8–12 sources for a
standard run. A third source is worth opening only when it contradicts, adds a number, or
is more authoritative. If `websearch` fails its first health check, switch to `webfetch`
plus a search-engine HTML endpoint and record the fallback.

When several sources cover one claim, the note records all of them and ranks by grade
first, then independence, then recency or consolidation, then method. Ten articles
quoting one press release are one source. Never average conflicting figures into a number
no source published.

## Files

| File | When to read it |
| --- | --- |
| `skills/web-research/SKILL.md` | Always, when the skill loads |
| `skills/web-research/references/search-strategy.md` | When searching returns noise or nothing |
| `skills/source-evaluation/SKILL.md` | When a claim matters and you must weigh a source |

## Limitations

- **It cannot open paywalled or authenticated pages.** It will report the gap.
- **It has no memory.** Each invocation re-searches unless the caller supplies the
  knowledge base.
- **Grades are judgement, not measurement.** Two careful people can grade a vendor
  page differently; what matters is that the grade is explicit and argued.
- **It is not a fact-checker.** It tells you what sources say and how much they
  deserve to be believed, not what is true.
- **It does not defend against a poisoned corpus.** If your field's literature is
  wrong in the same way everywhere, consensus will look like evidence. Recency and
  independence checks help; they do not solve it.

## Why the search log matters

A research session that ends "not found" looks like a failure and is usually the most
valuable output: it tells the next person not to spend the same hour. Recording the
queries is what makes that reusable.
