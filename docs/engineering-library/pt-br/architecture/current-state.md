# Engineering Library: arquitetura atual

[Índice de arquitetura](index.md) · [Implementação detalhada](current-implementation.md)

<!-- reading-section: current-state-1 -->
## Estrutura documental

Referência atual: 2026-12-07, código `e4289cd7`; a revisão de 26/11/2026 permanece histórica. Engineering Library é um projeto independente de código aberto sob a licença MIT (SPDX: `MIT`). Afirmações históricas de scaffold ou anteriores ao Ollama não descrevem a implementação atual.

| Conteúdo | Caminho relativo ao checkout |
| --- | --- |
| Capítulos ingleses | `docs/<slug>/en/` |
| Capítulos em português brasileiro | `docs/<slug>/pt-br/` |
| Imagens comuns / localizadas | `docs/<slug>/img/`, diretórios `img/` por idioma, ícones registrados em `agent/recovery/icon-assets/` |
| Catálogo aprovado de referências de código | `docs/<slug>/en/links/` |
| Metadados de cadastro | `docs/.catalog.json` e bios localizadas |
| Operação/recuperação privada | `backend/storage/makedocs/` |

O idioma de API `pt-BR` corresponde ao diretório `pt-br`. PostgreSQL armazena metadados/anotações compartilhadas; Markdown contém os capítulos. Rails e Next usam `/docs` no Compose, atualmente gravável nos dois serviços. Identidades de anotações são lógicas, não páginas físicas.

<!-- reading-section: current-state-2 -->
## Base implementada

Next.js fornece catálogo, paginação física, capítulos, busca, diagramas e referências aprovadas de código. Rails fornece metadados paginados, notas/destaques/marcadores compartilhados e gerenciamento protegido em desenvolvimento. PostgreSQL persiste esses registros. Não existem contas pessoais nem conjuntos privados de anotações por usuário.

Implementados: cadastro/relocação explícitos, remoção protegida, Ollama sob demanda, contexto inicializado, candidatos bilíngues progressivos e entrega oficial local antes da avaliação consultiva. UI/CLI normais compartilham `Documentation::Command`; publicação externa aceita permanece separada. Metadados persistidos das bios fornecem descrições e referências locais de ícones sem inferência. `/up` lê catálogo/bios e informa disponibilidade do host separadamente; AI parada não torna a leitura normal indisponível. Não certifica restauração nem qualidade semântica.

<!-- reading-section: current-state-3 -->
## Evidências e limites abertos

MakeDocs está operacional; cobertura, redação factual e tradução ainda têm limitações e exigem revisão. Não implica aceitação integral do livro, endurecimento de produção, RAG universal ou fine-tuning neural concluído. Esta revisão analisa código e não reexecuta geração ou treinamento.

Consulte [arquitetura detalhada](current-implementation.md), [desenvolvimento](../guides/application-development.md), [pipeline MakeDocs](../training/local-documentation-command.md), [recuperação](../operations/runtime-and-recovery.md), [decisões](decisions.md) e [FAQ](../faq/application-and-catalog.md). Auditorias datadas permanecem em [operações](../operations/index.md).

<!-- reading-section: shared-annotation-migration -->
## Migração de anotações compartilhadas

Registro histórico preservado da revisão anterior; as contagens não são nova medição do banco.


Em 20/10/2026, o banco local manteve 60 notas, 60 destaques e 12 marcações durante a migração em duas fases. IDs, corpos, trechos e chaves estrangeiras são preservados. Em conflitos de chave de seed, o menor ID mantém a chave canônica; os seguintes recebem o prefixo determinístico `__legacy_demo__<id>:`. Continuam identificados para limpeza, sem mesclar notas distintas. A migração é irreversível porque a propriedade removida não pode ser reconstruída. Faça backup restrito antes de aplicá-la. Notas sem destaque mantêm âncoras independentes; listas combinadas usam chaves estrangeiras explícitas, sem inferir vínculos por texto idêntico.
