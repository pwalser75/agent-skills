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
  scope, maps the field, researches the aspects you pick in up to ten cited rounds, and
  leaves a reusable knowledge base — then turns that base into a PDF guide, cheat sheet
  or slide deck. Use it to investigate or compare a topic, build a knowledge base you
  will extend over weeks, or produce a sourced document for a team.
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

- **[`web-research`](docs/skills/web-research.md)**
  Turns a question into cited evidence: search strategy, source grading,
  multi-source weighting, iterative rounds, conflict resolution, note format.
- **[`knowledge-base`](docs/skills/knowledge-base.md)**
  Defines how research is stored so it survives: topic intake index, knowledge-base
  index, source notes, provenance, open questions, retirement of disproven claims.
- **[`research-outputs`](docs/skills/research-outputs.md)**
  Turns a knowledge base into a beginner guide, professional guide, slide deck or
  cheat sheet, and runs an independent review before delivery.
- **[`pdf-builder`](docs/skills/pdf-builder.md)**
  Creates magazine-grade PDFs with HTML/CSS paged media and Vivliostyle — a
  Fira-based design system with three themes, four page templates, three example
  documents, a specimen, running heads, footnotes, bookmarks, palette
  enforcement and a print preflight.
- **[`presentation-builder`](docs/skills/presentation-builder.md)**
  Renders a Markdown outline to a modern 16:9 deck as PowerPoint or PDF, with
  speaker notes, images, and a restrained visual system.
- **[`skill-authoring`](docs/skills/skill-authoring.md)**
  The spec for adding to this collection: mechanism choice, intake, research
  hand-off, the agent contract, evaluation, description craft, and the linter that
  validates the result.

---

Installation, requirements and compatibility: [docs/install.md](docs/install.md).
