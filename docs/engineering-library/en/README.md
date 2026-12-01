# Engineering Library

> Engineering Library is intended to become an open-source project. The current root `LICENSE` is a restrictive proprietary notice, itself marked as a reviewable, legally unvalidated draft; this repository is not yet licensed for open-source use, modification or redistribution.

[Project index](index.md) · [Português brasileiro](../pt-br/README.md) · [Repository overview](../../../README.md)

The application provides a Rails/PostgreSQL catalog and shared annotations, a Next.js bilingual book reader and local Ollama draft generation. Markdown owns chapter bodies; database records own metadata and shared notes/highlights/bookmarks. The host adapter handles registered source acquisition and verified publication to original project documentation.

The project owner's approval of an open-source license and review of third-party rights are still required. Do not interpret the project's intended direction as a license grant. See the [repository overview](../../../README.md) for current contribution and redistribution boundaries.

<!-- reading-section: README-1 -->
## Reading order

1. [Current architecture and source map](architecture/current-implementation.md)
2. [Development and Docker](guides/application-development.md)
3. [Configuration](env/index.md)
4. [MakeDocs and evaluation](training/local-documentation-command.md)
5. [Runtime and recovery](operations/runtime-and-recovery.md)
6. [Decisions and limits](architecture/decisions.md)
7. [Technical FAQ](faq/index.md)

MakeDocs is operational but generated content remains a draft. Desired factual/translation quality and completed neural fine-tuning are not established. Startup requires POSIX host Python and Docker Compose; use the managed commands in the development guide. Dated reports remain evidence of their original review scope, not current full acceptance.

[Project bio](bio.md)
