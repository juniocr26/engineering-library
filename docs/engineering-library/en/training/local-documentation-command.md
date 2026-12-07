# Local documentation command: generation, evaluation and publication

[Training index](index.md) · [Current architecture](../architecture/current-implementation.md) · [Português brasileiro](../../pt-br/training/local-documentation-command.md)

<!-- reading-section: local-documentation-command-1 -->
## Operational status and scope

Source consolidation: 2026-12-07, revision `e4289cd7`. MakeDocs delivers structured English/Brazilian Portuguese Markdown before advisory evaluation. Delivery is neither factual approval nor authorization to publish into an external source repository. The project workflow includes biography, architecture, components and technical FAQ, with a usage guide when source evidence supports it; its plan and selected context do not prove complete repository coverage.

The former bounded `guides/generated-source-summary.md` contract remains an explicit source-summary/research path. Historical descriptions of that output as the default project generator, or evaluator acceptance as a prerequisite for project Markdown, are superseded here. No neural training or inference was performed for this consolidation.

<!-- reading-section: local-documentation-command-2 -->
## One normal generator, two entry points

Registration validates an authorized source and initializes catalog/bio metadata without inference. The existing generation/update action invokes `CatalogManagement#generate`, which launches `Documentation::Command` with `DOCS_REQUIRE_PROJECT_DOCUMENTATION=1`. The default `backend/Makefile` selects that project contract too. `process` dispatches to `process_draft`; `generate_project` selects `generate_draft_project` before historical strict authoring branches. The environment default named `strict` alone does not turn the default project workflow back into evaluator-gated generation.

```sh
# Mutates the selected registered project's documentation; authorize it first.
docker compose exec -T backend make docs DOCS_ARGS='--project example-project'
```

Use managed application startup first; no manual Ollama startup is required. `example-project` is an existing registration, not an instruction to discover siblings. `DOCS_WORKFLOW=project` selects the separate explicit-plan `ProjectCommand`/`SectionCommand` workflow; do not confuse that CLI option with the normal project-documentation contract. See [runtime and recovery](../operations/runtime-and-recovery.md).

<!-- reading-section: local-documentation-command-3 -->
## Source and context preparation

The host adapter verifies relative source/Git identity and stages permitted bytes without executing analyzed code. Acquisition bounds and inference-selection bounds are separate. Project analysis uses `project_evidence`, `project_structure.py`, native/source analyzers and evidence cards with paths, symbols, line ranges and hashes. README introduction can be selected as untrusted context, not accepted technical truth. Omitted files and selected source snapshots remain part of provenance; bounded evidence is not a whole-system audit.

`AgentInitialization#initialize_agent` reads `agent/init/config/runtime.json`, `agent/harness/responsibilities.json`, operational rules, the standards reference list and `agent/knowledge/indexes/runtime.json`. It checks existence, UTF-8 and required sections of both documentation-standard peers, records hashes and selects the English projection of `standard-writing`, `standard-bilingual`, `standard-traceability`, `standard-biography-metadata` and `standard-image-formats`. `initialized_request` prefixes this context to the actual model request. The mandatory context ceiling is 12,288 bytes.

`runtime_skill_context('generation')` selects hash-verified, retrieval-eligible `skills/evidence/SKILL.md` and `skills/authoring/project.md`. The index also declares `skills/review/SKILL.md` for evaluation; the current reviewer actually reads that file through `project_verification_context`, rather than invoking the evaluation selector. These paths are relative to `agent/`. `first_generation_review` separately reads/audits `research/final-intensive-20261121/documentation-done-v3.json`; that audit is not injection of the entire policy or proof of every declared gate. The prompt criteria are defined in the review implementation. The research corpus, evaluation answers and fine-tuning directories are not recursively injected. A file's presence does not prove consumption. Harness/config fields are descriptive routing metadata, not independent orchestration: current executable code takes precedence over stale hints such as a draft-wide deadline or candidate-only output.

Authoritative resources, not competing standards. Runtime selection does not grant new owner approval to the standard as a whole; its retained editorial status and explicitly approved policy sections remain distinct:

| Resource | Actual responsibility |
| --- | --- |
| [Documentation standard](documentation-standard.md) and its PT-BR peer | Writing, bilingual/traceability rules; biography template and image policy under the markers above |
| [Operational instructions](../../../../agent/init/rules/operational.md), `agent/instructions.en.md`, `agent/instructions.pt-BR.md` | Maintained instructions; the runtime configuration explicitly loads the operational rule file, not every instruction automatically |
| [Project authoring skill](../../../../agent/skills/authoring/project.md) | Task-selected generation context; not modified model weights |
| [Harness](../../../../agent/harness/responsibilities.json) | Responsibility map and image-policy declaration checked at initialization |
| [Runtime knowledge index](../../../../agent/knowledge/indexes/runtime.json) | Task/hash allowlist; excludes research, evals, quarantine and fine-tuning context |

<!-- reading-section: local-documentation-command-4 -->
## Approved resources and local inference

The configured default remains `llama3.2:3b` at `http://ollama:11434`. `Command#ensure_ai_runtime` acquires the host-managed service; readiness checks precede inference. `verify_model_identity` checks the approved recovery identity, required skill hashes and installed model digest. There is no automatic download, replacement model or cloud fallback.

Requests use structured bilingual JSON with `temperature: 0`, `seed: 42` and the existing 16,384-token context setting. `generate_draft_project` requests prose arrays per language, joins original paragraphs deterministically and records the authentic response. The maximum transport timeout is 1,800 seconds per request; `process_draft` clears the draft-wide generation deadline. The legacy automatic Python fact path has separate budgets. `keep_alive: 0` releases a model runner; only lifecycle ownership controls container shutdown. A seed does not guarantee identical prose across environments.

For eligible text-chat requests, `fit_model_context` conservatively estimates complete UTF-8 prompt bytes plus output/framing budgets, with a 4096 floor and 2048 steps up to the configured ceiling. Other request shapes retain the configured window. It does not trim content or provide tokenizer/semantic coverage guarantees; see the retained repository overview for dated resource observations.

<!-- reading-section: local-documentation-command-5 -->
## Evaluation gates

```mermaid
flowchart TD
  Source[Authorized source and initialized context] --> Plan[Source-supported bilingual plan]
  Plan --> Generate[Local model generates a unit]
  Generate --> Persist[Atomic candidate files and receipt]
  Persist --> Deliver[Local docs delivery and navigation]
  Deliver --> More{More planned units?}
  More -->|Yes| Generate
  More -->|No| Review[Evaluate persisted original prose]
  Review -->|Rejected claims| Correction[Bounded alternatives and reevaluation]
  Review -->|Approved or inconclusive| Human
  Correction --> Human[Independent human review]
  Deliver --> Reader[Existing reader can inspect Markdown]
```

`draft_persist` saves each completed bilingual unit, then `draft_deliver` copies verified content to `docs/<slug>/{en,pt-br}/`. Navigation and README assembly are deterministic. Before-images and delivery receipts preserve prior bytes; repeated delivery checks hashes and refuses conflicting edits. Completed chapters survive later generation failure. Security checks for paths, symlinks, credentials, integrity and ownership remain enforced; advisory rejection is not permission to bypass them. Biography projection is explained in [current implementation](../architecture/current-implementation.md).

Only after generation/persistence/local delivery complete does `evaluate_draft_project` evaluate hash-verified, complete persisted candidates, including biography prose rather than the catalog summary. `first_generation_review(advisory: true)` returns `APPROVED`, `REJECTED` or `INCONCLUSIVE`. Findings retain a literal claim, paragraph, language, source path/line/symbol/snapshot, compared source fact and reason. Invalid/incomplete assessments, timeouts and unavailable services become inconclusive operational evidence; they do not erase delivered Markdown. Lexical/mechanical or similarity signals are not factual truth, and structural chapter coverage is not semantic approval.

`draft_refine_chapter` creates alternatives only for rejected verbatim claims. `DOCS_CORRECTION_ATTEMPTS` accepts `0..2`, default `2` per rejected unit. Instructions, original evaluation, model response, revised candidate and independent reevaluation are preserved. Unchanged/repeated output, missing evidence, disagreement, inconclusive review or new contradictions bound/stop correction. Approval of a different sentence cannot approve the replacement. Alternatives do not overwrite the original review version or automatically publish it.

Independent evaluation means a separate review of persisted content, not a different provider/model: generator and evaluator currently share the configured model. `tools/documentation_similarity.py` and `tools/documentation_quality.py` are separate utilities, not approval conditions inside `draft_persist`. Similarity can flag lexical differences but cannot establish factual truth, equivalent translation or evaluator accuracy.

Human review remains independent. No owner approval is inferred from automatic approval, rejection, correction or similarity. A validated per-finding human-decision ledger and reliability metrics remain gaps: the current evaluator reports no validated human reference samples, so precision/recall/agreement values are not established. Existing source-bound feedback and historical review records are evidence, not fabricated owner decisions. Candidates and automatic corrections remain `training_eligible: false`. False approvals/rejections require a source-validated human finding retained alongside the original content/decision, correction and revision; the current pipeline does not automatically curate these into validated learning cases.

<!-- reading-section: local-documentation-command-6 -->
## Ownership, no-op and recoverability

Generation (`NOT_STARTED`, `RUNNING`, `GENERATED`, `PARTIAL`, `FAILED`), persistence (`NOT_STARTED`, `PARTIALLY_PERSISTED`, `PERSISTED`, `FAILED`), automatic evaluation (`NOT_STARTED`, `RUNNING`, `APPROVED`, `REJECTED`, `INCONCLUSIVE`), human review (`PENDING`, `APPROVED`, `REJECTED`) and publication readiness (`NOT_READY`, `READY`, `PUBLISHED`) are separate meanings in existing records, not new database states. Default drafts record publication `NOT_ATTEMPTED`. Local delivery also has its own receipt/status. `CatalogManagement#status` projects current fields from a validated `draft-status.json` without rewriting the historical job outcome. A completed outer operation is not factual or human approval.

`DOCS_DRAFT_RESUME=<run>` reuses authentic completed responses only when project, source checksum, selected model and mandatory-context hash match. Recovery verifies response/body/prose hashes and bounded ancestry; changed instructions are not silently treated as equivalent. Repeating recovery should not repeat valid inference. Files in candidates alone do not prove delivery: verify the receipt and physical reader paths. Legacy strict publication keeps its ownership fingerprint/no-op, journal and `--recover complete|rollback` mechanisms; explicit recovery is not dispatched into fresh draft authorship.

Default draft delivery is local inspection, not authoritative publication to original external `docs/`. Historical accepted publication remains a separate, guarded path with source/document checks and per-file atomicity, not a transaction across filesystems. Do not publish unreviewed/rejected content by relabeling it accepted. Artifact locations and checkpoint resumption are documented in [operations](../operations/runtime-and-recovery.md).

<!-- reading-section: local-documentation-command-7 -->
## Optional research and quality work

The 2026-12-07 runtime record demonstrates a real one-chapter isolated plan: bilingual files were delivered while review ran, then preserved after a bounded review timeout, and Ollama stopped. This is not a fresh full-project UI/catalog run or factual-quality certification. Earlier source-summary trials failed `invalid prose`; their responses remain evidence. This documentation consolidation performs no inference or training.

Source analyzers, prompts, skills, Harness refinement and accumulated evidence are operational engineering, not neural weight training. Optional research/retrieval utilities, authoring examples and fine-tuning preparation do not prove an integrated vector/RAG service or trained adapter. Preserve the [future roadmap](../architecture/future-direction.md) and require separate authorization for new campaigns.

Source register: [Command](../../../../backend/lib/documentation/command.rb) (`run`, `ensure_ai_runtime`, `call_model`), [DraftGeneration](../../../../backend/lib/documentation/draft_generation.rb) (`process_draft`, `draft_persist`, `draft_deliver`, `evaluate_draft_project`, `resumed_draft_candidate`), [ProjectAuthoring](../../../../backend/lib/documentation/project_authoring.rb) (`generate_project`), [FirstGeneration](../../../../backend/lib/documentation/first_generation.rb) (`first_generation_review`), [AgentInitialization](../../../../backend/lib/documentation/agent_initialization.rb) and [CatalogManagement](../../../../backend/lib/documentation/catalog_management.rb).
