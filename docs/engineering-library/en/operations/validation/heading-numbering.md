# Canonical heading numbering verification — 2026-10-19

The existing `documentationEntries` tree remains the sole numbering authority.
`numberHeadingUnits` resolves document titles and sections by canonical document ID
and original Markdown AST anchor. It copies the resolved entry ID and number into
presentation metadata. TOC, project chapter links, local chapter links and Markdown
headings consume these numbers without counters in UI components. Typography runs
independently; heading source, search text and anchor identities remain unchanged.
Only an exact matching numeric prefix is deduplicated; unrelated numeric literals
are preserved. The same rendered headings enter the existing measured pagination.

## Complete catalog audit

Historical private-source details omitted from this public projection; originals are retained locally. No historical result was rerun or revalidated by this omission.

## Regression coverage and executed checks

Historical private-source details omitted from this public projection; originals are retained locally. No historical result was rerun or revalidated by this omission.

