# agent-skills

Portable agents and skills for OpenCode, Claude Code, and other harnesses that read
the [Agent Skills](https://agentskills.io) standard. Skills carry the know-how; agents
carry the persona and the permissions.

## Agents

- **[`researcher`](docs/agents/researcher.md)** — primary or subagent
  Interviews you about a research question, plans the work, gathers cited sources, writes a knowledge base, and can turn it into a PDF guide or a slide deck.
- **[`web-researcher`](docs/agents/web-researcher.md)** — subagent
  Researches exactly one sub-question on the web and returns digested, cited notes. Launched by `researcher` to keep the main context clean and run questions in parallel.
- **[`agent-builder`](docs/agents/agent-builder.md)** — primary
  Turns "I want an agent that does X" into a validated addition to this collection: picks the mechanism, interviews you, researches the domain, writes one shared body with per-tool frontmatter, documents it, lints it, and proposes the trigger test.

## Skills

- **[`web-research`](docs/skills/web-research.md)**
  Turns a question into cited evidence: search strategy, source grading, conflict resolution, note format.
- **[`knowledge-base`](docs/skills/knowledge-base.md)**
  Defines how research is stored so it survives: topic index, source notes, provenance, open questions, retirement of disproven claims.
- **[`pdf-builder`](docs/skills/pdf-builder.md)**
  Renders a Markdown document to a modern, printable PDF — Lato or another humanist sans, generous line spacing, tables, and captioned diagrams.
- **[`presentation-builder`](docs/skills/presentation-builder.md)**
  Renders a Markdown outline to a modern 16:9 deck as PowerPoint or PDF, with speaker notes, images, and a restrained visual system.
- **[`skill-authoring`](docs/skills/skill-authoring.md)**
  The spec for adding to this collection: mechanism choice, intake, research hand-off, the agent contract, evaluation, description craft, and the linter that validates the result.

---

Installation, requirements and compatibility: [docs/install.md](docs/install.md).
