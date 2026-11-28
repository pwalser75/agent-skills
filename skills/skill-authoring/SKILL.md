---
name: Skill Authoring
description: Design, research, write, document and validate a new skill or agent for this collection — intake questions, the research hand-off, per-tool frontmatter, the docs page and README row, and the linter that proves it is complete. Use whenever someone wants to add a specialist, turn a repeated workflow into a reusable skill, port an agent to another tool, or fix a skill that is not being triggered. Also use it when reviewing an existing skill before publishing.
---

# Skill authoring

A skill is a procedure someone else will run without you. That is the whole quality
bar: a stranger's agent must be able to load it, follow it, and get the result the
description promised, without reading this repository.

## Before anything: does it already exist?

List `skills/` and read the `description` of every skill. If one covers 80% of the
request, extend it — a near-duplicate ID is worse than a missing skill, because both
will be advertised to the model and it will pick unpredictably.

Only create a new skill when the trigger is genuinely different. "Deploy to AWS" and
"Deploy to GCP" can be one skill with two references; "review a diff" and "write a
release note" cannot.

## Step 1 — Intake

Ask, one at a time, and write the answers down. Do not start drafting before you
have them; the draft is cheap and the rework is not.

1. **Trigger** — what does the user say that should invoke this? Ask for two or
   three real sentences, verbatim, in their words.
2. **Result** — what exists afterwards that did not before? A file, a decision, a
   fixed bug, a document?
3. **Audience** — whose agent runs it? Only theirs, or a stranger's after `git clone`?
4. **Inputs** — what must be present before it starts, and what should it do if
   that is missing?
5. **Boundaries** — what must it never do? Destructive commands, writes outside a
   directory, network calls, publishing.
6. **Determinism** — is any part of it a calculation, a format conversion, or a
   check? That part belongs in `scripts/`, not in prose.
7. **Domain knowledge** — what must the skill know that a general model does not?
   This is the research hand-off.

## Step 2 — Research hand-off

If answer 7 is non-empty, delegate to the `researcher` agent. It cannot interview, so
hand it the brief file, not a conversation:

```
Spawn researcher. The brief is authoritative; do not interview.

Specialist: <one sentence on the job the skill does>
Questions the skill must be able to answer correctly:
  1. ...
Boundary: <domain, version, jurisdiction, audience>
Depth: reference-grade — enough to write skills/<id>/references/*.md
Return: knowledge-base note format, every claim cited and graded
```

Then distil the notes into `references/`. Do not paste the notes in; a reference is
a decisions-and-facts document, not a reading list. Keep the citations.

**Anything factual that did not come from a note is an assumption.** List those in
the skill's Limitations section or in the response to the user — never let them pass
as research.

## Step 3 — Draft the files

| File | Content |
| --- | --- |
| `skills/<id>/SKILL.md` | Procedure. Under 500 lines. Points at references. |
| `skills/<id>/references/*.md` | Depth: rubrics, specs, domain facts, per-variant guidance |
| `skills/<id>/scripts/*` | Anything deterministic, plus `requirements.txt` |
| `skills/<id>/templates/*` | Files the skill copies and fills in |
| `docs/skills/<id>.md` | For humans, not the model |
| `README.md` | One table row |

Templates live in `templates/SKILL.md.tmpl` and `templates/agent.md.tmpl`.

## Step 4 — Write the description

The description is the entire triggering mechanism. The model sees one or two
sentences and decides. Write it as:

> **What it does** — the concrete result, in the user's vocabulary. **When to use
> it** — the situations, including ones where the user does not name the artefact.

Rules that make the difference between a skill that fires and one that does not:

- Name the artefacts and synonyms: "PDF, handout, printable, one-pager".
- Describe *situations*, not categories: "when a document is too long for a meeting"
  beats "for presentations".
- Add one near-miss boundary when the skill is easy to confuse with another:
  "not for spreadsheets".
- 40–400 characters. Longer descriptions get truncated in listings; shorter ones do
  not discriminate.
- No marketing adjectives. "Robust, powerful, comprehensive" describe nothing.

If the skill exists but never fires, the description is almost always the cause —
not the body.

## Step 5 — Validate

```bash
python3 skills/skill-authoring/scripts/lint_collection.py
```

Fix every error. Warnings are judgement calls; read them rather than silencing them.
The linter checks structure, not quality — it cannot tell you the procedure is wrong.

## Step 6 — Smoke test the trigger

Write five prompts: three that should fire the skill and two near-misses that should
not. Put them in the response to the user, not in the repository. Run the three
positives by asking the agent to do them.

If a positive does not fire, rewrite the description. If a negative fires, add the
boundary clause. Do not "fix" it by adding keywords for the negative case.

## Step 7 — Document

`docs/skills/<id>.md` answers, for a human: what it is, when it triggers, how to
invoke it, what it produces, which files it owns, what it needs installed, and what
it does not do. Use the headings the linter expects. Then add the README row and
bump `version` in `.claude-plugin/plugin.json`.

## When the thing is an agent, not a skill

Create an agent only if at least one is true: it needs its own context window, its
own tool permissions, its own model, or you want to select it as a primary persona.
Otherwise write a skill only — see `docs/` in this repository for the reasoning.

An agent comes in pairs: `agents/opencode/<name>.md` and `agents/claude/<name>.md`,
with **identical intent and different frontmatter**. Keep the body close enough that
a diff between them is readable, and never let one drift into a different procedure.

| | OpenCode | Claude Code |
| --- | --- | --- |
| Identity | filename | `name:` frontmatter |
| Mode | `mode: primary \| subagent \| all` | implicit; subagent unless used with `--agent` |
| Tools | `permissions:` list, last match wins | `tools:` / `disallowedTools:` |
| Model | `model: provider/model` | `model: alias \| inherit` |
| Interview | possible only as primary/`all` | impossible in subagents |

## Non-negotiables

- Never rename an existing skill ID or topic slug. Installs reference them.
- No secrets, customer data, or credentials — in examples either.
- No destructive default. If the procedure deletes, pushes, or publishes, it asks
  first and says so in the description.
- Scripts must fail loudly and exit non-zero. Silent partial success is the worst
  outcome a reusable tool can have.
- The skill must be safe to read: if the description implies "format a document",
  the body must not also reach the network.

## Review checklist for an existing skill

- [ ] Description names the trigger situations in the user's words
- [ ] Body is procedure; facts live in `references/`
- [ ] Every referenced path exists
- [ ] Deterministic parts are scripts
- [ ] Docs page and README row are current
- [ ] No assumption is presented as fact
