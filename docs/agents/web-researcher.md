# `web-researcher`

**Type:** agent · **Mode:** subagent · **Requires:** web search and fetch tools

## What it is

A narrow, disposable worker that answers **one** sub-question from open sources and
returns notes the parent can file without re-opening the sources.

It exists for two reasons. First, context: twenty opened pages would otherwise sit in
the main conversation forever. Second, parallelism: five independent sub-questions can
be researched at the same time, each in its own window.

It deliberately has no memory, no interview, and no ability to write files. Those
constraints are what make it safe to spawn several at once.

## When it triggers

Almost never directly — it is launched by `researcher` (or `agent-builder`) when a
question deserves its own context window. You would invoke it by hand when:

- you already have a precise sub-question and no need for a conversation;
- you want three comparisons researched in parallel;
- you are debugging *why* a claim is unsupported.

Do not use it for synthesis across several sources, or for anything that needs your
input — it cannot ask.

## How to use it

From a primary agent, delegate with a self-contained brief. There is no shared
context, so include everything:

```
Use web-researcher to answer: "What are the current EU thresholds for
high-risk AI classification under Article 6, as amended?"
Boundary: EU, in force 2026, official sources preferred.
Return: answer + evidence table with grades + conflicts.
```

In OpenCode the parent needs `subagent` permission for this agent; in Claude Code,
spawn it with the Agent tool as `web-researcher`.

## What it produces

A response, not files:

```
## Answer
<2-3 sentences, confidence: high|medium|low>

## Evidence
| Claim | Source | Published | Grade | Confidence |
| ...   | <url>  | YYYY-MM   | primary | high     |

## Conflicts and gaps
## Search log
```

One row per claim, not per source. `inference` rows carry no grade, because there is
nothing to grade.

## Files

| File | Purpose |
| --- | --- |
| `agents/opencode/web-researcher.md` | OpenCode definition, edits/shell/subagents denied |
| `agents/claude/web-researcher.md` | Claude Code definition, tool allowlist |

## Limitations

- **Read-only by design.** No file writes, no shell. Large outputs come back as text,
  so the parent decides what to keep.
- **No follow-up questions.** An ambiguous sub-question produces an answer to the
  narrowest reading, stated explicitly. If that matters, ask a better question.
- **Capped at roughly eight sources.** Past that, it returns "contested" or
  "insufficient evidence" rather than padding.
- **Cannot see the parent's files** unless they are pasted into the brief, and even
  then it cannot open them in OpenCode (read/write denied).
- **Web search quality is the ceiling.** It cannot see paywalled, authenticated, or
  offline material.

## Why so restrictive

An agent that can write files and run shell, spawned five times in parallel, is an
accident waiting to happen. Returning text and denying side effects means a bad
sub-question costs tokens, not data.
