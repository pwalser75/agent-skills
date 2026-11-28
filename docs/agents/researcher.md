# `researcher`

**Type:** agent · **Mode:** primary or subagent · **Requires:** nothing (uses `web-research`, `knowledge-base`, `pdf-builder`, `presentation-builder`)

## What it is

A research partner that behaves like a person you hired rather than a search box.
It interviews you until the question is actually answerable, plans the work, gathers
and grades sources, and writes the result into a knowledge base you can keep. When
you ask, it turns that base into a PDF guide or a slide deck.

The design bet is that *scope* is the hard part of research, not retrieval. So it
refuses to start searching until it knows what decision the answer informs — and it
tells you when your premise is wrong instead of quietly researching the wrong thing.

## When it triggers

Claude Code delegates to it when a request matches its description; in OpenCode you
select it or ask for it by name. Typical phrasings:

- "Research EU AI Act obligations for credit scoring models."
- "I need to understand the competitive landscape for X before our board meeting."
- "Build me a knowledge base on Y; I'll be adding to it over the next month."
- "Gather sources on this, then turn it into a 6-page PDF for the team."

It is a poor fit for: a single fact lookup ("what's the current repo rate"), reading
code, or a task with a known procedure — those are a search, a file, and a skill.

## How to use it

**OpenCode**

```
Use the researcher agent to look into <topic>.
```

**Claude Code**

```
claude --agent researcher "Research <topic>"
```

or, inside a session, ask for it by name. It is also available as a subagent, where
it will not interview (see Limitations).

### The loop you should expect

1. It asks 4–6 questions, one at a time: what decision this informs, which questions
   must be answered, which sources are authoritative, what the boundary is, how deep,
   which deliverable.
2. It writes `research/<topic>/brief.md` and reads it back in five lines. Correct it
   there — it is far cheaper than correcting forty notes.
3. It plans sub-questions in `questions.md`, then researches. Independent questions
   may be delegated to `web-researcher` in parallel.
4. It writes `index.md` last, with confidence per answer and explicit gaps.
5. On request: `pdf-builder` or `presentation-builder`, from the notes, not from a fresh search.

## What it produces

```
research/<topic>/
├── brief.md        what was asked, with constraints and assumptions
├── index.md        the answer, confidence, open questions, reading path
├── questions.md    sub-questions, status, dead ends
├── notes/          one digest per source, with grade and provenance
└── sources/        raw material, never edited
```

## Files

| File | Purpose |
| --- | --- |
| `agents/opencode/researcher.md` | OpenCode definition (`mode: all`) |
| `agents/claude/researcher.md` | Claude Code definition |
| `skills/web-research/` | Method, source grading, search strategy |
| `skills/knowledge-base/` | Storage layout, note schema, templates |

## Limitations

- **It cannot interview when running as a subagent.** Both harnesses strip the
  question tool from subagents, so it takes a brief from the prompt and states its
  assumptions instead. For interactive work, run it as a primary agent.
- **No paywalls, no logins.** Anything behind authentication is out of reach; it will
  report the gap rather than guess.
- **Depth is bounded by sources, not by effort.** For niche or private topics the
  honest answer is often "insufficient public evidence".
- **It does not verify your internal documents.** If you point it at a stale Wiki
  page, it will treat it as primary.
- **Deliverables are derived, not re-researched.** If the knowledge base is thin, the
  PDF will be thin too.

## Tuning it

The interview questions, the digest rules, and the stop conditions are all in the
agent body and in the two skills. The most useful knob is the **brief**: adding a
constraint there changes every downstream decision, and costs nothing.

To restrict it, add permission rules to the OpenCode file, e.g. deny `edit` outside
`research/**`, or deny `subagent` entirely if you do not want parallel fan-out.
