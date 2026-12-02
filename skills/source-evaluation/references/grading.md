# Source grading

Read this when a claim matters and you need to decide how much weight to give the
page that supports it.

Grade the **claim**, not the site. A regulator's press release is authoritative on
what the regulator said, and no evidence at all on whether the policy works.

## Tiers

| Tier | What it is | Use for |
| --- | --- | --- |
| **Primary** | The document that creates or records the fact: law, standard, official documentation, audited filing, the vendor's own price list and API spec, release notes, an original dataset | Anything load-bearing |
| **Secondary** | Peer-reviewed or methodologically described work that interprets primaries: studies, regulator guidance, established trade press, reference works | Context, synthesis, effects and outcomes |
| **Interested** | Vendor marketing, advocacy, sponsored research, consultant thought leadership, conference talks | Claims about the author's own product or position only |
| **Community** | Forums, issue trackers, social posts, unreviewed wikis, AI-generated summaries | Lived experience, failure modes, workarounds — never specification |

## Signals that actually discriminate

**Strong:** named author with relevant role; methodology section; data with a
collection date; version and last-updated date; cites primaries you can follow;
corrections published.

**Weak:** no date; no author; round numbers with no source; "studies show"; the page
is a list of links; the article's claims are all restatements of its own headline;
the domain is younger than the claim.

**Actively misleading:** a comparison table on a vendor's site (it picked the
criteria); a survey sponsored by the party it evaluates; an "ultimate guide" with no
primary citations; a page that summarises other summaries.

## Independence

Two sources are independent when they do not share an origin. Ten articles quoting
one press release are one source. Two analysts citing the same dataset are one
source, twice.

Practical test: trace each source one hop. If they converge on the same document,
you have one source and should say so.

## Recency

Ask what the claim is about before asking how old the page is.

| Claim about | Acceptable age |
| --- | --- |
| A law or standard in force | The consolidated version, with its amendment date |
| A product's behaviour or price | The version currently in use; check the changelog |
| A market size or trend | Two years, and say so |
| A scientific mechanism | Old is fine if uncontested; check for retraction |
| Who holds a role | Verify now; org pages go stale silently |

A 2019 page can be the best source for a definition and the worst for a price.

## Conflicts

When good sources disagree:

1. Check they are answering the same question. Different definitions, populations,
   or time windows are not a conflict.
2. Compare methods, not conclusions. The one that says how it counted usually wins.
3. Prefer the primary, then the more recent, then the less interested party.
4. If it still cannot be resolved, report both with their numbers, say which you
   would act on, and state what evidence would settle it.

Never average two figures into a third that no source published. That is a new
number with no provenance.

## What to do with AI-generated content

Treat it as a pointer, not a source. Use it to find vocabulary and candidate
citations, then open the citations. If a page shows the usual tells — uniform
paragraph lengths, no first-person experience, confident detail with no links — go
one hop further before citing it.

## Recording the grade

In the note frontmatter: `grade: A|B|C|D`. In the evidence table: the same letter,
plus the tier in words if the reader may not know the scale. When a source is
authoritative on one claim and interested on another, write that down in the note
rather than splitting it into two notes: `grade` is the dominant grade, and
`grade_exceptions` records the rest.
