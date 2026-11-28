# Researcher benchmark — 2026-11-28

**Status:** benchmark complete for scoping/research; improvement plan implemented; full re-benchmark pending.
**Model:** OpenCode free model (`seaglass-alpha-free`) for the benchmark. DeepSeek is configured for the re-run.
**Verdict:** the researcher's structure is strong, but it is not budget-aware. It exhausted the free quota before it could finish two knowledge bases and any document review.

## TL;DR

- Five topics were scoped and researched in `~/temp/<topic>/`.
- 3/5 knowledge bases reached a complete `knowledge-base/index.md`.
- 3 documents were rendered: a 16-page professional guide, a 3-page cheat sheet (target 2), and a 12-slide deck.
- 0/3 independent reviews completed; the free model hit its usage limit at the review stage.
- Total cost: **2 h 58 min**, **128.9M gross tokens**, **10.6M non-cache tokens**, $0 on the free model.
- The core problem is not retrieval quality. It is that the agent collects until it runs out, writes the answer last, and has no checkpoint or failure state.

## Benchmark setup

| Topic | Folder | Why this topic |
| --- | --- | --- |
| Passkeys / WebAuthn | `~/temp/passkeys-webauthn` | Standards, security trade-offs, migration; primary vs vendor sources |
| Microplastics and cardiovascular risk | `~/temp/microplastics-cardiovascular` | Primary studies vs press releases; causal caution |
| Swiss desserts | `~/temp/swiss-desserts` | Cooking tradition, tested recipes, food safety; Wikipedia-heavy risk |
| Relationship satisfaction | `~/temp/relationship-satisfaction` | Academic psychology vs pop advice; replication and contested findings |
| Retail trading risk | `~/temp/retail-trader-risk` | Regulator data vs trading-influencer claims; numbers without context |

Each topic ran as a separate OpenCode project with the installed `researcher` agent. Scoping was forced by asking the agent to ask its questions first. Answers were supplied as a realistic user profile per topic. Research ran to knowledge-base depth only; documents were requested afterwards.

Measurements came from `opencode session export`, which reports token usage per parent and child session. Web usage was counted from `websearch` and `webfetch` tool calls across parent and subagent sessions. Wall time is the sum of `/usr/bin/time` for each model run. The metrics script and raw results are beside this file:

- `docs/benchmarks/researcher-measure.py`
- `docs/benchmarks/researcher-results.json`

## Results

| Topic | Wall time | Gross tokens | Non-cache tokens | Source notes | Fetched hosts | Searches | KB | Documents |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Passkeys / WebAuthn | 41.8 min | 48.2M | 3.67M | 17* | 18 | 49 | no index | none |
| Microplastics | 37.6 min | 11.3M | 1.89M | 17 | 15 | 35 | complete | 16-page guide |
| Swiss desserts | 34.5 min | 27.7M | 0.89M | 25 | 18 | 7 | complete | 3-page cheat sheet |
| Relationship satisfaction | 32.7 min | 27.2M | 1.30M | 16 | 7 | 28 | complete | 12-slide deck |
| Retail trading | 31.7 min | 14.6M | 2.87M | 38* | 47 | 148 | no index | none |

\* incomplete when the free quota ran out.

Totals: **2 h 58 min**, **128,933,126 gross tokens**, **10,622,214 non-cache tokens**, **118,310,912 cache reads**, **$0** on the free model.

"Non-cache tokens" are input + output + reasoning, excluding cache reads. They are the better cost proxy. Cache reads dominated the gross count because the parent context was long and re-read on every step.

### Token split by topic

| Topic | Input | Output | Reasoning | Cache read |
| --- | ---: | ---: | ---: | ---: |
| Passkeys | 3,398,633 | 150,873 | 123,128 | 44,530,176 |
| Microplastics | 1,690,839 | 115,580 | 85,332 | 9,390,080 |
| Swiss | 787,735 | 68,508 | 32,500 | 26,817,024 |
| Relationship | 1,180,023 | 67,356 | 51,791 | 25,857,536 |
| Retail | 2,600,160 | 113,633 | 156,123 | 11,716,096 |

## Scorecard

| Criterion | Score | What happened |
| --- | ---: | --- |
| Narrowing / interaction | **3/5** | 5/5 created an intake index before searching; question quality and recorded assumptions were good. 2/5 asked all three scoping questions at once, 3/5 asked only one. First question took 2–3 minutes. The topic map is a dense vocabulary dump, not a usable map. |
| Web coverage | **3.5/5** | 7–47 fetched hosts, 20–121 fetches, 16–38 source notes. Source grading and independence notes were strong. Retail over-collected 38 notes without synthesising; Swiss leaned on Wikipedia for a cooking topic; `websearch` failed on Swiss and was worked around mid-round. |
| Knowledge base | **3.5/5** | Layout, provenance, source register, round log, aspect notes and contradiction handling were excellent. The KB index was often unreadable: 2,209 words of slash-separated fragments for relationships. Raw snapshots were mostly missing. 2/5 never reached an index. |
| Document creation | **3/5** | The 16-page professional guide and 12-slide deck are good: structured, cautious, source-mapped, speaker notes and dates. The cheat sheet missed its 2-page target (3 pages) after two trims. No review completed, so the review loop is unproven. |
| Time | **2/5** | 32–42 min per topic; 22–39 min of that was research. Too slow for normal interactive use. |
| Token cost | **2/5** | 11–48M gross / 0.9–3.7M non-cache tokens per topic. Long parent contexts and no synthesis reserve made the runs expensive and fragile. |

## What worked — keep it

- The intake index, source notes, source register, `questions.md` round log, aspect notes and “what the evidence does not support” section are the right structure.
- Source grading is thoughtful. The passkeys register explicitly separates W3C normative text from FIDO-run material and Google/Mozilla vendor docs.
- The microplastics run is the best balance: 3 parallel subagents, 17 sources, 3 aspects, a 16-page guide, and clear causal caution.
- The relationship slides are strong: one claim per slide, 11 speaker notes, sources and dates on the slide.
- The professional guide’s source map with **Brief coverage** and **Deliberate gaps** is exactly the right artifact.
- The agent handled the `websearch` failure with a `webfetch` + DuckDuckGo fallback and saved a raw PDF for the Swiss source.
- The agent’s final completion block (status, coverage, confidence, open gap, KB path) is concise and useful.

## What failed — root causes

1. **No budget and no reserve.** The agent collects until it runs out, then has nothing left to synthesise. Passkeys and retail are evidence piles without a KB index.
2. **Synthesis is last, with no checkpoint.** A provider or tool failure leaves no answer, not even a provisional one.
3. **Parent-context bloat and inconsistent subagent use.** Runs without subagents (relationship, Swiss) grew to 26–27M gross tokens. The microplastics run used 3 subagents and cost 11M. Delegation keeps the parent lean.
4. **Scoping is underspecified.** “One question at a time” is applied inconsistently, and the agent spends 2–3 minutes loading skills and writing files before asking the first question.
5. **Compression beats readability.** The KB index is written for provenance density, not for a reader. The documents inherit that density.
6. **Length and review rules are advisory.** The cheat-sheet target was not enforced; the review loop has no failure state and is the most expensive marginal step.
7. **No tool preflight or run checkpoint.** A broken `websearch` was discovered mid-round; a fatal quota error left partial files and no `STATUS`.

## Improvement plan

### Wave 1 — Budget, reserve, checkpoint (P0)

**Goal:** every run produces a usable answer, even if it dies early.

- Add three depth presets:
  - `quick`: 1–2 rounds, ≤6 sources, ≤1 subagent, ~5 min.
  - `standard` (default): 3–5 rounds, ≤12 sources, ≤2 subagents, 15–25 min.
  - `deep`: up to 10 rounds, ≤25 sources, ≤4 subagents, 40–60 min.
- Add a **20% synthesis reserve**: stop collecting at 80% of the round/source budget and write the answer.
- Write a **provisional `knowledge-base/index.md` after every round** with `Status: draft`. Rewrite it at the end. The index is never the last thing that might not happen.
- Add `research/<topic>/STATUS.md`, updated after each round: state, round, sources, open questions, next step. A crash leaves a readable checkpoint.
- Add a **failure block**: on provider/tool error, update the root status to `blocked`, write what exists and what is missing, and return a compact failure report.
- Add a **source budget per question**: 2 independent sources, max 4; total 8–12 for `standard`.

**Files:** `agents/researcher/agent.md`, `skills/knowledge-base/SKILL.md`, `references/kb-schema.md`, new `templates/status.md`, `skills/web-research/SKILL.md`.

**Expected:** the two incomplete KBs would have had a provisional answer; 30–50% fewer sources; runs finish within quota.

### Wave 2 — Scoping and context discipline (P1)

**Goal:** consistent interaction and lower cost.

- Make scoping a fixed state machine:
  1. Restate the topic in one line, ask **Q1 only**, stop. No skills, no index, no search.
  2. Ask Q2 only.
  3. Ask Q3 only.
  4. Orientation search, then show a **5–7 row aspect table** (aspect, why it matters, candidate questions, source types) and ask which to go deep on plus reference material.
  5. Lock scope, create the root index, read back five lines, start.
- Add a “just go” fast path: one-line assumptions, skip to research.
- If the harness has no question tool, ask **one** question in plain text and end the turn; never front-load all three.
- Replace the topic-map vocabulary dump with the aspect table; move vocabulary to an appendix.
- Context rule: for 3+ independent questions, fan out to `web-researcher`; cap each subagent at 5 opened sources. If the parent has read more than 5 sources, delegate the rest.
- Add a `websearch` preflight: one test query; if it fails, switch to `webfetch` + DuckDuckGo/Bing HTML, record the fallback, and tell the user immediately.

**Files:** `agents/researcher/agent.md`, `agents/web-researcher/agent.md`, `skills/web-research/SKILL.md`.

**Expected:** first question in seconds, not minutes; consistent UX; less parent-context growth and lower token cost.

### Wave 3 — Readable KB and raw provenance (P1)

**Goal:** a future reader can actually read the knowledge base.

- Add a KB style contract:
  - `knowledge-base/index.md`: **800–1,500 words**, complete sentences, executive answer first, max 2 citations per sentence, dense tables moved to aspect notes.
  - No slash-separated fragments or telegraphic notes in the index.
  - Every answer section starts with the answer, then confidence, then what would change it.
  - Add a `## Bottom line` block of 3–5 sentences at the top.
- Add a **fresh-reader test** before reporting: read the index as if you know nothing; rewrite any sentence that requires a note to parse.
- Add a **raw-snapshot rule**: for every cited web source, save the fetched excerpt to `sources/raw/<slug>-YYYY-MM-DD.md` with URL, access date and locator; set `raw_file` in the note. User files are copied in full.
- `web-researcher` returns a `## Raw excerpt` section so the parent can save it without re-fetching.
- Add a source-mix rule: at least half of load-bearing sources primary/official; Wikipedia only for orientation and definitions, never as the sole source for a ratio, temperature or safety claim.
- Add a source cap per question and a “stop at two independent sources” rule.

**Files:** `skills/knowledge-base/SKILL.md`, `references/kb-schema.md`, `templates/kb-index.md`, `skills/web-research/SKILL.md`, `agents/web-researcher/agent.md`.

**Expected:** readable indexes; auditable raw material; less over-collection (Swiss would not have needed 25 sources).

### Wave 4 — Documents that fit, reviews that finish (P1)

**Goal:** enforce length and never leave an unlabelled artifact.

- Add pre-render word budgets:
  - Beginner guide: 3,000–6,000 words / 8–20 pages.
  - Professional guide: 5,000–9,000 words / 10–30 pages.
  - Cheat sheet: 600–900 words / 1–2 pages.
  - Slides: 10–20 slides; max 6 bullets, 12 words.
- Cut before rendering; never drop below 9 pt to fit. The Swiss cheat sheet should have dropped the full recipe and regional list, not squeezed.
- Add a document QA checklist: frontmatter title/subtitle/author; page or slide count; source map with brief coverage; review file; root index Deliverables row.
- Make the review cheaper and more robust:
  - Reviewer reads the artifact, the `.sources.md` map and the KB index; max 8 cited notes; 12 turns.
  - Writer runs a content pre-check before spawning the reviewer.
  - If the reviewer cannot run, write `output/<artifact>.review.md` with `NOT RUN` and the reason; return `Review: NOT RUN`. No silent partial.
- Keep one reviewer per artifact; that independence is worth the cost, but cap its input.

**Files:** `skills/research-outputs/SKILL.md`, `agents/research-reviewer/agent.md`, `templates/sources.md`, docs.

**Expected:** cheat sheet fits 2 pages; every artifact has a review status; review cost drops because it no longer loads the whole KB.

### Wave 5 — Observability and re-benchmark (P2)

- Add a **Run summary** to the completion block: rounds, sources, distinct hosts, grade mix, elapsed, budget used.
- Write `research/<topic>/run.json` with the same metrics (machine-readable).
- Re-run the same five topics with a fixed budget on a model that can complete the review loop (paid, or after the free quota resets). Compare before/after on sources, time, non-cache tokens, KB readability and review completion.

**Files:** `agents/researcher/agent.md`, docs, optional benchmark script.

## Pending decisions

Resolved in the decision log below; kept for the record.

1. **Scope:** implement all five waves, or start with P0 + P1 (Waves 1–4) and defer observability?
2. **Default depth:** `standard` (3–5 rounds, ≤12 sources, 15–25 min) instead of the current “run until 10 rounds”? Recommended: yes.
3. **Raw snapshots:** full fetched pages or excerpts? Recommended: excerpts for web, full copies for user files.
4. **Review model:** keep one fresh reviewer per artifact, or batch 2+ artifacts into one reviewer to cut cost? Recommended: one per artifact with the capped input above.
5. **Re-benchmark:** wait for the free quota reset, or authorize a paid model for the comparison? The free model cannot complete the review loop right now.

## Decision log — 2026-11-28

- **Scope:** all five waves; the re-benchmark is deferred until the implementation has been reviewed.
- **Default depth:** `standard` (3–5 rounds, ≤12 sources, ≤2 subagents).
- **Raw snapshots:** excerpts for web sources, full copies for user-provided files.
- **Review:** one fresh reviewer per artifact, capped at 8 source notes and 12 turns.
- **Re-benchmark model:** DeepSeek is configured and the API key is stored. Available:
  `deepseek/deepseek-flash` (V4.1 Flash) and `deepseek/deepseek-v4-pro` (V4 Pro). Use
  `deepseek/deepseek-flash` for the comparison. No paid run has started.
- **README:** the README restructure already in the working tree is included in the 0.8.0
  commit.

## Implementation status — 2026-11-28

Waves 1–4 are implemented, plus the run summary and preflight parts of Wave 5:

- Depth presets (`quick` / `standard` / `deep`), a 20% synthesis reserve, provisional
  `knowledge-base/index.md` after Round 1, `STATUS.md`, `run.json`, and a blocked-run
  report.
- A fixed one-question-at-a-time scoping sequence, a 5–7 row aspect table, source caps
  (two independent, four maximum; 8–12 for `standard`), a five-source cap per
  `web-researcher`, and a `websearch` preflight with a `webfetch` fallback.
- A readability contract for the KB index (800–1,500 words, complete sentences, Bottom
  line, two citations per sentence), dated raw excerpts for cited web sources, and a
  primary-over-commentary rule.
- Pre-render word/page budgets for guides and cheat sheets, a review template, a
  `NOT RUN` fallback, and an 8-note / 12-turn review cap.
- Plugin version `0.8.0`.

The re-benchmark on `deepseek/deepseek-flash` has not run yet.

## Smoke test — DeepSeek Flash, 2026-11-28

A one-turn scoping test on a new topic (residential heat pumps) validated the new
interaction rule:

- **Exactly one question**, in plain text, with three concrete options.
- **No search and no index created** before Q1; the topic folder stayed empty.
- It defaulted to `standard` depth and stated what would be out of scope if the user said
  "just go".
- Wall time **10.1 s**; cost **$0.003**; tokens **13,633 input / 655 output / 916
  reasoning**.

The full five-topic re-benchmark is still pending.

## Caveats

- The free model hit `provider.free-limit` (HTTP 429) during the document/review phase. `retryAfterMs` was roughly 8.8–8.9 hours. The quota reset is external; the agent's lack of checkpoints made the failure worse.
- The review loop is unproven, not proven bad. The artifacts were rendered, but every review was blocked by the quota.
- `websearch` had no backend on the Swiss run. The agent's `webfetch` + DuckDuckGo fallback worked, but it was discovered mid-round.
- The “fetched hosts” metric undercounts relationship diversity: that run used DOI links and 16 peer-reviewed sources across 10 publishers, but only 7 distinct fetched hosts.
- Token counts come from OpenCode session exports. Gross tokens include cache reads; non-cache tokens are the better cost proxy.

## How to resume tomorrow

1. Read this file.
2. Use `--model deepseek/deepseek-flash` for the re-benchmark; DeepSeek is configured and
   the API key is stored. The free OpenCode model still cannot complete the review loop.
3. Inspect the artifacts under `~/temp/<topic>/research/<slug>/`.
4. Continue a topic with:

   ```bash
   opencode run --auto --model deepseek/deepseek-flash --agent researcher \
     --session <session-id> --format json "<next instruction>"
   ```

   Session IDs:

   | Topic | Parent session |
   | --- | --- |
   | Passkeys | `ses_ddd47c839ffekz1SWAQGhAte9v` |
   | Microplastics | `ses_ddd4509e2ffe3uXpBLDMlD32GG` |
   | Swiss | `ses_ddd4242f0ffeLYwm2SHi73KjU0` |
   | Relationship | `ses_ddd3fcbaeffeXEY6bFGsBYt8Vf` |
   | Retail | `ses_ddd3dba9effes0Y8ia6H0vhaak` |

5. Re-measure after any new runs:

   ```bash
   python3 docs/benchmarks/researcher-measure.py
   ```

   The script reads `~/temp` and exports sessions into `/tmp/opencode/bench-logs`. It writes `results.json` there. If `/tmp` was cleared, it recreates the directory and re-exports from the session database.

6. Before implementing, get the pending decisions above answered.

## Appendix — per-topic observations

### Passkeys / WebAuthn

- Scoping: asked all three questions at once with strong provisional question sets and assumptions.
- Research: 4 `web-researcher` subagents; 17 source notes; only one aspect note; no KB index.
- Source quality: excellent. W3C L3/L2, FIDO CTAP, OWASP, NIST, NCSC, MDN, passkeys.dev, web.dev, caniuse; explicit independence notes.
- Failure: quota hit while waiting for the last subagent; questions remained open.
- Signal: technical topics with many independent questions fan out well, but the parent did not reserve time to synthesise.

### Microplastics

- Scoping: asked one question; the follow-up pre-answered the rest.
- Research: 3 parallel subagents; 17 source notes; 3 aspect notes; complete KB.
- Source quality: 12 A / 5 B; systematic reviews and primary studies; clear separation of presence, association and causation.
- Document: 16-page professional guide, within target, readable, cautious, with a strong source map.
- Signal: the best balance in the benchmark. Three subagents kept the parent context manageable.

### Swiss desserts

- Scoping: asked all three questions at once with fallback assumptions.
- Research: no subagents; 25 source notes; 3 aspect notes; 2 rounds; complete KB.
- Source quality: 11 A / 12 B / 2 C; heavy Wikipedia use; a raw PDF was saved.
- Document: 3-page cheat sheet against a 2-page target; two trims, still over; no review.
- Signal: over-collection for a cooking guide; `websearch` failure forced a fallback; dense content needs a pre-render word budget.

### Relationship satisfaction

- Scoping: asked one question; the follow-up pre-answered the rest.
- Research: no subagents; 16 peer-reviewed sources; 3 aspect notes; 3 rounds; complete KB.
- Source quality: 16 B; strong contested-findings handling (Gottman replication, communication directionality).
- Document: 12-slide deck, one claim per slide, 11 speaker notes, dates on slides; review launched but blocked.
- Signal: the KB index is the least readable of the three; 2,209 words of compressed fragments. It needs a prose style contract.

### Retail trading

- Scoping: asked one question; the follow-up pre-answered the rest.
- Research: 4 subagents; 38 source notes; no aspect notes; no KB index.
- Source quality: broad regulator and academic base (CFTC, FCA, ESMA, FINRA, AMF; Kelly/risk-of-ruin literature).
- Failure: over-searched (148 queries, 47 hosts) and hit the quota before synthesis.
- Signal: the strongest example of “collect until empty.” The agent needs a source/round budget and a provisional answer.
