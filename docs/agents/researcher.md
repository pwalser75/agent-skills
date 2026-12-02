# `researcher`

**Type:** agent · **Mode:** primary or subagent · **Requires:** nothing (uses `research-planning`, `web-research`, `source-evaluation`, `knowledge-synthesis`, `knowledge-base`, `knowledge-gap-analysis`, `research-outputs`, `pdf-builder`, `presentation-builder`, and the `research-reviewer` subagent)

## What it is

A research partner that behaves like a person you hired rather than a search box. It
scopes the topic with you, writes a plan, maps the field with a quick search, asks which
aspects deserve depth, researches them in cited rounds, synthesizes across them, closes
the gaps that would change the answer, and leaves a knowledge base you can keep. When
you ask, it turns that base into a PDF guide, a cheat sheet, or a slide deck — and has
each artifact reviewed by an independent agent before you see it.

The design bet is that *scope and evidence handling* are the hard parts of research, not
retrieval. So it does not start with forty searches: it asks what exactly you need,
writes down what "done" means, spends a small fixed budget learning the shape of the
field, then lets you choose where the depth goes.

The second bet is that **the knowledge base, not the transcript, is the product**. Every
round leaves a provisional answer and a checkpoint, so an interrupted run is still
usable, and a later session can continue instead of starting over.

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
2. **Scope.** It asks exactly one question per turn: what exactly within the topic
   matters, what you will do with the answer and how deep, then the boundary. It does not
   search or create the knowledge base until the scope is locked.
3. **Plan.** It writes `process/plan.md`: scope, 5–7 aspects, questions mapped
   to aspects, depth, boundaries, assumptions and completion criteria. It shows you the
   plan in five lines before the expensive part.
4. **Overview.** Three to five quick searches map the vocabulary, the sub-topics, the
   authoritative sources, and the areas that are mostly marketing. No source notes yet.
   It creates a draft answer and a checkpoint.
5. **Aspect choice.** It shows the aspect table and asks which aspects to research in
   depth, which to skip, and whether you have reference material — files, URLs, internal
   notes.
6. **Rounds.** It researches within a depth budget: `quick` (1–2 rounds, ≤6 sources),
   `standard` (3–5 rounds, ≤12 sources) or `deep` (up to 10 rounds, ≤25 sources). Round 2
   covers the aspects, Round 3 the interactions between them, and later rounds only the
   gaps that would change the answer. It stops at two independent sources per question or
   at the budget, then writes.
7. **Knowledge base.** It writes a provisional answer after Round 1 and rewrites it after
   every round, so an interrupted session still has an answer. `STATUS.md` and `run.json`
   record where the run stopped.
8. **Outputs.** Only on request: beginner guide, professional guide, slides, or cheat
   sheet, each length-budgeted and reviewed in a fresh context.

It writes the intake index in `research/<topic>/index.md` after the first scoping answer,
so an interrupted session keeps the conversation. Correcting the plan is far cheaper than
correcting forty notes.

## What it produces

```
research/<topic>/
├── index.md                  the request, scope, aspects, reference material, decisions
├── STATUS.md                 state, round, sources, open questions, next step
├── run.json                  state, answer, budget, rounds, grades, open gaps
├── process/                  the chronological process record
│   ├── plan.md               scope, aspects, questions, completion criteria
│   ├── round-01-overview.md
│   ├── round-02-aspects.md
│   ├── round-03-cross-cutting.md
│   ├── round-04-gap-follow-up.md
│   └── research-log.md       decisions and changes, append-only
├── knowledge-base/           the product, concept-oriented
│   ├── index.md              the answer, confidence, gaps, reading path
│   ├── questions.md          must-answer, round index, dead ends
│   ├── <aspect>.md           synthesis per deep aspect
│   ├── sources/
│   │   ├── index.md          source register: publisher, grade, date
│   │   ├── <source-slug>.md  one digest per source
│   │   └── raw/              your files and dated web excerpts, never edited
│   └── assets/               images, diagrams, data files
└── output/
    ├── <artifact>.brief.md   audience, budget, tone, visual direction
    ├── <artifact>.md         editable source
    ├── <artifact>.pdf        rendered document
    ├── <artifact>.sources.md audience + source-note map
    └── <artifact>.review.md  independent review
```

The root index is the conversation record, not the findings. The knowledge base is the
answer. The source notes are the evidence. The process record is what makes the next
session cheap.

The artifact set is proportional to the answer. A `quick` run normally writes the plan,
one or two round reports, the two indexes, `questions.md`, the source notes with raw
excerpts, `STATUS.md` and `run.json` — and no aspect documents unless a slice has its own
contested argument.

## Artifact gates

When the run produces a document or deck, it writes an artifact brief and passes these
gates before delivery: the knowledge base exists and every load-bearing claim traces to
a note; all outputs live under `research/<topic>/output/`; the page or slide count is
inside the brief; the copy matches the requested register; type sizes, serif use, tables
and diagrams pass the readability check; `research-reviewer` has reviewed the artifact;
and `output/<artifact>.sources.md` maps claims to notes. A failed gate is reported, not
hidden.

## Budget

| Depth | Rounds | Sources | Subagents | Target |
| --- | --- | --- | --- | --- |
| `quick` | 1–2 | ≤6 | ≤1 | ~10 min |
| `standard` | 3–5 | ≤12 | ≤2 | ~25 min |
| `deep` | up to 10 | ≤25 | ≤4 | ~60 min |

The agent reserves the last 20% of the budget for writing; at 80% it stops collecting and
writes what it has, stating the gaps. A run that ends with no answer is a failed run,
however many notes it collected. If no depth is given, it uses `standard`.

## Running it from another agent

A parent agent has no shared conversation and no question tool, so `researcher` runs
headless: it takes the brief from the task prompt, states its assumptions in the plan and
the root index, and returns a compact completion block.

Give it a self-contained brief, ideally with an intake index:

```
Spawn researcher. The topic index is authoritative; do not interview.
Topic: <slug>
Intake: research/<slug>/index.md
Questions: <numbered must-answer questions>
Boundary: <domain, version, jurisdiction, audience>
Reference material: <paths>
Depth: <quick | standard | deep>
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
Plan: research/<topic-slug>/process/plan.md
Rounds: <n> | Sources: <n> (A:<n> B:<n> C:<n> D:<n>) | Hosts: <n>
Budget: <quick|standard|deep> — <n>/<cap> rounds, <n>/<cap> sources
```

If the prompt is too thin to be answerable, it returns what is missing instead of
guessing. It does not create deliverables in headless mode unless the prompt asks.

On a provider or tool failure, it writes `STATUS.md` with `State: blocked`, leaves a
provisional answer if one is possible, and returns:

```
## Research blocked
Topic: <topic> — research/<topic-slug>/
Error: <what failed>
Exists: <KB index, source notes, aspects, outputs>
Missing: <the next thing to do>
Next: <the command or decision needed to continue>
```

## Files

| File | Purpose |
| --- | --- |
| `agents/researcher/agent.md` | The description and instructions, shared by both tools |
| `agents/researcher/opencode.yaml` | OpenCode frontmatter (`mode: all`, subagent allowlist) |
| `agents/researcher/claude.yaml` | Claude Code frontmatter |
| `agents/opencode/researcher.md`, `agents/claude/researcher.md` | Generated by `scripts/render_agents.py`; these are what `install.sh` links |
| `skills/research-planning/` | Scope, aspect map, questions, depth, completion criteria |
| `skills/web-research/` | Research modes, search strategy, rounds, note format |
| `skills/source-evaluation/` | Grading, independence, recency, conflicts |
| `skills/knowledge-synthesis/` | Merge, reconcile, relate, label inference |
| `skills/knowledge-base/` | Storage layout, note schema, templates, resume |
| `skills/knowledge-gap-analysis/` | Coverage assessment and the continue/stop decision |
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
- **The budget is a target, not a hard token cap.** It counts rounds, sources and
  subagents; the harness does not expose live token cost. A badly chosen `deep` run can
  still be expensive.
- **A provisional answer can be thin.** `Status: draft` is deliberate; it is better than a
  pile of notes, but it is not the final synthesis.
- **Ten rounds is the `deep` ceiling, not a promise.** A broad landscape review may hit
  the cap with questions still open; it says so rather than inventing closure.
- **Planning and gap analysis are judgement.** The scores make the reasoning visible; they
  do not make it correct. A well-executed round aimed at the wrong aspect is still wrong.
- **It depends on the search tool.** If `websearch` has no backend, it falls back to
  `webfetch` and a search-engine HTML endpoint; coverage may be narrower and it says so.
- **Deliverables are derived, not re-researched.** If the knowledge base is thin, the PDF
  will be thin too.
- **The reviewer checks support, not truth.** It verifies that claims trace to the
  knowledge base and that the artifact fits the brief. It cannot tell you the sources
  were wrong.

## Tuning it

The scoping sequence, the lifecycle, the budget presets and the stop conditions are in
the agent body; the planning rules are in `research-planning`, the evidence and storage
contracts in `web-research`, `source-evaluation` and `knowledge-base`, and the output
rules in `research-outputs`. The most useful knobs are the **depth preset** and the
**plan**: a constraint there changes every downstream decision and costs nothing.

To restrict it, add permission rules to the OpenCode file. The default allowlist permits
only `web-researcher` and `research-reviewer`; add another agent there if you want it, or
remove both to disable fan-out and the review loop. Deny `edit` outside `research/**` if
you want the write scope enforced rather than stated.
