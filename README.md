# agent-skills

Portable agents and skills for OpenCode, Claude Code, and other harnesses that read
the [Agent Skills](https://agentskills.io) standard. Skills carry the know-how; agents
carry the persona and the permissions.

## Agents

### Primary agents

These are selectable in their own right. `researcher` can additionally be spawned
headless by another agent with a self-contained brief.

- **[`researcher`](docs/agents/researcher.md)**
  A research partner for a whole topic, not a search box. It interviews you about
  scope, writes a plan, maps the field, researches the aspects you pick in cited rounds,
  synthesizes across them, addresses the gaps that matter, and leaves a reusable
  knowledge base with a resumable checkpoint — then turns that base into a PDF guide,
  cheat sheet or slide deck. Use it to investigate or compare a topic, build a knowledge
  base you will extend over weeks, or produce a sourced document for a team.
- **[`agent-builder`](docs/agents/agent-builder.md)**
  The maintainer for this collection. It turns "I want an agent that does X" into a
  reviewed, documented, validated addition: it interviews you, chooses the mechanism
  (skill, agent, command or hook), sends `researcher` for the domain knowledge, writes
  one shared body with per-tool frontmatter, documents it, lints it and reports what was
  and was not tested. Use it to add a specialist, turn a repeated workflow into a skill,
  port an agent to another tool, fix a skill that never fires, or review a contribution
  before publishing.

### Subagents

These are launched by a parent agent (or by hand) and return a result to it. Neither
asks you questions, writes files or spawns further agents, so several can run at once.

- **[`web-researcher`](docs/agents/web-researcher.md)**
  A narrow worker that answers exactly one sub-question from open sources and
  returns digested notes: an answer, a graded evidence table, conflicts and a search
  log. Use it when a question deserves its own context window, when several comparisons
  should be researched in parallel, or when you need to find out why a claim is
  unsupported.
- **[`research-reviewer`](docs/agents/research-reviewer.md)**
  An independent quality gate for a finished research artifact. In a fresh context
  it checks a guide, cheat sheet or deck against the knowledge base and the intake
  brief, and returns PASS, PASS WITH FIXES or FAIL with evidence-located findings.
  `researcher` spawns it before anything reaches you; it is also worth running on an
  inherited document, a revised guide, or a deck you suspect overstates its sources.

## Skills

Research, in the order the work happens:

- **[`research-planning`](docs/skills/research-planning.md)**
  Scopes the request before any search: aspects, question mapping, depth, boundaries,
  assumptions and completion criteria, written to `process/plan.md`.
- **[`web-research`](docs/skills/web-research.md)**
  Turns a question into cited evidence: research modes, search strategy, iterative
  rounds, budgets, subagent work packages and the note format.
- **[`source-evaluation`](docs/skills/source-evaluation.md)**
  Grades the claim, not the site: authority, freshness, independence, corroboration,
  conflict handling and the A–D scale.
- **[`knowledge-synthesis`](docs/skills/knowledge-synthesis.md)**
  Turns findings into one explanation: terminology, deduplication, fact vs inference,
  relationships, trade-offs and preserved disagreements.
- **[`knowledge-base`](docs/skills/knowledge-base.md)**
  Defines how research is stored so it survives: intake record, plan, round reports,
  source notes, raw excerpts, two indexes, provenance, resumable state.
- **[`knowledge-gap-analysis`](docs/skills/knowledge-gap-analysis.md)**
  Judges completeness: coverage, evidence, confidence, freshness, and whether another
  round has enough expected value to justify its cost.
- **[`research-outputs`](docs/skills/research-outputs.md)**
  Turns a knowledge base into a beginner guide, professional guide, slide deck or
  cheat sheet, and runs an independent review before delivery.

Output and collection:

- **[`pdf-builder`](docs/skills/pdf-builder.md)**
  Creates magazine-grade PDFs with HTML/CSS paged media — a print design system
  with six themes and an ink-navy house default (Lato default, Fira technical, Spectral display), six
  templates (`report`, `brief`, `guide`, `cheatsheet`, `documentation`, `book`), a
  white office-print cover (band/split press-only), charts, diagrams, fact
  sheets, running heads, footnotes and bookmarks. It is designed for ordinary
  laser/inkjet paper — no full-bleed, an under-20% ink budget per sheet — with
  per-sheet ink/edge checks. Colour is OKLCH with a contrast audit;
  A4 is the default, with A5, Letter, landscape and 16:9. It lints layout,
  reports every sheet and runs print preflight; renders with Vivliostyle or
  plain Chromium. Ships a nine-page showcase, a component specimen and a
  catalogue of print devices.
- **[`presentation-builder`](docs/skills/presentation-builder.md)**
  Renders a Markdown outline to a modern 16:9 deck as PowerPoint or PDF, with
  speaker notes, images, and a restrained visual system.
- **[`skill-authoring`](docs/skills/skill-authoring.md)**
  The spec for adding to this collection: mechanism choice, intake, research
  hand-off, the agent contract, evaluation, description craft, and the linter that
  validates the result.

---

Installation, requirements and compatibility: [docs/install.md](docs/install.md).
