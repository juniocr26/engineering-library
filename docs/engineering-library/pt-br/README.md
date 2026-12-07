# Engineering Library

> Plataforma independente de código aberto para documentação técnica e conhecimento de engenharia, disponível sob a licença MIT (SPDX: `MIT`).

[Índice do projeto](index.md) · [English](../en/README.md) · [Visão do repositório](../../../README.pt-BR.md)

A aplicação fornece catálogo Rails/PostgreSQL e anotações compartilhadas, leitor bilíngue Next.js e rascunhos Ollama locais. Markdown contém os capítulos; o banco contém metadados e notas/destaques/marcadores compartilhados. O adaptador adquire código cadastrado, coordena AI sob demanda e verifica publicação separadamente autorizada na documentação original. MakeDocs padrão entrega Markdown bilíngue local antes da avaliação consultiva. Leitura normal, bios/ícones e remoção não exigem Ollama.

<!-- reading-section: README-1 -->
## Ordem de leitura

1. [Arquitetura e mapa de código](architecture/current-implementation.md)
2. [Desenvolvimento e Docker](guides/application-development.md)
3. [Configuração](env/index.md)
4. [MakeDocs e avaliação](training/local-documentation-command.md)
5. [Operação e recuperação](operations/runtime-and-recovery.md)
6. [Decisões e limites](architecture/decisions.md)
7. [FAQ técnica](faq/index.md)

MakeDocs está operacional, mas o conteúdo continua como rascunho. Não se estabelece qualidade factual/de tradução desejada nem fine-tuning neural concluído. Startup exige Python POSIX no host e Docker Compose; use os comandos gerenciados do guia. Relatórios datados conservam o escopo original, sem equivaler à aceitação integral atual.

[Bio do projeto](bio.md)

<!-- reading-section: README-license -->
## Licença e limites de distribuição

O software Engineering Library e sua documentação própria estão sob a [licença MIT](../../../LICENSE). Identificador SPDX: `MIT`. Copyright (c) 2026 Júnio César Rosa. Preserve os avisos de copyright e permissão ao redistribuir cópias ou partes substanciais; o texto integral estabelece a exclusão de garantias.

Dependências, modelos, tokenizers, datasets, adaptadores, documentação externa, exemplos de código, imagens, ícones e fontes mantêm suas respectivas licenças, avisos de copyright e exigências de atribuição. A licença do projeto não os relicencia automaticamente. A fonte Great Vibes distribuída mantém SIL OFL 1.1; as skills de origem mantêm seu aviso MIT e copyright próprios. Os termos dos modelos precisam ser verificados por artefato, incluindo o aviso de pesquisa Qwen e o material de licença Llama preservados.

O catálogo atual contém somente Engineering Library. Inventários documentais históricos ainda citam outros projetos, e material identificador de fontes/pesquisa permanece em `agent/`; sua revisão de publicação está pendente. Sua presença não comprova aprovação para redistribuição pública. A aplicação não exige instalação privada, banco privado ou diretório de runtime compartilhado; reutilização seletiva de artefatos do agente exige revisão separada de compatibilidade, integridade, confidencialidade e redistribuição. Esta atualização documental não implementa sincronização automática.
