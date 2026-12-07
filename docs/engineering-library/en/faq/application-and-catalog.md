# Application, catalog and MakeDocs FAQ

[FAQ index](index.md) · [Current architecture](../architecture/current-implementation.md) · [Português brasileiro](../../pt-br/faq/application-and-catalog.md)

Consolidated from source `e4289cd7` on 2026-12-07. Existing Q IDs/headings are retained; dated runtime observations are attributed in the linked chapters. This review runs no inference or training.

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
