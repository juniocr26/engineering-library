# Future direction and open design questions

[Architecture index](index.md) · [Current implementation](current-implementation.md)

<!-- reading-section: future-direction-1 -->
## Implemented baseline

Catalog, bilingual reader, search, shared annotations, local Ollama drafting, host filesystem access, explicit lifecycle management and recoverable publication already exist. Earlier proposals to introduce local inference are historical. The default project generator now persists/locally delivers bilingual biography and planned technical chapters before advisory review; bounded source-summary generation remains a legacy explicit path. Neither route establishes a fully reviewed engineering book. On-demand AI and persisted biography/icon metadata are implemented, not future infrastructure proposals.

<!-- reading-section: future-direction-2 -->
## Quality and evaluation

The next quality campaign should be scoped separately by the owner. Current evidence/schema/ownership checks do not establish semantic truth, equivalent translation, useful coverage or final editorial quality. Any proposed prompt, skill, dataset, model or fine-tuning change needs its own evidence and authorization. Existing research, checkpoints and learning artifacts must be preserved; no completed neural fine-tuning is claimed here.

A validated per-finding human-feedback ledger, measured evaluator reliability and curated training eligibility remain incomplete. `training_eligible: false` candidates do not become Golden Dataset records by approval alone. The current runtime task allowlist is contextualization of selected resources, not evidence of a deployed embedding/vector-search service. No locally trained LoRA/adapter or modified neural checkpoint is established; prepared examples/artifacts are not executed training. The 2026-12-07 isolated chapter verification does not establish a fresh full-project catalog/UI run, native Windows/Linux-host validation or a new successful factual correction.

<!-- reading-section: future-direction-3 -->
## Access and portability

The installation has shared annotations and local development management, not a public identity system. A production access policy, external exposure and user-specific ownership would need explicit design. Native Windows adapter support is not implemented; the documented Windows execution environment is WSL2. Broader source coverage, retrieval integration and performance guarantees remain questions to validate, not current acceptance claims.

See [decisions and tradeoffs](decisions.md) and [MakeDocs limitations](../training/local-documentation-command.md). Retain dated reports as historical evidence instead of silently reclassifying their results as current verification.
