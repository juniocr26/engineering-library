# Engineering Library

> Independent open-source platform for technical documentation and engineering knowledge, available under the MIT License (SPDX: `MIT`).

[Project index](index.md) · [Português brasileiro](../pt-br/README.md) · [Repository overview](../../../README.md)

The application provides a Rails/PostgreSQL catalog and shared annotations, a Next.js bilingual book reader and local Ollama draft generation. Markdown owns chapter bodies; database records own metadata and shared notes/highlights/bookmarks. The host adapter handles registered source acquisition, on-demand AI ownership and separately authorized publication to original project documentation. Default MakeDocs delivers bilingual local Markdown before advisory evaluation. Normal reading, bios/icons and removal do not require Ollama.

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

<!-- reading-section: README-license -->
## License and distribution boundaries

Engineering Library software and its own documentation are licensed under the [MIT License](../../../LICENSE). SPDX license identifier: `MIT`. Copyright (c) 2026 Júnio César Rosa. Retain the copyright and permission notice when redistributing copies or substantial portions; the full license states the warranty disclaimer.

Dependencies, models, tokenizers, datasets, adapters, external documentation, source examples, images, icons and fonts retain their respective licenses, copyright notices and attribution requirements. The project license does not automatically relicense them. The bundled Great Vibes font retains SIL OFL 1.1; upstream skills retain their separate MIT copyright notice. Model terms must be checked per artifact, including the preserved Qwen research notice and Llama license material.

The current catalog contains only Engineering Library. Historical documentation inventories still refer to other projects, and identifying source/research material remains in `agent/`; their publication review is pending. Their presence does not make them approved for public redistribution. No private installation, private database or shared runtime directory is required by the application; selective agent-artifact reuse requires separate compatibility, integrity, confidentiality and redistribution review. No automatic synchronization is implemented by this documentation update.
