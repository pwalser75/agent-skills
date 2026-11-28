# Search strategy

Read this when a first round of searching returned nothing useful, or when the
question is about a domain where the obvious keywords are crowded with marketing.

## Start from the vocabulary of the field

The user's words are rarely the words the sources use. Find one good source first
— a Wikipedia article, a standard, a regulator's page — and steal its terminology:
product names, acronyms, the formal name of the process. Searching with the
insider term is usually worth ten query rewrites.

## Operators that actually change results

| Goal | Pattern | Notes |
| --- | --- | --- |
| Restrict to one site | `site:docs.python.org rate limits` | Best for official docs, GitHub issues, `.gov` |
| Restrict to a domain type | `site:gov`, `site:edu` | Good for regulation and studies, poor for anything current |
| File type | `filetype:pdf "annual report"` | Standards, filings, whitepapers, manuals |
| Exact phrase | `"statutory audit"` | Forces the field's term, kills paraphrase noise |
| Exclude noise | `-site:pinterest.com` | Useful for consumer-facing topics |
| Recency | `after:2025-01-01` | Support varies per engine; verify the result's own date |
| Page title only | `intitle:"release notes"` | Finds changelogs and index pages |

## Search order that wastes least

1. **Official source first.** Docs, changelog, standard, regulation, pricing page,
   status page. If the question is about a product or a law, this is the answer and
   everything else is commentary.
2. **Then the primary document the commentary cites.** Follow the link in the
   article. It is usually a PDF, a filing, or a GitHub issue.
3. **Then reputable secondary reporting**, for context the primary source omits.
4. **Then community sources** (forums, Stack Overflow, Reddit), for lived
   experience and failure modes — never for facts about how something is specified.

## Narrowing a search that returns too much

- Add the constraint that excludes the majority: version number, country, year,
  product tier.
- Search for the thing that would only appear in the answer, not the topic
  ("does X support Y" → search `X Y compatibility`).
- Search the error message verbatim, without the variable parts.
- Look for the index page: `site:docs.python.org "table of contents"`, a docs sidebar,
  a changelog. One index page often replaces five searches.

## Widening a search that returns nothing

- Remove the qualifier that is over-constraining, then re-add it as a filter on
  results rather than in the query.
- Try the previous name of the product, the pre-merger company, the old standard
  number. Naming changes are the most common reason a document "does not exist".
- Try another language, or the jurisdiction's own language, for legal and
  regulatory material.
- Accept the null result: for niche or private topics, the absence of public
  evidence is the finding.

## Judging whether a result is worth opening

Open it if any of these are true: the domain is the organisation that would own
the fact; the title contains a number, a date or a version; the URL looks like a
document rather than a landing page. Skip if the title is a question matching the
query verbatim (that is a keyword page), or the domain is a content mill.

## Recording the search log

Keep the queries that worked and the ones that did not. Two lines at the end of
your notes:

```
Worked: site:eur-lex.europa.eu "creditworthiness" after:2024-01-01
Dead end: "AI credit scoring" — only vendor blogs, no regulator guidance
```

This is the cheapest possible gift to the next session, including your own.
