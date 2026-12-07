# Engineering Library: current implementation

[Architecture index](index.md) · [Project index](../index.md)

Consolidated against source `e4289cd7` on 2026-12-07; earlier review at `246f58be` remains historical. This is the current technical baseline; dated audit reports remain historical evidence. Engineering Library is an independent open-source engineering documentation platform under the MIT License (SPDX: `MIT`). Examples below use synthetic project names and checkout-relative paths.

<!-- reading-section: current-implementation-1 -->
## Responsibilities and data ownership

The application combines a project catalog, a bilingual Markdown book reader, shared annotations and local documentation drafting. Next.js renders the catalog and reader; Rails exposes catalog, annotation and development-only management APIs; PostgreSQL persists metadata and annotations. Markdown remains the source of document bodies. Ollama supplies local inference, while a supervised Python process mediates access to registered repositories on the host.

```mermaid
flowchart LR
  Browser[Local browser] --> Next[Next.js frontend]
  Next --> Rails[Rails API]
  Next --> Docs[Library Markdown]
  Rails --> DB[(PostgreSQL)]
  Rails --> Catalog[Catalog and localized bios]
  Rails --> Caller[Documentation command]
  Caller --> Ollama[Local Ollama]
  Caller --> Agent[Initialized standards, skills and model manifest]
  Caller --> Exchange[Private filesystem exchange]
  Host[Supervised host adapter] --> Exchange
  Host -.->|Allowlisted lifecycle| Ollama
  Host --> Source[Registered host source]
  Host -->|Accepted publication only| Original[Original project docs]
  Caller --> Docs
  Caller --> Candidates[Persisted full candidates]
  Candidates --> Review[Advisory review after local delivery]
```

| Data | Authority | Consequence |
| --- | --- | --- |
| Registered projects | `docs/.catalog.json` | Registration is explicit; arbitrary sibling repositories are not automatically enrolled. |
| Display metadata | Matching localized `bio.md` files | Rails validates and synchronizes these into catalog rows. |
| Chapter bodies and navigation | `docs/<slug>/en` and `docs/<slug>/pt-br` | The frontend reads files; PostgreSQL is not the chapter-body store. |
| Notes, highlights, bookmarks | PostgreSQL | Shared by the installation, scoped by project, document and language. |
| Generation ownership and recovery | Private MakeDocs state, manifests and journals | Generated output is not free to overwrite manually maintained files. |
| Source acquisition | Registered relative reference, Git identity and bounded host snapshot | A source snapshot is neither a Git clone nor the entire working tree. |

<!-- reading-section: current-implementation-2 -->
## Frontend and Rails integration

The Next server fetches catalog JSON through `BACKEND_URL`, with a five-second timeout and no-store requests. Rails paginates five projects at a time using a deterministic display-name/stable-ID order. Localized bios provide presentation data. `Catalog::Sync` validates input before applying a transaction and uses an advisory lock; stable identity supports updates and absent entries become inactive rather than deleting shared annotations.

Reader discovery maps API language `pt-BR` to disk directory `pt-br`. Markdown is recursively discovered within the project collection. Navigation-only indexes are excluded from ordinary chapter duplication; the README has a reader identity of its own. Heading slugs, question identifiers and reading-section markers support logical navigation. Physical book pages depend on viewport and font metrics and are not persistent document identifiers.

The reader supports GFM tables, fenced code, Mermaid diagrams and approved source disclosures. Source disclosures use their own approved snapshot catalog and integrity checks; registering a host repository does not expose its arbitrary files in the browser. Search is bounded literal matching, including approved source snapshots where supported, with an 80-result cap. It is not vector retrieval or a PostgreSQL full-text index.

Notes and highlights use logical locations and location variants. Rich notes have a separate content/sanitization pipeline from chapter Markdown; dependency presence does not authorize arbitrary embedded HTML. Deleting a highlight can preserve its note through a nullable relationship. There are no personal accounts or per-browser annotation ownership: CSRF protection and the local management key do not create user identity.

<!-- reading-section: current-implementation-3 -->
## Host access and relative paths

The managed launcher starts a host supervisor before the application containers. The supervisor starts the filesystem worker only while the backend is running, monitors it and restarts an exited worker. Requests and responses cross a private bind-mounted directory; no arbitrary host filesystem HTTP endpoint is exposed.

A reference such as `../example-project` resolves from the Engineering Library checkout root on the host, regardless of shell working directory or container paths. Backslashes are normalized; absolute paths, drive paths, control characters, symlinks and unsafe repository layouts are rejected. A standalone Git repository is required. Identity is derived from sorted root commit hashes, not the remote URL or current HEAD; it identifies lineage, while source-file hashes detect content changes. Shared history alone does not authorize silently selecting among multiple copies.

The adapter acquires bounded, allowlisted source files and existing documentation into a private workspace. It excludes Git objects, secrets-related locations, dependencies, generated output, tests and other configured directories. The caller applies additional source/context and credential checks. The model receives selected evidence, not every acquired byte. See [runtime and recovery](../operations/runtime-and-recovery.md) for the directory layout and publication checks.

<!-- reading-section: current-implementation-4 -->
## Registration, relocation and removal

```mermaid
flowchart TD
  Input[Relative source reference] --> Inspect[Validate path and Git identity]
  Inspect --> Existing{Existing registration?}
  Existing -->|Same source| Reuse[Reuse stable identity]
  Existing -->|New identity| Add[Create registration and bios]
  Existing -->|Same identity at new path| Check[Verify old source missing and unambiguous]
  Check --> Relocate[Update source reference]
  Add --> Ready[Registered without inference]
  Reuse --> Ready
  Relocate --> Ready
  Ready --> Generate[Explicit MakeDocs action]
  Ready --> Remove[Explicit removal]
  Remove --> Archive[Archive library tree and journal removal]
  Archive --> Preserve[Preserve original source and docs]
```

Registration initializes catalog metadata and localized bios without running inference. Repeating an equivalent request reuses the registration instead of creating duplicates. A 32-hex request ID also protects retries; conflicting reuse is rejected. Stable project identity, normalized references and physical-source checks handle equivalent source aliases.

Relocation is a verified operation: the same repository identity must be found at the new relative reference and the old location must be confirmed missing. An available previous copy or ambiguous identity is refused. This is not an unrestricted rename or automatic migration between unrelated repositories. A temporarily unavailable host source is not sufficient reason to delete its registration.

Removal archives the served library project tree, verifies its hash, journals the transition and updates the catalog. The original project's source and manually maintained `docs/` are preserved. Re-registering the same eligible identity/slug can restore the archive and stable ID. Pending generation recovery or delivery can block conflicting operations. No manual lock, state or archive deletion belongs in the normal lifecycle.

Expected user lifecycle: register → generate → update → remove registration → register again → generate again. First generation supports an absent original `docs/`; publication creates the required directories. Registration success alone does not prove model readiness or publication success.

<!-- reading-section: current-implementation-5 -->
## Generation and publication

The frontend generation/update action and default `make docs` reuse `Documentation::Command` with project documentation enabled. Its current dispatch is `process_draft` → `generate_project` → `generate_draft_project`. Source analysis, explicit agent initialization and task-selected knowledge precede structured bilingual authorship. Each completed unit is saved as a candidate and delivered to the library before post-generation advisory evaluation. Biography, architecture, components, FAQ and applicable guides are planned from bounded source evidence; this is not a guarantee of complete system coverage.

Local `docs/<slug>/{en,pt-br}/` files are readable independently of `APPROVED`, `REJECTED` or `INCONCLUSIVE` automatic quality. The outer operation can still be evaluating/correcting while generation is `GENERATED` and local delivery `DELIVERED`. Generation, persistence, evaluation, human review and publication have independent records. `CatalogManagement#status` reconciles current receipt fields without rewriting historical decisions. Automatic correction creates alternatives, not silent promotion or replacement of original review content.

Historical strict source-summary/accepted external publication remains a separate contract. It uses ownership/source/document checks, before-images and recoverable journals before changing original project `docs/`. Default draft delivery is not external publication, and per-file atomic replacement is not a distributed transaction. See the [MakeDocs contract](../training/local-documentation-command.md) and [recovery guide](../operations/runtime-and-recovery.md).

<!-- reading-section: current-implementation-6 -->
## Runtime boundaries and present limitations

Default Compose startup selects frontend, backend and PostgreSQL. Ollama is on demand under profile `ai`; optional research remains outside normal startup. `AIRuntime` runs inside the existing host adapter, with allowlisted Docker lifecycle operations, process-bound owners, readiness/model checks and idle cleanup. The application gets no Docker socket or privileged container. AI stays alive through generation/review/corrections but can stop with human review still pending. See [runtime ownership and security](../operations/runtime-and-recovery.md).

Source and agent mounts retain explicit scopes; frontend/backend currently receive the library mount writable. `/up` validates catalog/bio access and reports host availability separately; neither intentionally stopped Ollama nor absent host heartbeat alone makes reading unhealthy. Host-backed mutations still require the adapter. Health is not proof of approved model availability, source backup, complete generation or factual correctness.

Management remains development-only, guarded by private key, loopback/origin checks and bounded bodies, not a public identity system. The 2026-12-07 record verifies the local macOS/Docker Desktop ARM64 environment and a real isolated one-chapter flow; other native hosts, global daemon restart, live optional search and a fresh factual correction remain unverified. Desired factual/translation quality, a validated human-reference evaluator dataset and neural fine-tuning are not established.

<!-- reading-section: current-implementation-7 -->
## Source map

Paths are relative to the repository root; symbols describe the inspected implementation rather than frozen line numbers.

| Source | Responsibility |
| --- | --- |
| `compose.yaml`, `docker/Dockerfile`, `docker/backend-entrypoint.sh`, `docker/frontend-entrypoint.sh` | Containers, mounts, dependencies and startup |
| `tools/init_dev_env.py`, `tools/library_runtime.py`, `tools/host_filesystem.py` | Managed host lifecycle and filesystem protocol |
| `backend/lib/documentation/catalog.rb`, `catalog_management.rb`, `host_filesystem.rb`, `command.rb` in the same directory | Source identity, catalog lifecycle, acquisition and generation |
| `backend/app/services/catalog/sync.rb`, `page.rb`, `files.rb` in the same directory | Metadata validation, persistence and pagination |
| `backend/app/controllers/runtime_health_controller.rb`, `backend/config/routes.rb` | Health and API routing |
| `frontend/lib/catalog.ts`, `documentation.ts`, `markdown.ts`, `reading-order.ts` in the same directory | Server data access and reader discovery |
| `frontend/lib/source-snapshot.ts`, `source-references.ts`, `source-search.ts` in the same directory | Approved source presentation and search |
| `frontend/app/api/catalog-management/[[...operation]]/route.ts` | Local management proxy |
| `tools/ai_runtime.py`, `backend/lib/documentation/draft_generation.rb`, `agent_initialization.rb`, `biography_metadata.rb`, `image_assets.rb` in that Ruby directory | On-demand ownership, progressive delivery/evaluation, initialization and metadata/image contracts |

Continue with [MakeDocs](../training/local-documentation-command.md), [operations](../operations/runtime-and-recovery.md) and [architecture decisions](decisions.md).

<!-- reading-section: current-biography-language -->
## Biography identity and programming language analysis

The generic workflow uses source evidence to draft purpose, capabilities, relevant frameworks, components and limitations in both languages. These are source-grounded model claims to review, not guaranteed deductions from a project name. Language/architectural measurements are deterministic: `ProjectRefinement#project_language_profile` invokes `project_languages.py --root` over the safe source inventory; a host-acquired snapshot retains its acquisition limits.

`entry` classifies extensions/manifests; `detect` excludes manifests from production-line totals, dependencies, tests, generated/configuration/minified/declaration files, hidden paths, recognized third-party banners and identical `resources/`/`public/` build copies. `inventory` refuses symlinks, omits files over 1 MiB and records revision, analyzer hash, omissions and scope. Python tokenization and lexical comment/blank-line removal approximate source lines, not semantic complexity; docstrings/mixed templates and heuristic role detection remain limitations.

`architecture` uses framework/dependency context and code patterns to assign backend, frontend or other roles. Exclusive backend production lines have weight **1.25**; frontend, other and ambiguous roles use **1.00**. Blade templates are frontend. The percentage is `100 × language_lines / total_lines`; `primary_language` is the raw leader. The representative score sums `source_lines × role_weight`; `representative_language` is its leader. Ties use language name. With no eligible implementation, languages are null, distribution empty and fallback is `no-implementation-evidence`; a manifest alone does not manufacture a production-language percentage.

Synthetic arithmetic, not a project measurement: 100 Go backend lines and 120 TypeScript frontend lines give raw shares about 45.45%/54.55%; scores are 125/120. TypeScript is statistically predominant, while Go is architecturally representative. The weighting reflects the configured preference for backend responsibilities, not measured business importance or performance. Persisted project measurements retain their own source revision and are not automatically refreshed by reading the catalog.

`BiographyMetadata.frontmatter` defines `id`, official `name`, localized `summary`, `primary_language`, `representative_language`, `icon` and compact `language_analysis`. Full evidence is represented by count/inventory checksum/role totals in compact metadata. IDs, names, language analysis and icon reference must agree across bios; localized summary/body may differ by translation. `Catalog::Sync.call` validates the pair before database writes. Markdown remains authority for presentation; PostgreSQL indexes identity/visibility rather than biography prose.

The full generated biography stays in the candidate and generated README. Default `draft_biography_bytes` writes frontmatter plus the first eligible prose sentence selected by `Catalog.summary` as concise catalog bio; the strict `project_bio_bytes` path can retain full body prose. Registration initially uses `pending-source-analysis` metadata and placeholders without inference; it does not already infer purpose or architectural percentages. The existing Engineering Library bio persists `icon: language:Ruby` and a dated analysis; older TypeScript-icon decisions are historical, not the current persisted choice.

Sources: [language analyzer](../../../../backend/lib/documentation/project_languages.py) (`entry`, `source_lines`, `architecture`, `summarize`, `inventory`), [project metadata workflow](../../../../backend/lib/documentation/project_refinement.rb) (`project_language_profile`, `prepare_project_icon`), [metadata definition/template](../../../../backend/lib/documentation/biography_metadata.rb), [catalog summary](../../../../backend/lib/documentation/catalog.rb) and [bio synchronization](../../../../backend/app/services/catalog/sync.rb).

<!-- reading-section: current-image-reference -->
## Persisted icon references and image policy

`prepare_project_icon` preserves an explicit validated non-pending icon and existing custom artwork; source remeasurement is not permission to silently change visual identity. For a newly pending selection, the representative language may resolve through `agent/recovery/project-icons.json` to shared local `agent/recovery/icon-assets/*.webp`. Without an approved asset, the reference is `fallback`; a custom project image uses `img/icon.webp`. A `language:<registered-language>` reference is an identifier, not an arbitrary remote URL, absolute path or Base64 image. Both biography languages retain the same reference.

`BiographyMetadata.shared_icon` checks registry/path containment, symlinks, SHA-256 and decoded WebP validity. `Catalog::Files.bio` exposes persisted summary/language/icon metadata; `Catalog::Files.icon` resolves the local bytes and the existing frontend renders the supplied URL. Reading descriptions/icons requires no inference and does not select a new icon in the browser. Shared assets are reused rather than copied per project.

The owner-approved policy is **static WebP, animated GIF**, never static GIF or animated WebP. WebP supports compact reusable static assets and alpha transparency; GIF provides the selected animation format with palette/transparency limits. Smaller output is not guaranteed. `ImageAssets.persist` uses existing ImageMagick, validates real signatures/decoded format/frame count, preserves dimensions/transparency and checks lossless visible pixels/alpha or animation timing/loop where applicable. `Command#atomic` gates new image writes; explicit preimages preserve original bytes. Missing tools/support cause a clear error, not dependency installation or invented encoding.

Historical PNG/SVG or research originals are preserved, not retroactively converted by policy. Inline Mermaid/SVG code rendering is distinct from a new exported static image. The static icon endpoint remains WebP, not the animated-media route. No image conversion or visual change belongs to this consolidation. The authoritative [documentation standard](../training/documentation-standard.md), markers `standard-biography-metadata` and `standard-image-formats`, is loaded through the existing [initialization references](../../../../agent/init/documentation-standards/references.json); its template, operational instructions and task-selected authoring skill remain unchanged.

Sources: [image validation/persistence](../../../../backend/lib/documentation/image_assets.rb), [bio/icon reader](../../../../backend/app/services/catalog/files.rb), [project API](../../../../backend/app/controllers/api/projects_controller.rb), [icon component](../../../../frontend/components/project-list.tsx) and [initialization loader](../../../../backend/lib/documentation/agent_initialization.rb).
