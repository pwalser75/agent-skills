# Choosing the mechanism

Read this when the choice between a skill, an agent, a hook, a command or a plain
script is contested — or when someone proposes more agents and you need evidence
rather than instinct.

## The five words

| Term | What it is | What it is not |
| --- | --- | --- |
| **Model** | Weights and inference API; supplies judgement | A product. No memory, tools or permissions by itself |
| **Harness** | The runtime: loop, tools, context, permissions, orchestration, tracing | A prompt template |
| **Agent** | Model plus harness, pursuing a goal over multiple turns | A chatbot with a persona |
| **Skill** | Folder with `SKILL.md`, loaded on demand when the task matches | A tool, a subagent, or a fine-tune |
| **Workflow** | A path through LLM calls and tools fixed in code | An agent; the model does not choose the path |

An agent without a harness is a chat completion. A harness without a model is a
workflow engine. The engineering is in the seam.

## Who decides it runs, and what it guarantees

| Mechanism | Decided by | Guarantee | Use when |
| --- | --- | --- | --- |
| Memory file (`AGENTS.md`, `CLAUDE.md`) | Runtime, every turn | Advisory, always present | A short fact the model cannot discover |
| Skill | Model by description; user by name | Advisory, staged loading | A procedure or reference it should find itself |
| Slash command | User, `/name` | Deterministic trigger, advisory content | You decide exactly when a prompt runs |
| Subagent | Model or user | Separate context/tools; summary returns | Work must be isolated from the main context |
| MCP tool | Model | Typed action in an external system | The model must act outside the repository |
| Hook | Runtime, lifecycle event | Deterministic, can block | A step must happen every time, or never |
| Plugin | User, on install | Bundles the above | You are distributing capabilities |

**Rule:** judgement and variation → skill. Must happen every time → hook, deny rule or
managed setting. A prompt line is a preference, not a control.

## Skill or agent?

| Question | Skill | Agent |
| --- | --- | --- |
| Packages a procedure, convention or reference | Yes | It may load one |
| Needs its own context window, model or tool allowlist | No | Yes |
| Output is bounded and repeatable | Usually | Often open-ended |
| Requires exploration, multiple steps or delegation | No | Yes |
| A deterministic function could do it | Neither | Neither |

**Rule:** start with a skill. Promote to an agent only when you need **isolation** — a
separate context, tool set, model or permission policy — not because the task is long.
A subagent without a distinct context, tool set or policy is just a more expensive
function call. They compose: an agent can load skills; a skill can tell the agent when
to delegate.

## Workflow, agent or function?

- **Workflow** when the steps are known and separable, a wrong step is expensive, or
  predictability matters. Prompt chaining, routing, fan-out and evaluator-optimiser are
  workflows.
- **Agent** when the number of steps cannot be known in advance, the path depends on
  what is discovered, and the outcome is verifiable.
- **Deterministic function** when there is one obvious path and no judgement. Wrapping
  it in an agent adds latency, cost and failure modes.

Most production "agents" are mostly deterministic software with a few LLM calls where
judgement is needed.

## Before adding a second agent

Ask all five. If any of 1–4 is no, use a single agent, a workflow or a script.

1. Is the task decomposable?
2. Are the subtasks independent?
3. Is the value high enough for roughly fifteen times the tokens?
4. Can you verify the outcome?
5. Is the write path single?

What the evidence supports:

| Source | Setting | Result |
| --- | --- | --- |
| Anthropic (2025) | Breadth-first web research | +90.2% over a single agent; ~15× chat tokens; token spend explains most variance |
| MAST (2025) | 1,600+ traces, seven frameworks | 14 failure modes; 41–86.7% task failure; termination ownership worth +9.4pp |
| Cognition (2025–2026) | Coding agents in production | Parallel writers fragile; a clean-context reviewer finds about two bugs per PR, roughly 58% severe |

Read it as: multi-agent design spends more compute on a decomposable problem while
keeping each context small. It does not buy senior-engineer judgement from role labels,
and it does not remove tests, contracts or review.

**Coding is less parallel than research.** Most coding tasks have few truly independent
subtasks. Multi-agent coding is justified by genuinely independent workstreams — a
cross-service migration, a feature behind a pre-agreed interface, parallel reviews by
different lenses — not by one coupled change.

## Patterns, and what to watch

| Pattern | Use when | Watch out |
| --- | --- | --- |
| Prompt chaining | Steps known and separable | Errors compound |
| Routing | Heterogeneous inputs; cost tiering | Silent misroutes |
| Parallel fan-out | Read-only workers plus a synthesiser | Token cost |
| Orchestrator–workers | Subtasks unknown in advance | Synchronous waits |
| Supervisor handoffs | Next step needs another toolset | Context loss |
| Agents as tools | Aggregating specialist opinions | Manager context bloat |
| Generator–verifier | Code review, security, spec compliance | Loop discipline |
| Evaluator–optimiser | A clear rubric exists | Local optima |
| Human gate | Deploy, migration, spend, deletion | Throughput |

Choose the smallest pattern that removes the bottleneck. Decide where the write happens
before choosing a topology.

## Do not delegate

- Tightly coupled changes where every decision constrains the next.
- Work with a single obvious path.
- Anything irreversible with weak verification.
- Tasks worth less than the multiple of token cost they incur.
- An unstructured swarm with no shared artefact and no verifier.

## In this collection

One well-written skill is usually the answer. An agent is justified here by one of
three things: the `researcher` needs a long-lived research context and web access; the
`agent-builder` needs to interview and write across several rounds; a specialist must
not be able to edit the collection. Anything else is a skill with a good description.

## Sources

- Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) (2024)
- Anthropic, [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) (2025)
- Cemri et al., [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657) (2025)
- Cognition, [Don't build multi-agents](https://cognition.ai/blog/dont-build-multi-agents) (2025) and [What's actually working](https://cognition.ai/blog/multi-agents-working) (2026)
- Anthropic, [Agent Skills best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) (2026)
