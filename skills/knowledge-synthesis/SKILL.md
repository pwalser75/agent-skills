---
name: Knowledge Synthesis
description: Turn collected findings into a coherent explanation — normalize terminology, deduplicate, separate fact from inference, model how the parts relate, and reconcile or preserve disagreements. Use after a research round or several subagent reports, when findings must become one argument, when sources conflict, or when the interactions between aspects matter more than each aspect alone.
---

# Knowledge synthesis

Retrieval produces findings. Synthesis produces an explanation. The difference is that
an explanation says how the parts relate, what follows from what, and where the
evidence stops. A page of well-sourced bullets is not a synthesis.

## Goals

- One coherent account, not a pile of summaries.
- Every claim traceable; every inference labelled.
- Real disagreements preserved, not averaged.
- The user's original questions answered, not displaced by interesting side findings.

## Procedure

1. **Normalize terminology.** List synonyms, overloaded terms and inconsistent
   definitions. Choose one canonical term, record aliases, and use it everywhere. Two
   sources "disagreeing" about different things is the most common false contradiction.

2. **Deduplicate.** Merge repeated findings, but keep distinct evidence, numbers and
   nuance. Three sources saying the same thing are one finding with three citations,
   not three findings.

3. **Separate the epistemic categories.** Mark each statement as:
   - established fact (the primary record);
   - source-reported claim (what a source asserts);
   - interpretation or inference (your reasoning across sources);
   - recommendation (what to do, under which conditions);
   - opinion or disputed position;
   - unknown or unresolved.

   An inference must never inherit the authority of its inputs.

4. **Build the model.** Explain how components, actors, stages or events relate.
   Prefer an explicit mechanism — "A causes B because C" — over a vague association.
   For a process, name the stages and the transitions; for a system, the components and
   their responsibilities; for a debate, the positions and what separates them.

5. **Reconcile differences.** Before calling sources contradictory, check version, time
   period, population, jurisdiction and definitions. If they still conflict, keep both
   and explain what would settle it. Silence is not reconciliation.

6. **Identify trade-offs.** For every "X is better", name what is gained, what is
   sacrificed, and under which conditions the answer flips.

7. **Answer the original questions.** Map each must-answer question to the paragraphs
   that answer it. Cut synthesis that is interesting but does not serve the request.

8. **Write for reuse.** Use descriptive headings, short paragraphs and links to the
   canonical document for each concept. Do not repeat the same explanation in several
   places; write it once and link.

9. **Preserve traceability.** Attach source-note IDs to load-bearing sentences. Keep
   uncertainty in the sentence, not only in a caveats section at the end.

## Cross-cutting research

The aspect-by-aspect pass answers "how does each part work". A synthesis pass answers
"what happens when they meet". Look for:

- dependencies and causal chains between aspects;
- end-to-end workflows across components or stages;
- architectural or conceptual trade-offs (throughput vs durability, breadth vs depth);
- failure modes that only appear at the seams;
- performance, security, cost, reliability or usability implications;
- where theory, specification and real-world practice diverge.

Write relationship findings where they are canonical: extend the aspect document that
owns the mechanism, or add a document named for the interaction
(`throughput-versus-durability.md`). Do not create a shadow folder of summaries.

## Synthesis patterns

| Material | Structure |
| --- | --- |
| Concept | purpose → mechanism → consequence |
| Component | responsibility → interactions → failure behaviour |
| Decision | problem → alternatives → criteria → trade-offs |
| History | timeline → change → cause → impact |
| Disagreement | claim A vs claim B → scope difference → evidence → conclusion |
| Process | end-to-end flow → stages → state transitions → edge cases |

Use the pattern that makes the answer obvious; do not force every topic into the same
shape.

## Anti-patterns

| Smell | Why it hurts |
| --- | --- |
| Stitching excerpts with "and" | No explanation of how the parts relate |
| The same paragraph in three documents | Three copies drift; no canonical answer |
| Confidence inherited from a confident source | Tone is not evidence |
| Contradictions averaged into one claim | Fabricates a consensus that does not exist |
| A caveat section instead of caveats | The reader takes the confident sentence and leaves |
| A document per fact | Navigation cost exceeds the value |
| Answering the aspects, not the questions | Complete-looking research that misses the request |

## Output

Deliver an integration-ready synthesis containing:

- the executive answer, in a few sentences;
- canonical terms and definitions;
- the mechanisms or arguments that explain the topic;
- relationships, dependencies and trade-offs;
- contradictions, uncertainty and what would resolve them;
- source-note IDs for load-bearing claims;
- the knowledge documents to create or update, and which existing ones they supersede.

The `knowledge-base` skill owns where the result is stored; this skill owns the
reasoning that produces it.
