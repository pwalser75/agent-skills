# `researcher`

**Type:** agent · **Mode:** primary or subagent · **Requires:** nothing (uses `web-research`, `knowledge-base`, `research-outputs`, `pdf-builder`, `presentation-builder`, and the `research-reviewer` subagent)

## What it is

A research partner that behaves like a person you hired rather than a search box. It
scopes the topic with you, maps the field with a quick search, asks which aspects deserve
depth, researches them in cited rounds, and leaves a knowledge base you can keep. When
you ask, it turns that base into a PDF guide, a cheat sheet, or a slide deck — and has
each artifact reviewed by an independent agent before you see it.

The design bet is that *scope* is the hard part of research, not retrieval. So it does
not start with forty searches: it asks what exactly you need, spends a small fixed budget
learning the shape of the field, then lets you choose where the depth goes.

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

or, inside a session, ask for it by name. It is also available as a subagent, where it
will not interview (see [Running it from another agent](#running-it-from-another-agent)).

### The loop you should expect

1. **Topic.** You name the subject; if you do not, it asks for one.
2. **Scope.** It asks, one question at a time, what exactly within the topic matters,
   what you will do with the answer, and what the boundary is.
3. **Orientation.** Three to five quick searches map the vocabulary, the sub-topics, the
   authoritative sources, and the areas that are mostly marketing. No source notes yet.
4. **Aspect choice.** It shows you the map and asks which aspects to research in depth,
   which to skip, and whether you have reference material — files, URLs, internal notes.
5. **Rounds.** Up to ten rounds of search → open → digest → decide what to search next.
   It stops early when the must-answer questions have two independent sources, or when
   two rounds add nothing.
6. **Knowledge base.** It writes the synthesis last, with confidence per answer and
   explicit gaps.
7. **Outputs.** Only on request: beginner guide, professional guide, slides, or cheat
   sheet, each reviewed in a fresh context.

It writes the intake index in `research/<topic>/index.md` as soon as the topic is named,
so an interrupted session loses at most the current round. It reads the scope back in
five lines before the research rounds; correcting it there is far cheaper than correcting
forty notes.

## What it produces

```
research/<topic>/
├── index.md                  the request, scope, aspects, reference material, decisions
├── knowledge-base/
│   ├── index.md              the answer, confidence, gaps, reading path
│   ├── questions.md          must-answer, round log, dead ends
│   ├── <aspect>.md           synthesis per deep aspect
│   ├── sources/
│   │   ├── index.md          source register: publisher, grade, date
│   │   ├── <source-slug>.md  one digest per source
│   │   └── raw/              your files and snapshots, never edited
│   └── assets/               images, diagrams, data files
└── output/
    ├── <artifact>.md         editable source
    ├── <artifact>.pdf        rendered document
    ├── <artifact>.sources.md audience + source-note map
    └── <artifact>.review.md  independent review
```

The root index is the conversation record, not the findings. The knowledge base is the
answer. The source notes are the evidence. Keeping those three apart is what makes the
result reusable.

## Running it from another agent

A parent agent has no shared conversation and no question tool, so `researcher` runs
headless: it takes the brief from the task prompt, states its assumptions, and returns a
compact completion block.

Give it a self-contained brief, ideally with an intake index:

```
Spawn researcher. The topic index is authoritative; do not interview.
Topic: <slug>
Intake: research/<slug>/index.md
Questions: <numbered must-answer questions>
Boundary: <domain, version, jurisdiction, audience>
Reference material: <paths>
Depth: <brief | working knowledge base | reference-grade>
Return: the researcher completion block and the knowledge-base index path
```

The completion block is fixed:

```
## Research complete
Topic: <topic> — research/<topic-slug>/
Status: answered | partial | contested
Coverage: <n>/<m> must-answer questions settled; <k> open
Confidence: <high|medium|low> — <the weakest load-bearing claim>
Open: <the one gap that matters most>
Knowledge base: research/<topic-slug>/knowledge-base/index.md
```

If the prompt is too thin to be answerable, it returns what is missing instead of
guessing. It does not create deliverables in headless mode unless the prompt asks.

## Files

| File | Purpose |
| --- | --- |
| `agents/researcher/agent.md` | The description and instructions, shared by both tools |
| `agents/researcher/opencode.yaml` | OpenCode frontmatter (`mode: all`, subagent allowlist) |
| `agents/researcher/claude.yaml` | Claude Code frontmatter |
| `agents/opencode/researcher.md`, `agents/claude/researcher.md` | Generated by `scripts/render_agents.py`; these are what `install.sh` links |
| `skills/web-research/` | Method, source grading, search strategy, rounds |
| `skills/knowledge-base/` | Storage layout, note schema, templates |
| `skills/research-outputs/` | The four artifact types, rendering, review loop |
| `agents/research-reviewer/` | The fresh-context reviewer used before delivery |

## Limitations

- **It cannot interview when running as a subagent.** Both harnesses strip the question
  tool from subagents, so it takes a brief from the prompt and states its assumptions
  instead. For interactive work, run it as a primary agent.
- **No paywalls, no logins.** Anything behind authentication is out of reach; it reports
  the gap rather than guessing.
- **Depth is bounded by sources, not by effort.** For niche or private topics the honest
  answer is often "insufficient public evidence".
- **It does not verify your internal documents.** If you point it at a stale Wiki page, it
  treats it as a primary source.
- **Ten rounds is a ceiling, not a promise.** A broad landscape review may hit the cap
  with questions still open; it says so rather than inventing closure.
- **Deliverables are derived, not re-researched.** If the knowledge base is thin, the PDF
  will be thin too.
- **The reviewer checks support, not truth.** It verifies that claims trace to the
  knowledge base and that the artifact fits the brief. It cannot tell you the sources
  were wrong.

## Tuning it

The interview, the aspect gate, the round cap, and the stop conditions are in the agent
body; the storage contract is in `knowledge-base`, and the output rules are in
`research-outputs`. The most useful knob is the **root index**: adding a constraint there
changes every downstream decision and costs nothing.

To restrict it, add permission rules to the OpenCode file. The default allowlist permits
only `web-researcher` and `research-reviewer`; add another agent there if you want it, or
remove both to disable fan-out and the review loop. Deny `edit` outside `research/**` if
you want the write scope enforced rather than stated.
