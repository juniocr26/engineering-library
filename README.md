# Engineering Library

> Independent open-source platform for project-oriented technical documentation and engineering knowledge. Engineering Library software and its own documentation are available under the MIT License (SPDX: `MIT`).

[English documentation](docs/engineering-library/en/index.md) · [Português brasileiro](README.pt-BR.md)

## Current implementation

Engineering Library combines a bilingual Markdown book reader, project catalog, shared PostgreSQL annotations and local Ollama documentation drafting. Next.js reads chapter files and calls Rails for catalog metadata, notes, highlights, bookmarks and guarded development management. A supervised POSIX host adapter resolves registered relative source references, coordinates on-demand AI ownership and guards separately authorized external publication.

MakeDocs is operational. Its default project workflow progressively persists and delivers bilingual biography/technical chapters before advisory evaluation. Rejection or timeout does not remove delivered Markdown; human review and external publication remain separate. The bounded source-summary path is explicit legacy/research scope. Desired quality, complete-project acceptance and neural fine-tuning are not established by successful delivery. A future quality campaign is separate from normal operation.

## Installation and lifecycle

Use Docker with Compose and host Python 3.10+ in a POSIX environment. Application Node.js, Ruby, Rails and database clients run inside containers. On Windows use WSL2 with Docker integration; native PowerShell cannot run the current adapter. Run from this checkout root:

```sh
# Preserves existing .env; generates private credentials only if absent.
# Starts the required host supervisor and the existing Compose services.
python3 -B tools/init_dev_env.py up -d --build --wait --wait-timeout 600
# Frontend: http://127.0.0.1:3199
# Backend health: http://127.0.0.1:3198/up
python3 -B tools/init_dev_env.py status
python3 -B tools/init_dev_env.py stop
python3 -B tools/init_dev_env.py up -d
python3 -B tools/init_dev_env.py restart
python3 -B tools/init_dev_env.py down
```

Startup runs Rails database preparation and catalog synchronization. Review migrations before upgrades. Plain Compose does not bootstrap the host supervisor. Shutdown preserves `.dockerized-postgres/`, `ollama/`, agent resources and private MakeDocs recovery state; do not use prune, resets or manual state deletion as routine cleanup. Existing database initialization credentials are not rotated by editing `.env`.

The public Compose project is `engineering-library-opensource`, with network `engineering-library-opensource_default` and application images `engineering-library-opensource-backend:local` and `engineering-library-opensource-frontend:local`. Persistent binds resolve from this checkout: `docs/`, `.dockerized-postgres/`, `agent/` and `ollama/`. Use this installation’s local configuration; review `COMPOSE_PROJECT_NAME`, command-line `-p`, `COMPOSE_FILE` and generated mounts before mutation. See the development guide for precedence and storage boundaries.

The default stack is frontend, backend and PostgreSQL 18. Pinned Ollama is on demand under profile `ai` with restart disabled; MakeDocs starts it, verifies API/model identity and releases it after AI work. Pending human review does not keep it running. Default host ports 3199/3198/5599 bind to loopback; Ollama has no published host port. `/up` checks catalog/bio access and reports host availability separately; stopped Ollama or an absent heartbeat alone does not make reading unhealthy. Health does not establish semantic quality or full database/model readiness. Notes and annotations are installation-wide; there are no personal accounts.

Text-chat inference sizes its context from the complete UTF-8 prompt, output budget and framing margin, with a 4096-token floor and 2048-token steps, up to the existing `DOCS_CONTEXT_TOKENS` ceiling (default 16384). Larger or non-text requests retain their configured window; the adapter does not trim message content. This reduces runtime allocation rather than image size or global Docker capacity. Inspect capacity with `docker info --format '{{.MemTotal}}'`. The tested reference had 8,321,515,520 bytes (7.75 GiB) of Docker memory; this is not a universal default or proven minimum. The existing `llama3.2:3b` default is retained; evaluated alternatives remain preserved with their own recovery locks.

## Project lifecycle

Register a relative reference such as `../example-project` in the frontend. It resolves from this library checkout on the host. Registration validates source identity and initializes metadata without inference; repeated equivalent registration is idempotent. Verified relocation requires matching identity, an absent previous source and no ambiguity. Removal preserves original source/manual documentation and archives eligible library content for recovery/re-registration.

Expected sequence: register → generate → update → remove registration → register again → generate again. An absent original `docs/` is supported; default delivery is local, while separately authorized publication creates original directories. Removal does not start Ollama and preserves shared icons/models/agent history. UI and default CLI use `Documentation::Command`. Generation is mutating: only run it for a specifically authorized registered project, for example `docker compose exec -T backend make docs DOCS_ARGS='--project example-project'`. Pending delivery, ownership conflicts and recovery journals must be resolved through the documented flow, not deleted.

## Technical documentation

- [Architecture, integration and source map](docs/engineering-library/en/architecture/current-implementation.md)
- [Architecture decisions and current limits](docs/engineering-library/en/architecture/decisions.md)
- [Development, Docker and operational commands](docs/engineering-library/en/guides/application-development.md)
- [Host filesystem, publication and recovery](docs/engineering-library/en/operations/runtime-and-recovery.md)
- [Environment variables and configuration](docs/engineering-library/en/env/index.md)
- [MakeDocs, agent resources and evaluation](docs/engineering-library/en/training/local-documentation-command.md)
- [Technical FAQ](docs/engineering-library/en/faq/index.md)
- [Reader and approved source references](docs/engineering-library/en/guides/book-frontend.md)

Earlier implementation consolidation: 2026-12-07, source baseline `e4289cd7`; the earlier `246f58be` review remains historical. Dated audits and validation reports remain historical evidence. This documentation consolidation did not execute generation, training, database preparation or a new lifecycle acceptance test. The public identity, licensing and infrastructure instructions were reviewed at source revision `a3f2fdfb9632eb2043560d5062d1905140252880`. Existing agent/recovery artifacts remain unchanged; this documentation task ran no containers, generation or training.

## License and distribution boundaries

Engineering Library software and its own documentation are licensed under the [MIT License](LICENSE). SPDX license identifier: `MIT`. Copyright (c) 2026 Júnio César Rosa. Retain the copyright and permission notice when redistributing copies or substantial portions; the full license states the warranty disclaimer.

Dependencies, models, tokenizers, datasets, adapters, external documentation, source examples, images, icons and fonts retain their respective licenses, copyright notices and attribution requirements. The project license does not automatically relicense them. The bundled Great Vibes font retains SIL OFL 1.1; upstream skills retain their separate MIT copyright notice. Model terms must be checked per artifact, including the preserved Qwen research notice and Llama license material.

The current catalog contains only Engineering Library. Historical documentation inventories still refer to other projects, and identifying source/research material remains in `agent/`; their publication review is pending. Their presence does not make them approved for public redistribution. No private installation, private database or shared runtime directory is required by the application; selective agent-artifact reuse requires separate compatibility, integrity, confidentiality and redistribution review. No automatic synchronization is implemented by this documentation update.


## Recovering this distribution’s artifacts

Models are preserved as `v1.0.0` Release assets in this same GitHub repository, using their existing parts of at most 40,000,000 bytes. `agent/recovery/publication-assets.json` records URLs, local paths, sizes and SHA-256. Download each asset to its recorded path and verify its size/hash before running the existing `python3 -B agent/recovery/bootstrap.py prepare` mechanism. Do not overwrite an existing model store; for another model use its lock and bundle with `agent/recovery/bundle.py restore`. This is offline recovery, without inference or training.

Built with Llama. Models retain their separate licenses; project MIT does not relicense them. Qwen2.5-Coder 3B is separately licensed research/non-commercial evaluation material under the Qwen Research License, with the complete agreement and NOTICE retained; commercial use requires separate permission. Other model conditions are recorded in the catalog and original license blobs. Preservation and integrity do not establish quality, inference availability or completed training.
