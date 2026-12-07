# engineering-library — Technical FAQ

[Project index](../index.md) · [Português brasileiro](../../pt-br/faq/index.md)

Technical questions, detailed answers and follow-ups are available directly on this page. Historical milestone statements retain their dates; current corrections below take precedence. First-person examples describe portfolio artifacts, not employment experience. The [study guide](study-guide.md) retains its existing URLs and anchors for compatibility.

[Cross-project technical questions](cross-project-boundaries.md): atomicity, architecture, resource costs, security, testing and recovery.

## Review provenance

Q001–Q005 retain the 2026-10-19 review; Q101–Q111 were consolidated against source `e4289cd7` on 2026-12-07. No sibling application tests or services were executed. See the [scope and evidence record](../operations/documentation-audit-2026-10-19.md).

## Engineering Library interview

> Current baseline — 2026-12-07: progressive local delivery precedes advisory evaluation; AI runs on demand. Automatic quality and human review remain independent; neural training is not established. See [current architecture](../architecture/current-implementation.md).

These conceptual comparisons do not imply runtime integration. Implemented facts, general theory and hypothetical alternatives are explicitly separated.

### Q001 — Introductory: What is Engineering Library responsible for?

**Answer:** Implemented: this repository maintains bilingual project documentation and serves it through a Next.js book reader backed by a Rails catalog API. PostgreSQL persists indexed project identity/visibility and shared annotation locations; Markdown remains the source for document bodies and localized bios. `Catalog::Sync` validates both bios before serializing database writes inside a transaction with a PostgreSQL advisory lock. The catalog endpoint pages active projects, while Next reads scoped collection Markdown on the server. This is an implemented local application, with no claim of production deployment, payment flow or full-project AI acceptance.

Follow-up: Why retain old interview answers instead of replacing them with dossiers? Answers teach reasoning and failure analysis, while dossiers explain mechanisms; both are required. Stable additional Q IDs preserve old numbering and bilingual alignment. Follow-up: What is the cost of self-contained explanations? Shared facts are repeated between project docs and library, so source review and explicit gaps must maintain consistency. Links alone would reduce duplication but fail the interview requirement. Semantic accuracy remains manual review; a successful link check cannot prove an answer is true.

### Q002 — Challenging: How does the validator prevent documentation links from becoming unsafe reads?

**Answer:** Implemented: `tools/check_catalog.py` validates the current project-first tree and reuses parsing/path checks from `tools/check_docs.py`. The older validator also supports the former root-language layout; it is not the primary catalog command. Path classification rejects restricted and outside-workspace components and symlinks before document reads. Source links receive existence/metadata checks rather than source execution. Catalog checks add bilingual path/Q-ID parity, retained interview headings, import provenance and graph reachability from the Library and project indexes. Unsafe links are errors in the current catalog wrapper; external URLs are not fetched.

Follow-up: Is it a race-free sandbox? No. lstat followed by read has a TOCTOU window in a maliciously changing filesystem; the tool assumes a cooperative local workspace. A descriptor-based no-follow traversal could strengthen that at portability cost. Follow-up: Does the Markdown parser fully match GitHub? No. It handles a documented subset of inline/reference links, headings, fences and explicit IDs. Complex nested syntax needs manual review. Exit nonzero indicates errors, JSON contains structured findings, and isolated fixtures exercise failure paths. A validator can expose coverage gaps without deciding technical truth or translation quality.

### Q003 — Intermediate: How does the collection represent and validate navigation without deploying an application?

**Answer:** Implemented: stable Markdown paths are the navigation contract. The current catalog validator loads allowed Markdown, extracts anchors/link targets and walks the link graph from the Library and each project-language index. These Python checks run without Rails, PostgreSQL or Next. The running reader has separate behavior: `documentationEntries` unifies relative document IDs across languages, skips navigation-only indexes and retains substantive indexes, then constructs category/document entries. Thus FAQ indexes containing answers become readable chapters automatically. A passing structural check does not demonstrate browser pagination or runtime API availability.

Follow-up: What is the cost? Reading/parsing grows with documentation bytes and graph traversal with vertices/edges, plus filesystem metadata checks; no performance measurements are available. Follow-up: Can structural validation detect conflicting facts or poor translations? No. It can detect IDs/counterparts and missing answers, but source-grounded content review must judge meaning. Isolated tests prove selected safety/parser/failure contracts, not race-free operation under hostile filesystem mutation or external URL reachability.

### Q004 — Why are filesystem content and catalog synchronization separate consistency boundaries?

**Answer:** `Catalog::Sync` validates both bio files and duplicate stable identifiers before entering a PostgreSQL transaction. Its advisory lock serializes cooperating database sync transactions, not filesystem editors. A file may change after validation; subsequent presenters also read bios from disk. Keep metadata stable during sync, and synchronize explicit bio/name/slug changes. Editing a chapter body needs no database ingest. Missing projects become inactive rather than deleted; stable identifiers preserve catalog identity across supported slug renames. This does not migrate bookmarks, whose project association is a slug string. A successful sync therefore establishes the indexed metadata update under those inputs, not an atomic snapshot of every chapter or automatic repair of old bookmark URLs.

### Q005 — What protects shared annotations, and what does it not guarantee?

**Answer:** All browsers use one local PostgreSQL dataset scoped by canonical project, document and mandatory language. Signed, expiring application CSRF tokens and same-origin proxy checks protect mutations without cookies or profiles. IDs identify distinct annotations; preserved legacy bookmarks use a deterministic location variant. The 200-bookmark admission check is not an exact concurrent quota. Document existence is validated, but arbitrary anchor existence is checked when navigating; changed content may make a location unavailable. See [current architecture](../architecture/current-state.md).


## Application and catalog questions

Existing [application FAQ path](application-and-catalog.md) remains available. The complete answers also appear here; current corrections supersede the former scaffold description.

Read [current architecture](../architecture/current-state.md), [future direction](../architecture/future-direction.md) and the [retained questions](study-guide.md). Implemented means inspected source, not execution in this milestone. Proposed alternatives below are analysis, not the author's undocumented original motivation.

### Q101 — Why Rails with a separate Next.js frontend?

**Answer:** Rails handles validated catalog synchronization, relational annotations and guarded operation coordination; Next renders Markdown and manages browser book layout. HTTP separates their runtime responsibilities. Markdown remains the chapter source of truth, while PostgreSQL stores metadata and annotations. The separation adds builds, dependencies and diagnostic boundaries; it does not prove a benchmark win or Clean Architecture.

**Follow-up:** Can the frontend bypass Rails for every feature? It reads chapters on the server, but catalog/annotations/operations use Rails. Shared notes need persistence and logical locations rather than physical page numbers.

### Q102 — What does Compose reproduce, and why is Python needed on the host?

**Answer:** Default startup runs frontend, backend and PostgreSQL. Ollama uses profile `ai` and `restart: "no"`; research is optional. The normal-user POSIX host adapter acquires authorized source and controls only allowlisted AI services. MakeDocs acquires readiness/model-checked ownership, retains it through evaluation/corrections and releases it afterward. Reading, bios/icons and removal do not start AI.

**Follow-up:** Does stopping containers erase models? No. Model storage remains under `ollama/`; stop is not volume deletion or verified backup. See [runtime and recovery](../operations/runtime-and-recovery.md).

### Q103 — What does a green health status prove?

**Answer:** `RuntimeHealthController.show` reads catalog/bio data and reports host availability separately. Intentionally stopped Ollama or absent adapter heartbeat alone does not make reading unhealthy; database/catalog/file errors can still return HTTP 503. Host-backed mutations require the adapter. Health does not certify restore integrity, model identity or semantic documentation quality.

**Follow-up:** Does delivery mean AI processing finished? No. Local Markdown can be available while advisory evaluation is running; AI stops only when owners/locks/connections/jobs are idle. A pending human review does not keep it running.

### Q104 — How are registration, duplicate prevention and relocation handled?

**Answer:** Relative references resolve from the library checkout on the host. Registration verifies source identity and creates metadata/bios without inference. Stable identity, normalized paths, physical aliases and request IDs prevent duplicate retries. Git root-commit identity describes lineage; current file hashes describe content. Relocation requires the same identity at a new path, the previous source confirmed missing and no ambiguous copies.

**Follow-up:** Does changing an unrelated repository's name migrate annotations? No. Verified source relocation preserves supported identity/reference relationships; it is not a generic slug rename, bookmark rewrite or arbitrary metadata migration.

### Q105 — How do local inference and evaluation work today?

**Answer:** UI and default CLI share `Documentation::Command` and its progressive project-draft dispatch. Explicit initialization loads standards and task-selected, hash-verified knowledge. The approved local model generates bilingual units that are persisted/delivered before independent advisory assessment. Rejection, invalid response or timeout does not erase local output. The bounded source-summary contract remains separate.

**Follow-up:** Is quality established? No. Automatic classifications and source anchors are evidence, not owner approval. A validated human-reference evaluator dataset and reliable quality metrics remain gaps; no neural fine-tuning is implied.

### Q106 — Can the full registration lifecycle work without existing docs?

**Answer:** Registration initializes identity/metadata without inference; authorized generation can deliver to the library even when original source docs are absent. External publication remains separately guarded. `CatalogManagement#remove` checks locks/paths, preserves a hashed archive and catalog-before journal, removes only the selected library directory/registration and updates the index. Source, shared images, models and historical agent evidence are preserved.

**Follow-up:** Can deletion start Ollama? No. It does not acquire AI. The existing UI hides Engineering Library self-removal; backend filesystem checks remain the actual mutation boundary. Full real-project regeneration/deletion was not performed for this documentation review.

### Q107 — Why can representative language differ from the raw leader?

**Answer:** `project_languages.py` measures eligible production source lines, excluding dependency/generated/test/configuration evidence. Raw totals determine `primary_language`; role-weighted scores determine `representative_language`, using backend `1.25` and frontend/other `1.00`. Ambiguity uses other; ties use language name; no implementation yields null language/fallback.

**Follow-up:** Is the weighting a quality measure? No. The [synthetic Go/TypeScript example](../architecture/current-implementation.md) illustrates arithmetic, not measured business importance or a fabricated project inventory.

### Q108 — Who chooses the catalog description and icon?

**Answer:** Source-based authorship supplies biography prose; deterministic metadata writes localized `summary`, language analysis and an explicit `icon` reference in both bios. Default draft bios use a concise summary; complete prose remains in the candidate/README. Registered shared icons resolve through `agent/recovery/project-icons.json`, while existing explicit/custom references are preserved. Backend exposes stored metadata/local bytes and the frontend renders them without inference.

**Follow-up:** Which formats apply? New static assets use WebP; animations use GIF. No static GIF or animated WebP. Actual decoding validates formats; historical originals remain intact. See [biography and images](../architecture/current-implementation.md).

### Q109 — Can an evaluator decision become human approval or trusted training data?

**Answer:** No. `APPROVED`, `REJECTED` and `INCONCLUSIVE` automatic results are independent of human review. Rejected literal claims may receive 0–2 correction attempts, default 2, followed by reevaluation. Original content/assessment and alternatives remain distinct; a different sentence cannot approve the correction.

**Follow-up:** What can feedback improve later? Source-bound generator/evaluator failures and human corrections can inform separately reviewed learning artifacts. Current candidates remain `training_eligible: false`; neither approval nor accumulated prompts trains neural weights.

### Q110 — Where does the agent obtain standards and reusable knowledge?

**Answer:** `AgentInitialization` follows `agent/init/config/runtime.json`, standards references and `agent/knowledge/indexes/runtime.json`. It verifies both standard languages and puts selected English sections plus task-specific skills into the request. Biography/image templates are in the existing documentation standard, not a new parallel rulebook.

**Follow-up:** Does every research file enter the prompt? No. The runtime task allowlist excludes research/evals/quarantine/fine-tuning. These resources and preparation artifacts do not establish deployed vector RAG, a validated dataset or trained LoRA.

### Q111 — How does recovery avoid repeating successful inference?

**Answer:** The canonical `developer-checkpoint/checkpoint.md` points to technical state and integrity manifests. `DOCS_DRAFT_RESUME` checks source/model/mandatory-context identity and authentic response/prose hashes; legacy explicit journal recovery completes or rolls back existing writes. Read historical reports alongside current source and live process/lock evidence.

**Follow-up:** Does a stale RUNNING record restart AI? No. Lifecycle reconciliation requires real ownership; completed/pending human review does not restart a campaign. Preserve original evidence and the 40,000,000-byte physical-artifact policy; recovery is not permission to publish unreviewed text.
