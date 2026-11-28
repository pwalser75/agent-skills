# Evaluation

Read this before saying a skill or agent is tested. A clean linter run means the files
are consistent; it says nothing about whether the procedure works.

## Grade the outcome, not the claim

"All tests pass" is a transcript claim. The test report with the command and exit code
is evidence. A booking agent that says "booked" has not booked; the database row is the
outcome. Apply the same test to a skill: the file exists, the command exits zero, the
schema validates, the diff matches the fixture.

The transcript is still useful — for diagnosing *why* — but it is not the verdict.

## Anatomy of an eval

| Part | Meaning |
| --- | --- |
| **Task** | One test case: inputs plus success criteria |
| **Trial** | One attempt; run several because output varies |
| **Grader** | Code, model judge or human scoring one aspect |
| **Transcript** | Full record: messages, tool calls, results |
| **Outcome** | Final state of the environment |
| **Harness** | Runs tasks, records, grades, aggregates |

## Graders

| Grader | Strengths | Weaknesses |
| --- | --- | --- |
| **Code-based** | Fast, cheap, objective, reproducible | Brittle to valid variation; poor for subjective work |
| **Model-based** | Flexible, handles nuance | Non-deterministic, costlier, needs calibration |
| **Human** | Gold standard | Slow, expensive, inconsistent at scale |

Use deterministic where possible, a model judge where necessary, a human to calibrate
and sample. Give the judge an "Unknown" escape and grade each dimension separately.
Avoid grading the path too rigidly: agents find valid approaches you did not anticipate.
Check the transcript only for behaviours that must hold.

## Trigger eval

The description is the interface, so test it directly. About twenty queries:

- 8–10 positives, phrased the way a real user would, including requests that never name
  the artefact ("make this printable", not "use the PDF skill");
- 8–10 near-miss negatives that should load a different skill or none;
- 2–3 explicit invocations by name.

Record precision (of the loads, how many were right) and recall (of the positives, how
many loaded). Fix the description before the body. If a positive fails, add the
situation to the description; if a negative fires, add a boundary. Do not add keywords
for the negative case — they make the next positive ambiguous.

For a new skill in this repository, five prompts (three positives, two near-misses) are
the minimum. For a skill published to strangers, use the full set and keep it in
`evals/` if the repository has one.

## Behavioural eval

Pick three real tasks from the intake — the ones that failed without the skill. For
each, define the check in advance:

| Output | Check |
| --- | --- |
| A file | Exists at the promised path, and opens |
| A command | Exits zero, output contains the expected field |
| Structured data | Validates against the schema, values in range |
| Prose or a document | Rubric: required sections, word limit, cited claims |
| A code change | Tests pass, diff limited to the intended files |

Run each task with the skill loaded. If behaviour does not change, either the skill is
unnecessary or it is not being selected — both are findings, not failures to hide.

## pass@k and pass^k

- **pass@k** — probability that at least one of k attempts succeeds. Use when one good
  answer is enough.
- **pass^k** — probability that all k attempts succeed. Use when consistency is the
  requirement.

A 75% per-trial success rate is 42% over three trials. That is the difference between a
demo and a product. A skill that must work every time needs several trials and an
all-must-pass bar; a drafting skill needs one good result and a human review.

## The authoring loop

1. Pick three real tasks a colleague would assign.
2. Run them **without** the skill; save the transcripts and name the specific failure.
3. Write the smallest skill that fixes those failures.
4. Run the same tasks with the skill. Behaviour must change.
5. Add a task from production each time it fails.

Step 2 is the one people skip. Without a baseline, you cannot tell whether the skill
helped or the model would have done it anyway.

**Two-instance loop:** one instance drafts and refines the skill; a fresh instance with
only the skill loaded runs the tasks. Watch where it reads, what it ignores, and where
it drifts. Bring the specific failures back to the authoring instance.

## Capability and regression

- **Capability evals** ask "what can it do?" — start low and give a hill to climb.
- **Regression evals** ask "does it still do what it used to?" — should pass near 100%.

As capability evals saturate, they graduate to the regression suite. A suite at 100%
tracks regressions but gives no improvement signal.

## Cost

A single agent uses roughly four times the tokens of a chat; a multi-agent system about
fifteen. Price the task, not the token. Tier models: small for extraction, classification
and routine checks; frontier for planning and hard verification. Enforce budgets in code
— turns, dollars, wall clock, per-subagent quotas — and track cost per accepted change,
not cost per run.

## Signals after release

| Signal | Usually means |
| --- | --- |
| Skill does not trigger | Description too narrow or abstract |
| Triggers too often | Description too broad; split it or add a boundary |
| Agent ignores a rule | Rule buried, or advisory where it must be deterministic |
| Tool errors cluster | Bad interface or precondition |
| Human overrides cluster | Autonomy too high, criteria wrong |
| Cost per change rises | Over-decomposition, tiering, context bloat |

## In this repository

There is no automated eval harness. That is a known limitation, not a reason to skip
evaluation: run the five trigger prompts by hand, run the three real tasks, and report
which checks you ran and what passed. When a skill is published to strangers, say that
the twenty-query trigger eval has not been run yet.

## Sources

- Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (2026)
- Anthropic, [Agent Skills best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) (2026)
- Anthropic, [Equipping agents for the real world with Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) (2025)
