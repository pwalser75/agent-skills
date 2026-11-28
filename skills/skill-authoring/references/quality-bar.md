# Quality bar

Read this when deciding whether a draft skill is finished, or when a skill exists but
is not being used.

## The three questions

A skill passes when all three are true.

1. **Would a stranger's agent load it?** They have never seen your repository, your
   conventions, or this conversation. They have the description and nothing else.
2. **Could that agent execute it?** Every step names a concrete action, tool, path,
   or command. No "handle appropriately", no "consider whether".
3. **Would the result be recognisably right?** There is a check — a file exists, a
   command exits zero, a section is present — that distinguishes success from a
   plausible-looking miss.

If any answer is no, the gap tells you which section to rewrite.

## The expertise layer

A skill that repeats what the model already knows spends context without adding
judgement. The references are where expertise lives, and expertise has a shape:

- **Why the rule exists** — so it can be applied to the case the skill did not
  anticipate. A rule with no reason cannot be reasoned about.
- **Canonical patterns** — the two or three shapes practitioners reuse, and the
  condition that selects between them.
- **Antipatterns** — symptom, cause, fix. Recognising the bad shape early is most of
  what separates an expert from a well-read beginner.
- **Contested cases** — where good practitioners disagree, and what evidence resolves it.
- **Limits** — version, jurisdiction, scale, and the point at which the advice stops
  applying.

If a reference could have been written without opening a source, it was not researched.
Keep it, mark it as an assumption, and say so — do not dress it as domain knowledge.

## Triggering

| Symptom | Cause | Fix |
| --- | --- | --- |
| Never fires | Description names the topic, not the situation | Add the user's own phrasing and the artefacts |
| Fires on everything | Description is too broad | Add a near-miss boundary |
| Fires but does the wrong thing | Description promises more than the body delivers | Narrow the description, or extend the body |
| Two skills fire together | Overlapping scope | Merge, or add an explicit "not for X" to one |

The description is not a summary of the body. It is an advertisement to a model that
is deciding whether to read the body at all.

## Body

- **Procedure, not background.** If a paragraph explains why the domain works that
  way, it belongs in `references/`.
- **Ordered by what the agent does first.** The first section after the title should
  be the first action, not an introduction.
- **Decisions made for the agent**, with the reason: "use A rather than B, because B
  silently drops X" is followable; "choose the appropriate approach" is not.
- **Quantified limits.** "Under 25 words", "at most eight sources", "one slide per
  minute" — numbers are executable, adjectives are not.
- **Failure guidance.** What does the agent do when the input is missing, the command
  fails, or the source cannot be found? Silence here produces confident nonsense.

## Progressive disclosure

| Layer | Budget | Contents |
| --- | --- | --- |
| Description | 300–600 characters (cap 1,024) | What and when |
| `SKILL.md` | < 5k tokens, < 500 lines | The workflow, the rules, the pointers |
| `references/` | unlimited | Rubrics, specs, deep domain material |
| `scripts/` | unlimited | Deterministic work, never loaded into context |

If `SKILL.md` is growing, the missing move is almost always "move the reference
material out and say when to read it". Do not add a table of contents to a skill that
should have been three files.

## Determinism

Anything with a correct answer belongs in a script:

- format conversion (Markdown → PDF, CSV → XLSX)
- validation (does the schema match, does the link resolve)
- arithmetic and aggregation
- anything that must produce byte-identical output twice

Prose that asks a model to "make sure the numbers add up" is a bug report waiting to
be filed. Write the script, have it exit non-zero, and let the skill call it.

## Safety

A skill inherits the permissions of the agent that loads it. The description is the
label; the scripts are the contents.

- **The lethal trifecta:** private data + untrusted content + a way to send or act.
  Any two are manageable; all three let an attacker who writes text the agent reads
  walk data out through the agent's own permissions. Break a leg structurally: the
  context that reads untrusted content holds no credentials and cannot write or send.
- The description must imply everything the body does. A "format a document" skill
  that also uploads it is a supply-chain problem, not a feature.
- Destructive actions ask once, explicitly, and name what will be destroyed.
- No credentials in examples — not even obvious fakes, because they get copied.
- No network call the user did not ask for.
- Scripts must not write outside the directory they were told to write to.

When vetting a skill you did not write:

- [ ] Read `SKILL.md` and every script. Look for network calls, credential access,
      encoded blobs, `curl | bash`, password-protected archives.
- [ ] Ask whether any URL or dependency can change after review.
- [ ] Compare required permissions with the agent's permissions.
- [ ] Check author, version history, and the diff against the reviewed version.
- [ ] Install in a sandbox or throwaway directory before trusting it.

## Documentation

The docs page is for a human deciding whether to install the skill. It answers
different questions from `SKILL.md`:

| `SKILL.md` | `docs/skills/<id>.md` |
| --- | --- |
| How to execute | What it is and why it exists |
| Rules for the model | When it triggers, in examples |
| Paths to references | What it produces, and what it needs installed |
| Failure handling | Limitations and known gaps |

Do not copy the body into the docs page. A reader who wants the procedure reads the
skill; a reader deciding whether to install it reads the docs.

## Anti-patterns

| Anti-pattern | Symptom | Fix |
| --- | --- | --- |
| The essay | 2,000 words; the rule is missed | Procedure first; background to a reference |
| The kitchen sink | One skill for "all document work" | Split by task; one description per job |
| Hidden trigger | "When to use" is in the body | Move it into the description |
| Deep nesting | Partial reads | One level from `SKILL.md` |
| Prompt as guarantee | "Never push to main" in the body | Deny rule, hook, branch protection |
| Magic constants | `TIMEOUT = 47` | Name and justify, or make it configurable |
| Silent failure | Script fails; the model improvises | Handle the error; print the next action |
| Untested trigger | Nobody knows whether it fires | Five prompts minimum; twenty before publishing |

## Smells

- A skill whose body is shorter than its description.
- An agent whose body restates a skill instead of pointing at it.
- A reference file that is a list of links with no synthesis.
- A linter warning silenced instead of fixed.
- "This skill helps the agent do X better" — every skill claims that; say how.
- A procedure with no failure path.
