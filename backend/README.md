# Engineering Library API

Engineering Library is independent open-source software under MIT; third-party components retain their own licenses. / Engineering Library é software independente de código aberto sob MIT; componentes de terceiros mantêm suas próprias licenças.

## English

Rails provides paginated catalog metadata, shared PostgreSQL notes/highlights/bookmarks and guarded development-only catalog/MakeDocs operations. Markdown remains the chapter-body source. `GET /up` reads catalog/bios and reports host availability separately. Stopped Ollama or absent host heartbeat alone does not make normal reading unhealthy; health does not certify restoration, model identity or generation quality.

Use the repository-root managed launcher: `python3 -B tools/init_dev_env.py up -d --build --wait --wait-timeout 600`. Application Ruby/Bundler/Rails stay inside Docker; the supervisor/adapter requires POSIX host Python. Startup runs `db:prepare catalog:sync`. The default CLI/frontend reuse `Documentation::Command` for progressive bilingual local delivery before advisory evaluation. External publication remains separately guarded. Host-managed Ollama starts on demand, checks readiness/model identity, spans evaluation/corrections and stops when idle. Human review stays independent; no completed neural fine-tuning is claimed.

See [architecture](../docs/engineering-library/en/architecture/current-implementation.md), [development](../docs/engineering-library/en/guides/application-development.md), [MakeDocs](../docs/engineering-library/en/training/local-documentation-command.md) and [recovery](../docs/engineering-library/en/operations/runtime-and-recovery.md).

## Português brasileiro

Rails fornece metadados paginados do catálogo, notas/destaques/marcadores PostgreSQL compartilhados e operações protegidas de catálogo/MakeDocs em desenvolvimento. Markdown continua fonte dos capítulos. `GET /up` lê catálogo/bios e informa disponibilidade do host separadamente. Ollama parado ou heartbeat ausente não tornam a leitura normal indisponível por si só; health não certifica restauração, identidade do modelo ou qualidade da geração.

Use o launcher na raiz: `python3 -B tools/init_dev_env.py up -d --build --wait --wait-timeout 600`. Ruby/Bundler/Rails executam no Docker; supervisor/adapter exigem Python POSIX no host. O startup executa `db:prepare catalog:sync`. CLI padrão/frontend reutilizam `Documentation::Command` para entrega bilíngue local progressiva antes da avaliação consultiva. Publicação externa mantém proteção separada. Ollama gerenciado pelo host inicia sob demanda, verifica readiness/identidade, permanece durante avaliação/correções e para quando ocioso. Parecer humano é independente; não se afirma fine-tuning neural concluído.

Consulte [arquitetura](../docs/engineering-library/pt-br/architecture/current-implementation.md), [desenvolvimento](../docs/engineering-library/pt-br/guides/application-development.md), [MakeDocs](../docs/engineering-library/pt-br/training/local-documentation-command.md) e [recuperação](../docs/engineering-library/pt-br/operations/runtime-and-recovery.md).
