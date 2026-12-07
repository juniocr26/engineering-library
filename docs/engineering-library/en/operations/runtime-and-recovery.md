# Runtime, filesystem publication and recovery

[Operations index](index.md) · [Architecture](../architecture/current-implementation.md) · [Português brasileiro](../../pt-br/operations/runtime-and-recovery.md)

Source review: 2026-12-07, `e4289cd7`. This guide separates current operation, recorded verification and preservation policy. No startup, inference, deletion or training is performed merely by following its links.

<!-- reading-section: runtime-and-recovery-1 -->
## Managed lifecycle

Use Python 3.10+ and Docker Compose from a POSIX host; Windows requires the existing WSL2 environment. The managed launcher preserves an existing `.env`, prepares the existing mount metadata and starts the normal-user supervisor. Normal startup no longer runs model bootstrap or starts AI.

```sh
python3 -B tools/init_dev_env.py up -d --build --wait --wait-timeout 600
python3 -B tools/init_dev_env.py status
python3 -B tools/init_dev_env.py stop
python3 -B tools/init_dev_env.py up -d
python3 -B tools/init_dev_env.py restart
python3 -B tools/init_dev_env.py down
```

These are operational commands, not read-only validation: startup may install locked dependencies and runs `db:prepare catalog:sync`. It no longer waits for the host adapter before Rails starts. `status` also initializes missing local environment files. A partial frontend stop retains the backend's adapter. `down` rejects destructive volume/image options; stopping/removing a container is not deletion of bind-mounted data or proof of backup restoration. Plain Compose startup does not provision the host supervisor, although persisted documentation can still be read.

Normal services are `frontend`, `backend` and `postgres`. Backend depends on PostgreSQL health; frontend depends on backend health. `ollama` is in profile `ai`, `research` remains in the optional research overlay/profile, and both AI-related services have `restart: "no"`. This also matters for an already-created container; profiles alone do not override daemon restart policy. Model storage remains `./ollama:/root/.ollama`; PostgreSQL remains under `.dockerized-postgres/`. No model reinstall is required after a normal stop.

For an authorized MakeDocs operation, `Command#ensure_ai_runtime` requests `ai_acquire` through the existing file exchange. `AIRuntime` validates the configured model/digest and owner process, reuses the existing container with Docker start, or provisions only the allowlisted missing service through Compose with `--no-deps --no-recreate --pull never`. It checks running state, `/api/version`, `/api/tags` and exact installed model identity. Search mode additionally checks the optional research health. Readiness retries are bounded to 60 seconds after startup; acquisition IPC allows 240 seconds. Missing images/models or unavailable dependencies cause recorded failure, not downloads or model substitution.

Ownership spans generation, persistence, advisory review and authorized corrections. `ensure`/`at_exit` release normal owners; periodic host reconciliation handles dead processes/backend restarts. A completed operation cannot stop another valid owner. A new request arriving during shutdown waits for serialization, then can start the service again. The host checks token/PID/start ticks/container startup identity, the command lock, established backend connections to port 11434 and accepted live catalog jobs with matching process/job IDs. A stale journal, reused PID or pending human review alone does not keep AI running. Unavailable runtime evidence defers cleanup safely rather than guessing. Idle services receive graceful Docker stop with a 30-second grace period, without container/volume removal.

Security boundary: only fixed `ollama`/`research` services from this checkout's Compose project and service/working-directory labels are eligible. There is no arbitrary command/container parameter, application Docker socket, privileged container or unsecured daemon endpoint. The existing POSIX host supervisor owns Docker execution; the model never generates these infrastructure commands.

<!-- reading-section: runtime-and-recovery-2 -->
## Private operational directories

Paths below are checkout-relative. Never copy credentials, raw private source, host-specific paths or inference envelopes into public documentation.

| Location | Role and authority |
| --- | --- |
| `docs/<slug>/{en,pt-br}/` | Official local reader Markdown; delivery does not imply human approval or external publication |
| `backend/storage/makedocs/runtime/` | Management key and management/command locks; a key is never documentation content |
| `backend/storage/makedocs/state/management/` | Existing catalog jobs, logs/configs, removal archives and receipts |
| `backend/storage/makedocs/state/runs/<run>/` | Generation input/result, original requests/responses in `generation-events.ndjson`, `draft-status.json`, candidates and delivery receipts |
| `backend/storage/makedocs/state/runs/<run>/delivery-preimages/` | Preserved prior local bytes, including original image bytes when applicable |
| `backend/storage/makedocs/state/runs/<run>/refinements/` | Original rejected content/evaluation, correction instruction, response, alternative Markdown, reevaluation and attempt/summary records |
| `backend/storage/makedocs/evaluations/` | Outputs of explicit evaluation/temporary workflows; not automatic training or publication |
| `backend/storage/makedocs/state/` | Legacy ownership manifests, publication journals and `removal.pending.json` |
| `backend/storage/makedocs/filesystem/host/` | IPC, workspaces, heartbeat, `lifecycle.log`, `ai-runtime.json` and lifecycle locks |
| `backend/storage/makedocs/filesystem/host/workspaces/<reference-sha256>/` | Bounded source snapshot/staged docs and `snapshot.json`; not a dataset or another registered project |
| `agent/artifacts/candidates/<run>/` | Existing canonical preservation mirror of draft evidence/candidates with SHA-256/size manifest |
| `agent/research/`, `agent/checkpoints/`, `agent/evals/` | Historical experiments, technical recovery and evaluation evidence; not automatic trusted knowledge |
| `agent/knowledge/`, `agent/skills/`, `agent/init/`, `agent/harness/`, `agent/analyzers/` | Maintained resources with distinct consumers; only explicitly selected content reaches requests |
| `agent/authoring.json`, `agent/artifacts/fine-tuning/`, `agent/models/` | Authoring examples/preparation or model-related artifacts where present; names alone establish neither a validated training set nor trained weights |
| `agent/recovery/`, `ollama/` | Approved model/asset registries, recovery manifests/partitions and runtime model storage |
| `developer-checkpoint/checkpoint.md` | Sole human-readable operational entry point, referencing technical records rather than duplicating them |

Workspace keys hash the normalized relative reference; the staged source retains its repository directory name and acquisition bounds. A prepared snapshot is not a full Git clone or a verified backup.

Original and revised candidates, rejected/inconclusive assessments and human feedback have different evidential roles. `HostFilesystem.preserve_attempt` records origin, input/model/context/source references, classification, size and SHA-256 for draft mirrors, including `trusted_knowledge_eligible: false` and `training_eligible: false`. Mirroring can be deferred when transport is unavailable while private originals stay durable; an expected path alone is not proof that its mirror is complete.

Preservation policy requires original retention, confidentiality/generalization before reusable knowledge, deterministic lossless partitioning above 40,000,000 bytes per physical versioned AI artifact, SHA-256 manifests and verified reconstruction. Existing model/research restoration tools implement specific partitioned formats; this is not a universal automatic partitioner for every new file. Draft refinement records reject oversized JSON and the preservation adapter refuses oversized canonical files pending partitioning. Its two private/canonical representations have different consumers; do not create redundant archive hierarchies or remove either without checking recovery consumers. No automatic evaluator approval promotes a candidate into a validated training dataset.

<!-- reading-section: runtime-and-recovery-3 -->
## Acquisition and first generation

`HostFilesystem.resolve` and `prepare` use the registered relative source reference, Git lineage identity and the descriptor-based no-follow primitive in `agent/tools/documentation_workspace.py`. Defaults are 32 MiB per acquired file, 512 MiB total source, 128 MiB documentation, 200,000 visited entries and 100,000 acquired files. These acquisition limits are separate from model-context selection and do not guarantee complete source coverage. An analyzed repository is never executed.

The original project's `docs/` need not exist. A staged destination can be prepared without writing the original. Default draft delivery goes to the library's existing reader paths, not automatically to the external project. Original directories are created only by the separately guarded publication path. Source changes invalidate applicable reuse/publication checks rather than silently claiming the new revision was documented.

On case-insensitive filesystems, aliases such as `pt-BR`/`pt-br` are accepted only with physical-file identity. Distinct case-sensitive paths are not merged. Language inventory excludes generated/dependency/test/configuration evidence separately from technical source selection; see [biography and language analysis](../architecture/current-implementation.md).

<!-- reading-section: runtime-and-recovery-4 -->
## Publication sequence

The earlier evaluator-first two-destination summary sequence is a retained legacy publication contract, not the current default project's delivery gate.

```mermaid
sequenceDiagram
  participant Job as Existing catalog operation
  participant Cmd as MakeDocs command
  participant Host as Host adapter and AI lifecycle
  participant Docs as Local library Markdown
  Job->>Host: Prepare authorized source snapshot
  Job->>Cmd: Generate/update selected project
  Cmd->>Host: Acquire AI and verify readiness
  loop Each completed bilingual unit
    Cmd->>Cmd: Preserve original response and candidate
    Cmd->>Docs: Deliver verified Markdown and navigation
  end
  Cmd-->>Job: Delivery progress and inspectable reader paths
  Cmd->>Cmd: Advisory evaluation and bounded correction alternatives
  Cmd->>Cmd: Persist final generation/evaluation states
  Cmd->>Host: Release AI ownership
  Host->>Host: Reconcile owners, locks, requests and jobs
  Host-->>Host: Stop idle AI services
  Cmd-->>Job: Delivered documentation, human review remains independent
```

The existing reader reads physical library files without evaluator approval. Generation/delivery can be complete while the outer operation is still evaluating; do not stop AI just because Markdown appeared. Rejected or inconclusive quality does not invalidate successful delivery. Human review does not require idle AI to remain active. `CatalogManagement#generate` records `documentation-delivered-unreviewed` after the child confirms generation, persistence and delivery.

Separate accepted external publication retains source/directory/document hash checks, allowed targets, before-images and recoverable journals. `HostFilesystem.publish` does not grant permission by itself. Multi-file library/staged/original writes are not one distributed transaction; per-file atomic replacement cannot substitute for publication authorization. Legacy `delivery: pending` recovery is not automatic promotion of current unreviewed candidates.

<!-- reading-section: runtime-and-recovery-5 -->
## Errors and recovery

| Evidence | Interpretation and authorized next step |
| --- | --- |
| `/up` succeeds while Ollama is stopped | Intended normal library state; no inference is required for reading |
| Missing host heartbeat | Reading can remain available; managed source/lifecycle mutations require the adapter, so inspect private supervisor logs |
| AI startup/model check fails | Preserve job/lifecycle errors and documents; do not download/swap models or delete storage |
| Generation is partial | Retain completed bilingual units, original responses, candidates and receipts; inspect valid recovery boundaries |
| Evaluation rejects/times out/is invalid | Preserve delivered docs and original decision/error; human review remains independent |
| Job or run says `RUNNING` without its process | Reconcile actual process/boot/lock evidence; do not automatically restart historical campaigns |
| Hash/ownership conflict | Preserve human edits and before-images; compare evidence rather than deleting the ownership manifest |
| `<slug>.pending.json` or `delivery: pending` | Inspect the legacy journal/config and permission to complete/rollback publication before acting |
| `removal.pending.json` | Recover using catalog-before bytes and verified archive; ambiguous state fails closed |
| Human review is pending | Retain documents/assessments; idle AI can stop and be acquired again for a later authorized correction |

`DOCS_DRAFT_RESUME=<run>` verifies project/source/model/mandatory-context identity and response/prose integrity; it does not reuse a different contract merely to avoid work. `--recover complete`/`--recover rollback`, scoped by `--project`, recover the existing strict journal and do not initiate new draft authorship. Lock-file existence alone does not prove an active owner.

The developer checkpoint is human-readable operational context maintained explicitly during authorized work, not a model checkpoint or daemon. Policy calls for updates at significant milestones and about every 30 minutes during prolonged authorized work, reserving resources for a safe persistence boundary and final report. Before resuming, compare its revision/status with live processes, technical journals and SHA-256 manifests; keep unresolved history and avoid repeated valid inference. Git versions reviewed code/knowledge/manifests but does not replace uncommitted runtime data. The old root checkpoint path is legacy fallback only; historical reports do not override current source and no second active checkpoint is created. Abrupt termination can prevent final checkpoint writing, so zero loss is not guaranteed.

### Documentation removal without AI

`CatalogManagement#remove` takes the existing command lock, validates the registered project and direct authorized documentation directory, rejects symlinks/traversal and conflicting recovery, hashes a complete private archive, journals catalog-before state, removes the served directory and registration, then synchronizes the index. Failures use the existing archive/journal recovery. Source repositories/original docs, shared icons/assets, other projects, models, agent knowledge and evaluation/training history are not deletion targets. A local archive is recovery evidence, not a verified off-machine backup.

This path never calls `ensure_ai_runtime`. The existing frontend hides Engineering Library's own removal action; that UI choice is not a claim that every backend caller has a special self-removal prohibition. Existing confirmation and development authorization remain unchanged. No actual project is deleted for documentation validation.

<!-- reading-section: runtime-and-recovery-6 -->
## Health and diagnosis

```sh
docker compose ps -a
docker compose logs --tail=100 backend frontend
curl --fail --silent --show-error http://127.0.0.1:3198/up
# Only when AI is already running; exec does not start a stopped service:
docker compose exec -T ollama ollama list
```

`RuntimeHealthController.show` reads catalog/bio data and reports host availability as a field; absent Ollama or host heartbeat alone is not an infrastructure failure. Catalog/database/file errors can still produce HTTP 503. PostgreSQL uses `pg_isready`; frontend health requests backend `/up` and its homepage. A green check does not certify all records, restore integrity, model identity, factual quality or complete operation acceptance. Catalog API access may synchronize metadata and is not a strictly read-only database probe.

The 2026-12-07 checkpoint records runtime verification on macOS/Docker Desktop with Linux ARM64 containers: reading/bios/icons/health without AI, a real isolated generated bilingual chapter, review timeout preserving output, automatic stop, two real owners and dead-owner cleanup, temporary removal and backend/frontend restart. It records an active inference sample around 4.18 GiB and stopped-container accounting of 0 B; these are observations, not promised savings of total host/VM RAM. The global Docker daemon was not restarted; Windows/WSL2, independent Linux hosts, Mac Intel, live search and a new factual correction were not runtime-validated there. This consolidation only rechecks documentation against those records/current source.

Sources: [AIRuntime](../../../../tools/ai_runtime.py), [managed launcher](../../../../tools/init_dev_env.py), [supervisor](../../../../tools/library_runtime.py), [host adapter](../../../../tools/host_filesystem.py), [locations](../../../../backend/lib/documentation/locations.rb), [catalog management](../../../../backend/lib/documentation/catalog_management.rb), [health controller](../../../../backend/app/controllers/runtime_health_controller.rb), [Compose](../../../../compose.yaml) and [developer checkpoint](../../../../developer-checkpoint/checkpoint.md).
