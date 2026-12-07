# Comando local de documentação: geração, avaliação e publicação

[Índice de treinamento](index.md) · [Arquitetura atual](../architecture/current-implementation.md) · [English](../../en/training/local-documentation-command.md)

<!-- reading-section: local-documentation-command-1 -->
## Estado operacional e escopo

Consolidação pelo código: 2026-12-07, revisão `e4289cd7`. MakeDocs entrega Markdown estruturado em inglês/português brasileiro antes da avaliação consultiva. Entrega não equivale a aprovação factual nem a autorização para publicar no repositório de origem externo. O fluxo de projeto inclui biografia, arquitetura, componentes e FAQ técnica, com guia de uso quando sustentado pelas fontes; plano e contexto selecionado não comprovam cobertura integral do repositório.

O contrato anterior de `guides/generated-source-summary.md` limitado permanece como caminho explícito de resumo/pesquisa. Descrições históricas desse resultado como gerador padrão de projeto, ou da aprovação do avaliador como pré-requisito para existir Markdown de projeto, ficam superadas aqui. Esta consolidação não executou treinamento neural nem inferência.

<!-- reading-section: local-documentation-command-2 -->
## Um gerador normal, duas entradas

O cadastro valida uma fonte autorizada e inicializa metadados de catálogo/bio sem inferência. A ação existente de geração/atualização chama `CatalogManagement#generate`, que inicia `Documentation::Command` com `DOCS_REQUIRE_PROJECT_DOCUMENTATION=1`. O padrão de `backend/Makefile` também seleciona esse contrato de projeto. `process` encaminha para `process_draft`; `generate_project` seleciona `generate_draft_project` antes dos ramos históricos de autoria estrita. O nome `strict` no default da variável, isoladamente, não devolve ao fluxo padrão de projeto o bloqueio por avaliação.

```sh
# Mutates the selected registered project's documentation; authorize it first.
docker compose exec -T backend make docs DOCS_ARGS='--project example-project'
```

Use primeiro o startup gerenciado da aplicação; não é necessário iniciar Ollama manualmente. `example-project` representa cadastro existente, não instrução para descobrir vizinhos. `DOCS_WORKFLOW=project` seleciona o fluxo separado de plano explícito `ProjectCommand`/`SectionCommand`; não confunda essa opção CLI com o contrato normal de documentação de projeto. Consulte [runtime e recuperação](../operations/runtime-and-recovery.md).

<!-- reading-section: local-documentation-command-3 -->
## Preparação de código e contexto

O adaptador de host verifica referência relativa/identidade Git e prepara bytes permitidos sem executar o código analisado. Limites de aquisição e de seleção para inferência são distintos. A análise de projeto usa `project_evidence`, `project_structure.py`, analisadores nativos/de código e cartões com caminhos, símbolos, linhas e hashes. A introdução do README pode ser selecionada como contexto não confiável, não como verdade técnica aprovada. Arquivos omitidos e snapshots selecionados compõem a proveniência; evidência limitada não é auditoria integral do sistema.

`AgentInitialization#initialize_agent` lê `agent/init/config/runtime.json`, `agent/harness/responsibilities.json`, regras operacionais, lista de referências dos padrões e `agent/knowledge/indexes/runtime.json`. Verifica existência, UTF-8 e seções obrigatórias dos dois padrões documentais, registra hashes e seleciona a projeção inglesa de `standard-writing`, `standard-bilingual`, `standard-traceability`, `standard-biography-metadata` e `standard-image-formats`. `initialized_request` prefixa esse contexto à requisição efetiva. O teto do contexto obrigatório é 12.288 bytes.

`runtime_skill_context('generation')` seleciona entradas elegíveis verificadas por hash de `skills/evidence/SKILL.md` e `skills/authoring/project.md`. O índice também declara `skills/review/SKILL.md` para avaliação; o revisor atual lê esse arquivo por `project_verification_context`, sem chamar o seletor de avaliação. Esses caminhos são relativos a `agent/`. `first_generation_review` lê/audita separadamente `research/final-intensive-20261121/documentation-done-v3.json`; essa auditoria não injeta a política completa nem comprova cada portão declarado. Os critérios do prompt estão definidos na implementação da revisão. Corpus de pesquisa, respostas de avaliação e diretórios de fine-tuning não são injetados recursivamente. A presença de um arquivo não comprova consumo. Campos de Harness/config são metadados descritivos de roteamento, não orquestração independente: o código executável prevalece sobre indicações antigas de deadline global do rascunho ou saída somente em candidates.

Recursos autoritativos, sem criar padrões concorrentes. Seleção runtime não concede nova aprovação do proprietário ao padrão inteiro; seu estado editorial preservado e as seções explicitamente aprovadas continuam distintos:

| Recurso | Responsabilidade efetiva |
| --- | --- |
| [Padrão documental](documentation-standard.md) e seu par EN | Redação, bilinguismo/rastreabilidade; template de biografia e política de imagens nos marcadores acima |
| [Instruções operacionais](../../../../agent/init/rules/operational.md), `agent/instructions.en.md`, `agent/instructions.pt-BR.md` | Instruções mantidas; a configuração runtime carrega explicitamente a regra operacional, não toda instrução automaticamente |
| [Skill de autoria de projeto](../../../../agent/skills/authoring/project.md) | Contexto de geração selecionado por tarefa; não pesos neurais modificados |
| [Harness](../../../../agent/harness/responsibilities.json) | Mapa de responsabilidades e declaração da política de imagens verificada na inicialização |
| [Índice runtime de conhecimento](../../../../agent/knowledge/indexes/runtime.json) | Allowlist por tarefa/hash; exclui contexto de pesquisa, avaliações, quarentena e fine-tuning |

<!-- reading-section: local-documentation-command-4 -->
## Recursos aprovados e inferência local

O default configurado continua `llama3.2:3b` em `http://ollama:11434`. `Command#ensure_ai_runtime` adquire o serviço gerenciado pelo host; readiness antecede inferência. `verify_model_identity` verifica identidade aprovada de recuperação, hashes das skills obrigatórias e digest do modelo instalado. Não há download automático, troca de modelo ou fallback de nuvem.

As requisições usam JSON bilíngue estruturado com `temperature: 0`, `seed: 42` e contexto existente de 16.384 tokens. `generate_draft_project` solicita arrays de prosa por idioma, une os parágrafos originais deterministicamente e registra a resposta autêntica. O timeout máximo de transporte é 1.800 segundos por requisição; `process_draft` limpa o deadline global de geração do rascunho. O caminho legado de fatos Python automáticos tem limites próprios. `keep_alive: 0` libera o runner do modelo; somente ownership do lifecycle controla a parada do container. Seed não garante prosa idêntica entre ambientes.

Para chat textual elegível, `fit_model_context` estima conservadoramente bytes UTF-8 do prompt completo e orçamento de saída/formatação, com piso 4096 e passos 2048 até o teto configurado. Outros formatos mantêm a janela configurada. Não recorta conteúdo nem garante contagem por tokenizer/cobertura semântica; consulte a visão geral preservada do repositório para observações datadas de recursos.

<!-- reading-section: local-documentation-command-5 -->
## Portões de avaliação

```mermaid
flowchart TD
  Source[Fonte autorizada e contexto inicializado] --> Plan[Plano bilíngue sustentado pelas fontes]
  Plan --> Generate[Modelo local gera uma unidade]
  Generate --> Persist[Candidatos atômicos e recibo]
  Persist --> Deliver[Entrega local e navegação]
  Deliver --> More{Restam unidades planejadas?}
  More -->|Sim| Generate
  More -->|Não| Review[Avaliar prosa original persistida]
  Review -->|Afirmações rejeitadas| Correction[Alternativas limitadas e reavaliação]
  Review -->|Aprovado ou inconclusivo| Human
  Correction --> Human[Revisão humana independente]
  Deliver --> Reader[Leitor existente pode inspecionar Markdown]
```

`draft_persist` salva cada unidade bilíngue concluída; `draft_deliver` copia o conteúdo verificado para `docs/<slug>/{en,pt-br}/`. Navegação e montagem do README são determinísticas. Versões anteriores e recibos preservam bytes prévios; entrega repetida verifica hashes e recusa edições conflitantes. Capítulos concluídos sobrevivem a falhas posteriores. Permanecem as proteções de caminho, symlink, credenciais, integridade e propriedade; rejeição consultiva não autoriza contorná-las. A projeção da biografia está na [implementação atual](../architecture/current-implementation.md).

Somente após geração/persistência/entrega local completas, `evaluate_draft_project` avalia candidatos completos persistidos e verificados por hash, incluindo a prosa da biografia em vez do resumo do catálogo. `first_generation_review(advisory: true)` retorna `APPROVED`, `REJECTED` ou `INCONCLUSIVE`. Achados preservam afirmação literal, parágrafo, idioma, caminho/linha/símbolo/snapshot da fonte, fato comparado e razão. Avaliações inválidas/incompletas, timeouts e indisponibilidade tornam-se evidências operacionais inconclusivas; não apagam Markdown entregue. Sinais lexicais/mecânicos ou de similaridade não são verdade factual, e cobertura estrutural de capítulos não é aprovação semântica.

`draft_refine_chapter` cria alternativas somente para afirmações literais rejeitadas. `DOCS_CORRECTION_ATTEMPTS` aceita `0..2`, default `2` por unidade rejeitada. Instruções, avaliação original, resposta do modelo, candidato revisado e reavaliação independente são preservados. Saída igual/repetida, evidência ausente, discordância, avaliação inconclusiva ou novas contradições limitam/encerram a correção. Aprovar outra frase não aprova a substituição. Alternativas não sobrescrevem a versão original de revisão nem são publicadas automaticamente.

Avaliação independente significa etapa separada de revisão do conteúdo persistido, não outro provedor/modelo: gerador e avaliador compartilham atualmente o modelo configurado. `tools/documentation_similarity.py` e `tools/documentation_quality.py` são utilitários separados, não condições de aprovação em `draft_persist`. Similaridade pode sinalizar diferenças lexicais, sem comprovar verdade factual, tradução equivalente ou acurácia do avaliador.

A revisão humana permanece independente. Aprovação automática, rejeição, correção ou similaridade não implicam aprovação do proprietário. Um ledger validado de decisões humanas por achado e métricas de confiabilidade continuam lacunas: o avaliador atual informa ausência de amostras humanas de referência validadas, sem precisão/recall/concordância estabelecidas. Feedback existente vinculado à fonte e registros históricos são evidência, não decisões humanas inventadas. Candidatos e correções automáticas permanecem `training_eligible: false`. Falsas aprovações/rejeições exigem achado humano validado pela fonte, retido com conteúdo/decisão original, correção e revisão; o pipeline atual não os transforma automaticamente em casos de aprendizado validados.

<!-- reading-section: local-documentation-command-6 -->
## Propriedade, no-op e recuperação

Geração (`NOT_STARTED`, `RUNNING`, `GENERATED`, `PARTIAL`, `FAILED`), persistência (`NOT_STARTED`, `PARTIALLY_PERSISTED`, `PERSISTED`, `FAILED`), avaliação automática (`NOT_STARTED`, `RUNNING`, `APPROVED`, `REJECTED`, `INCONCLUSIVE`), revisão humana (`PENDING`, `APPROVED`, `REJECTED`) e prontidão de publicação (`NOT_READY`, `READY`, `PUBLISHED`) têm significados separados nos registros existentes, não novos estados de banco. Rascunhos padrão registram publicação `NOT_ATTEMPTED`. Entrega local também tem recibo/estado próprio. `CatalogManagement#status` projeta campos atuais de `draft-status.json` validado sem reescrever o desfecho histórico do job. Operação externa concluída não significa aprovação factual ou humana.

`DOCS_DRAFT_RESUME=<run>` reutiliza respostas autênticas concluídas somente quando projeto, checksum da fonte, modelo selecionado e hash do contexto obrigatório coincidem. A recuperação verifica hashes de resposta/corpo/prosa e ancestralidade limitada; instruções alteradas não são silenciosamente equivalentes. Repetir recuperação não deve repetir inferência válida. Arquivos somente em candidates não comprovam entrega: confira recibo e caminhos físicos do leitor. A publicação estrita legada mantém fingerprint/no-op de propriedade, journal e `--recover complete|rollback`; recuperação explícita não inicia autoria nova de rascunho.

A entrega padrão de rascunhos é inspeção local, não publicação autoritativa no `docs/` externo original. A publicação histórica de conteúdo aceito permanece caminho separado e protegido por verificações de fonte/documento e atomicidade por arquivo, não transação entre filesystems. Não publique conteúdo sem revisão/rejeitado apenas mudando seu rótulo para aceito. Locais de artefatos e retomada pelo checkpoint estão em [operações](../operations/runtime-and-recovery.md).

<!-- reading-section: local-documentation-command-7 -->
## Pesquisa opcional e qualidade

O registro runtime de 2026-12-07 demonstra plano isolado real de um capítulo: arquivos bilíngues foram entregues durante a revisão, preservados após timeout limitado e Ollama parou. Isso não é nova execução completa pela UI/catálogo nem certificação de qualidade factual. Ensaios anteriores de resumo falharam `invalid prose`; suas respostas continuam como evidência. Esta consolidação documental não executa inferência ou treinamento.

Analisadores, prompts, skills, aperfeiçoamento do Harness e evidências acumuladas são engenharia operacional, não treinamento de pesos neurais. Utilitários opcionais de pesquisa/recuperação, exemplos de autoria e preparação de fine-tuning não comprovam serviço vetorial/RAG integrado nem adapter treinado. Preserve o [roadmap futuro](../architecture/future-direction.md) e exija autorização separada para novas campanhas.

Registro de fontes: [Command](../../../../backend/lib/documentation/command.rb) (`run`, `ensure_ai_runtime`, `call_model`), [DraftGeneration](../../../../backend/lib/documentation/draft_generation.rb) (`process_draft`, `draft_persist`, `draft_deliver`, `evaluate_draft_project`, `resumed_draft_candidate`), [ProjectAuthoring](../../../../backend/lib/documentation/project_authoring.rb) (`generate_project`), [FirstGeneration](../../../../backend/lib/documentation/first_generation.rb) (`first_generation_review`), [AgentInitialization](../../../../backend/lib/documentation/agent_initialization.rb) e [CatalogManagement](../../../../backend/lib/documentation/catalog_management.rb).
