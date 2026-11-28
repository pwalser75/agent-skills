# agent-skills

Portable agents and skills for OpenCode, Claude Code, and other harnesses that read
the [Agent Skills](https://agentskills.io) standard. Skills carry the know-how; agents
carry the persona and the permissions.

## Agents

- **[`researcher`](docs/agents/researcher.md)** — primary or subagent
  Scopes a topic with you, maps it with a quick search, researches the aspects you choose in cited rounds, leaves a durable knowledge base, and can turn it into PDF guides, cheat sheets or slides.
- **[`research-reviewer`](docs/agents/research-reviewer.md)** — subagent
  Reviews one generated research artifact against its knowledge base and brief in a fresh context. Launched by `researcher` before a document or deck reaches you.
- **[`web-researcher`](docs/agents/web-researcher.md)** — subagent
  Researches exactly one sub-question on the web and returns digested, cited notes. Launched by `researcher` to keep the main context clean and run questions in parallel.
- **[`agent-builder`](docs/agents/agent-builder.md)** — primary
  Turns "I want an agent that does X" into a validated addition to this collection: picks the mechanism, interviews you, always sends `researcher` for the domain's reasons, patterns and antipatterns, writes one shared body with per-tool frontmatter, documents it, lints it, and proposes the trigger test.

## Skills

- **[`web-research`](docs/skills/web-research.md)**
  Turns a question into cited evidence: search strategy, source grading, multi-source weighting, iterative rounds, conflict resolution, note format.
- **[`knowledge-base`](docs/skills/knowledge-base.md)**
  Defines how research is stored so it survives: topic intake index, knowledge-base index, source notes, provenance, open questions, retirement of disproven claims.
- **[`research-outputs`](docs/skills/research-outputs.md)**
  Turns a knowledge base into a beginner guide, professional guide, slide deck or cheat sheet, and runs an independent review before delivery.
- **[`pdf-builder`](docs/skills/pdf-builder.md)**
  Renders a Markdown document to a modern, printable PDF — Lato or another humanist sans, generous line spacing, tables, and captioned diagrams.
- **[`presentation-builder`](docs/skills/presentation-builder.md)**
  Renders a Markdown outline to a modern 16:9 deck as PowerPoint or PDF, with speaker notes, images, and a restrained visual system.
- **[`skill-authoring`](docs/skills/skill-authoring.md)**
  The spec for adding to this collection: mechanism choice, intake, research hand-off, the agent contract, evaluation, description craft, and the linter that validates the result.

---

Installation, requirements and compatibility: [docs/install.md](docs/install.md).
