# Engineering Library: implementação atual

[Índice de arquitetura](index.md) · [Índice do projeto](../index.md)

Consolidado pelo código `e4289cd7` em 2026-12-07; a revisão anterior em `246f58be` permanece histórica. Esta é a referência técnica atual; relatórios de auditoria datados permanecem como evidência histórica. Engineering Library é uma plataforma independente de código aberto para documentação de engenharia, sob a licença MIT (SPDX: `MIT`). Os exemplos usam projetos fictícios e caminhos relativos ao checkout.

<!-- reading-section: current-implementation-1 -->
## Responsabilidades e autoridade dos dados

A aplicação reúne catálogo de projetos, leitor de livros Markdown bilíngues, anotações compartilhadas e elaboração local de documentação. Next.js apresenta catálogo e leitor; Rails expõe APIs de catálogo, anotações e gerenciamento restrito a desenvolvimento; PostgreSQL persiste metadados e anotações. Markdown continua sendo a fonte dos capítulos. Ollama fornece inferência local, enquanto um processo Python supervisionado intermedeia o acesso aos repositórios cadastrados no host.

```mermaid
flowchart LR
  Browser[Navegador local] --> Next[Frontend Next.js]
  Next --> Rails[API Rails]
  Next --> Docs[Markdown da biblioteca]
  Rails --> DB[(PostgreSQL)]
  Rails --> Catalog[Catálogo e bios localizadas]
  Rails --> Caller[Comando de documentação]
  Caller --> Ollama[Ollama local]
  Caller --> Agent[Padrões inicializados, skills e manifesto aprovados]
  Caller --> Exchange[Troca privada de filesystem]
  Host[Adapter supervisionado no host] --> Exchange
  Host -.->|Lifecycle permitido| Ollama
  Host --> Source[Código cadastrado no host]
  Host -->|Somente publicação aceita| Original[Docs do projeto original]
  Caller --> Docs
  Caller --> Candidates[Candidatos completos persistidos]
  Candidates --> Review[Revisão consultiva após entrega local]
```

| Dado | Autoridade | Consequência |
| --- | --- | --- |
| Projetos cadastrados | `docs/.catalog.json` | Cadastro explícito; repositórios vizinhos arbitrários não entram automaticamente. |
| Metadados de apresentação | Arquivos `bio.md` localizados e correspondentes | Rails valida e sincroniza os dados nas linhas do catálogo. |
| Capítulos e navegação | `docs/<slug>/en` e `docs/<slug>/pt-br` | O frontend lê arquivos; PostgreSQL não armazena os corpos dos capítulos. |
| Notas, destaques e marcadores | PostgreSQL | Compartilhados na instalação, por projeto, documento e idioma. |
| Propriedade e recuperação da geração | Estado privado, manifestos e journals do MakeDocs | Saídas geradas não podem sobrescrever livremente arquivos manuais. |
| Aquisição de código | Referência relativa cadastrada, identidade Git e snapshot limitado | O snapshot não é um clone Git nem a árvore de trabalho inteira. |

<!-- reading-section: current-implementation-2 -->
## Integração entre frontend e Rails

O servidor Next consulta o catálogo por `BACKEND_URL`, com timeout de cinco segundos e requisições no-store. Rails pagina cinco projetos por vez, ordenados deterministicamente por nome de exibição e ID estável. Bios localizadas fornecem os dados de apresentação. `Catalog::Sync` valida a entrada antes da transação e usa advisory lock; a identidade estável permite atualizações e entradas ausentes ficam inativas sem excluir anotações compartilhadas.

A descoberta do leitor mapeia o idioma de API `pt-BR` para o diretório `pt-br`. Markdown é descoberto recursivamente dentro da coleção do projeto. Índices apenas navegacionais não duplicam capítulos comuns; o README possui identidade própria no leitor. Slugs de títulos, identificadores de perguntas e marcadores reading-section sustentam a navegação lógica. Páginas físicas dependem da janela e das métricas da fonte; não são identificadores persistentes de documentos.

O leitor suporta tabelas GFM, blocos de código, diagramas Mermaid e referências expansíveis a código aprovado. Essas referências têm catálogo de snapshots e verificações de integridade próprios; cadastrar um repositório no host não expõe arquivos arbitrários no navegador. A busca usa correspondência literal limitada, incluindo snapshots aprovados quando aplicável, com teto de 80 resultados. Não é busca vetorial nem índice full-text PostgreSQL.

Notas e destaques usam localizações lógicas e variantes de localização. Notas ricas têm fluxo de conteúdo e sanitização separado do Markdown dos capítulos; a presença de dependências não autoriza HTML arbitrário. Excluir um destaque pode preservar sua nota por uma relação anulável. Não existem contas pessoais nem propriedade de anotações por navegador: CSRF e a chave local de gerenciamento não criam identidade de usuário.

<!-- reading-section: current-implementation-3 -->
## Acesso ao host e caminhos relativos

O launcher gerenciado inicia um supervisor no host antes dos containers. O supervisor inicia o worker de filesystem somente enquanto o backend está ativo, monitora sua execução e reinicia um worker encerrado. Requisições e respostas atravessam um diretório privado compartilhado por bind mount; não existe endpoint HTTP de acesso arbitrário ao filesystem do host.

Uma referência como `../example-project` resolve a partir da raiz do checkout da Engineering Library no host, independentemente do diretório do shell ou dos caminhos do container. Barras invertidas são normalizadas; caminhos absolutos, unidades de disco, caracteres de controle, symlinks e layouts inseguros de repositório são recusados. Exige-se repositório Git independente. A identidade deriva dos hashes ordenados dos commits raiz, e não da URL remota ou do HEAD atual; identifica linhagem, enquanto hashes de arquivos detectam mudanças de conteúdo. Histórico compartilhado não autoriza escolher silenciosamente entre cópias.

O adapter adquire arquivos de código permitidos e documentação existente em um workspace privado, com limites. Exclui objetos Git, locais relacionados a segredos, dependências, saídas geradas, testes e outros diretórios configurados. O chamador aplica verificações adicionais de código, contexto e credenciais. O modelo recebe evidências selecionadas, não todos os bytes adquiridos. Veja [operação e recuperação](../operations/runtime-and-recovery.md) para layout e verificações da publicação.

<!-- reading-section: current-implementation-4 -->
## Cadastro, relocação e remoção

```mermaid
flowchart TD
  Input[Referência relativa da origem] --> Inspect[Validar caminho e identidade Git]
  Inspect --> Existing{Cadastro existente?}
  Existing -->|Mesma origem| Reuse[Reutilizar identidade estável]
  Existing -->|Nova identidade| Add[Criar cadastro e bios]
  Existing -->|Mesma identidade em novo caminho| Check[Confirmar origem anterior ausente e sem ambiguidade]
  Check --> Relocate[Atualizar referência da origem]
  Add --> Ready[Cadastrado sem inferência]
  Reuse --> Ready
  Relocate --> Ready
  Ready --> Generate[Ação explícita MakeDocs]
  Ready --> Remove[Remoção explícita]
  Remove --> Archive[Arquivar árvore da biblioteca e registrar journal]
  Archive --> Preserve[Preservar código e docs originais]
```

O cadastro inicializa metadados e bios localizadas sem executar inferência. Repetir uma solicitação equivalente reutiliza o cadastro em vez de criar duplicatas. Um request ID hexadecimal de 32 caracteres também protege retries; reutilização conflitante é rejeitada. Identidade estável, referências normalizadas e verificações da origem física tratam aliases equivalentes.

Relocação é verificada: a mesma identidade do repositório deve existir na nova referência relativa e a origem anterior deve estar comprovadamente ausente. Cópia anterior disponível ou identidade ambígua é recusada. Não é renomeação irrestrita nem migração automática entre repositórios distintos. Indisponibilidade temporária de uma origem no host não basta para excluir seu cadastro.

A remoção arquiva a árvore servida do projeto, verifica seu hash, registra a transição em journal e atualiza o catálogo. O código e o `docs/` manual do projeto original são preservados. Recadastrar a mesma combinação elegível de identidade e slug pode restaurar o arquivo e o ID estável. Recuperação de geração ou entrega pendente pode bloquear ações conflitantes. Excluir locks, estados ou arquivos de recuperação manualmente não faz parte do ciclo normal.

Ciclo esperado: cadastrar → gerar → atualizar → remover cadastro → cadastrar novamente → gerar novamente. A primeira geração suporta ausência de `docs/` original; a publicação cria os diretórios necessários. Cadastro bem-sucedido, isoladamente, não prova disponibilidade do modelo nem sucesso de publicação.

<!-- reading-section: current-implementation-5 -->
## Geração e publicação

A ação de geração/atualização do frontend e `make docs` padrão reutilizam `Documentation::Command` com documentação de projeto habilitada. O despacho atual é `process_draft` → `generate_project` → `generate_draft_project`. Análise de código, inicialização explícita e conhecimento selecionado por tarefa precedem autoria bilíngue estruturada. Cada unidade concluída vira candidato e é entregue à biblioteca antes da avaliação consultiva posterior à geração. Biografia, arquitetura, componentes, FAQ e guias aplicáveis são planejados a partir de evidência limitada; isso não garante cobertura integral do sistema.

Arquivos locais `docs/<slug>/{en,pt-br}/` são legíveis independentemente da qualidade automática `APPROVED`, `REJECTED` ou `INCONCLUSIVE`. A operação externa pode ainda avaliar/corrigir enquanto geração está `GENERATED` e entrega local `DELIVERED`. Geração, persistência, avaliação, revisão humana e publicação têm registros independentes. `CatalogManagement#status` concilia campos atuais do recibo sem reescrever decisões históricas. Correção automática cria alternativas, não promoção silenciosa nem substituição do original de revisão.

O contrato histórico de resumo estrito/publicação externa aceita permanece separado. Usa verificações de propriedade/fonte/documento, versões anteriores e journals recuperáveis antes de alterar o `docs/` original. Entrega padrão de rascunho não é publicação externa, e substituição atômica por arquivo não é transação distribuída. Consulte [contrato MakeDocs](../training/local-documentation-command.md) e [recuperação](../operations/runtime-and-recovery.md).

<!-- reading-section: current-implementation-6 -->
## Limites operacionais e técnicos atuais

O startup Compose padrão seleciona frontend, backend e PostgreSQL. Ollama funciona sob demanda no perfil `ai`; pesquisa opcional fica fora do startup normal. `AIRuntime` opera dentro do adaptador de host existente, com operações Docker permitidas, owners vinculados ao processo, verificação de readiness/modelo e cleanup ocioso. A aplicação não recebe socket Docker nem container privilegiado. AI permanece durante geração/revisão/correções, mas pode parar com revisão humana pendente. Consulte [ownership e segurança runtime](../operations/runtime-and-recovery.md).

Mounts de fonte/agente mantêm escopos explícitos; frontend/backend recebem atualmente a biblioteca gravável. `/up` valida acesso a catálogo/bios e informa disponibilidade do host separadamente; Ollama intencionalmente parado ou heartbeat ausente, isoladamente, não tornam a leitura indisponível. Mutações com fontes do host ainda exigem adaptador. Health não comprova disponibilidade do modelo aprovado, backup da fonte, geração completa ou correção factual.

Gerenciamento permanece exclusivo de desenvolvimento, protegido por chave privada, verificações de loopback/origem e corpos limitados, não um sistema público de identidade. O registro de 2026-12-07 verifica o ambiente local macOS/Docker Desktop ARM64 e fluxo isolado real de um capítulo; outros hosts nativos, reinício global do daemon, busca opcional real e nova correção factual continuam sem verificação. Não estão estabelecidos qualidade factual/de tradução desejada, dataset humano de referência validado do avaliador nem fine-tuning neural.

<!-- reading-section: current-implementation-7 -->
## Mapa de código

Caminhos relativos à raiz do repositório; símbolos descrevem a implementação inspecionada, sem congelar números de linha.

| Código | Responsabilidade |
| --- | --- |
| `compose.yaml`, `docker/Dockerfile`, `docker/backend-entrypoint.sh`, `docker/frontend-entrypoint.sh` | Containers, mounts, dependências e startup |
| `tools/init_dev_env.py`, `tools/library_runtime.py`, `tools/host_filesystem.py` | Ciclo gerenciado no host e protocolo de filesystem |
| `backend/lib/documentation/catalog.rb`, `catalog_management.rb`, `host_filesystem.rb`, `command.rb` no mesmo diretório | Identidade, ciclo do catálogo, aquisição e geração |
| `backend/app/services/catalog/sync.rb`, `page.rb`, `files.rb` no mesmo diretório | Validação de metadados, persistência e paginação |
| `backend/app/controllers/runtime_health_controller.rb`, `backend/config/routes.rb` | Health e rotas da API |
| `frontend/lib/catalog.ts`, `documentation.ts`, `markdown.ts`, `reading-order.ts` no mesmo diretório | Acesso do servidor e descoberta do leitor |
| `frontend/lib/source-snapshot.ts`, `source-references.ts`, `source-search.ts` no mesmo diretório | Apresentação e busca em código aprovado |
| `frontend/app/api/catalog-management/[[...operation]]/route.ts` | Proxy local de gerenciamento |
| `tools/ai_runtime.py`, `backend/lib/documentation/draft_generation.rb`, `agent_initialization.rb`, `biography_metadata.rb`, `image_assets.rb` no mesmo diretório Ruby | Ownership sob demanda, entrega/avaliação progressiva, inicialização e contratos de metadados/imagens |

Continue em [MakeDocs](../training/local-documentation-command.md), [operação](../operations/runtime-and-recovery.md) e [decisões arquiteturais](decisions.md).

<!-- reading-section: current-biography-language -->
## Identidade da biografia e análise de linguagens

O fluxo genérico usa evidência de código para redigir propósito, funcionalidades, frameworks relevantes, componentes e limites nos dois idiomas. São afirmações do modelo fundamentadas em fontes a revisar, não deduções garantidas pelo nome do projeto. Medidas de linguagem/arquitetura são determinísticas: `ProjectRefinement#project_language_profile` chama `project_languages.py --root` sobre o inventário seguro; um snapshot adquirido pelo host conserva seus limites de aquisição.

`entry` classifica extensões/manifestos; `detect` exclui manifestos dos totais de linhas produtivas, dependências, testes, arquivos gerados/configuração/minificados/declarações, caminhos ocultos, banners de terceiros reconhecidos e cópias idênticas de build em `resources/`/`public/`. `inventory` recusa symlinks, omite arquivos acima de 1 MiB e registra revisão, hash do analisador, omissões e escopo. Tokenização Python e remoção lexical de comentários/linhas vazias aproximam linhas de fonte, não complexidade semântica; docstrings/templates mistos e classificação heurística de papel continuam limitações.

`architecture` usa contexto de frameworks/dependências e padrões de código para atribuir backend, frontend ou outro papel. Linhas produtivas exclusivamente backend têm peso **1.25**; frontend, outros e papéis ambíguos usam **1.00**. Templates Blade são frontend. O percentual é `100 × language_lines / total_lines`; `primary_language` é o líder bruto. O score representativo soma `source_lines × role_weight`; `representative_language` é seu líder. Empates usam nome da linguagem. Sem implementação elegível, linguagens ficam nulas, distribuição vazia e fallback `no-implementation-evidence`; manifesto isolado não fabrica percentual de linguagem produtiva.

Aritmética sintética, não medição de projeto: 100 linhas Go backend e 120 TypeScript frontend dão percentuais brutos próximos de 45,45%/54,55%; scores são 125/120. TypeScript predomina estatisticamente, enquanto Go é representativo arquiteturalmente. O peso reflete preferência configurada por responsabilidades backend, não importância de negócio ou desempenho medidos. Medidas persistidas mantêm a própria revisão de fonte e não são atualizadas automaticamente ao ler o catálogo.

`BiographyMetadata.frontmatter` define `id`, `name` oficial, `summary` localizado, `primary_language`, `representative_language`, `icon` e `language_analysis` compacto. Evidência completa é representada por contagem/checksum do inventário/totais por papel nos metadados compactos. IDs, nomes, análise de linguagem e referência de ícone devem coincidir entre bios; resumo/corpo localizados variam por tradução. `Catalog::Sync.call` valida o par antes de escrever no banco. Markdown continua autoridade de apresentação; PostgreSQL indexa identidade/visibilidade, não prosa biográfica.

A biografia gerada completa fica no candidato e README gerado. No padrão, `draft_biography_bytes` escreve frontmatter e a primeira frase de prosa elegível selecionada por `Catalog.summary` como bio concisa; o caminho estrito `project_bio_bytes` pode conservar a prosa completa no corpo. Cadastro inicial usa metadados `pending-source-analysis` e placeholders sem inferência; não deduz previamente propósito ou percentuais arquiteturais. A bio existente da Engineering Library persiste `icon: language:Ruby` e análise datada; decisões antigas de ícone TypeScript são históricas, não a escolha persistida atual.

Fontes: [analisador de linguagens](../../../../backend/lib/documentation/project_languages.py) (`entry`, `source_lines`, `architecture`, `summarize`, `inventory`), [fluxo de metadados](../../../../backend/lib/documentation/project_refinement.rb) (`project_language_profile`, `prepare_project_icon`), [definição/template de metadados](../../../../backend/lib/documentation/biography_metadata.rb), [resumo do catálogo](../../../../backend/lib/documentation/catalog.rb) e [sincronização de bios](../../../../backend/app/services/catalog/sync.rb).

<!-- reading-section: current-image-reference -->
## Referências persistidas de ícones e política de imagens

`prepare_project_icon` preserva ícone explícito validado não pendente e arte existente personalizada; medir o código novamente não autoriza alterar silenciosamente a identidade visual. Para seleção nova pendente, a linguagem representativa pode resolver por `agent/recovery/project-icons.json` para `agent/recovery/icon-assets/*.webp` locais compartilhados. Sem asset aprovado, a referência é `fallback`; imagem própria usa `img/icon.webp`. `language:<registered-language>` é identificador, não URL remota arbitrária, caminho absoluto ou imagem Base64. As duas bios mantêm a mesma referência.

`BiographyMetadata.shared_icon` verifica registro/contenção de caminho, symlinks, SHA-256 e WebP decodificado. `Catalog::Files.bio` expõe resumo/linguagem/ícone persistidos; `Catalog::Files.icon` resolve bytes locais e o frontend existente renderiza a URL recebida. Ler descrições/ícones não exige inferência nem seleciona novo ícone no navegador. Assets compartilhados são reutilizados, não copiados por projeto.

A política aprovada pelo proprietário é **WebP estático, GIF animado**, nunca GIF estático ou WebP animado. WebP permite assets estáticos compactos reutilizáveis e transparência alfa; GIF é o formato escolhido para animação, com limites de paleta/transparência. Arquivo menor não é garantido. `ImageAssets.persist` usa ImageMagick existente, valida assinatura/formato decodificado/quadros, preserva dimensões/transparência e verifica pixels visíveis/alfa sem perdas ou tempos/loop da animação quando aplicável. `Command#atomic` protege escritas novas; preimages explícitas preservam bytes originais. Ferramenta/suporte ausente gera erro claro, não instalação de dependência nem codificação inventada.

PNG/SVG históricos e originais de pesquisa são preservados, não convertidos retroativamente pela política. Renderização de código Mermaid/SVG inline difere de nova imagem estática exportada. O endpoint de ícone estático continua WebP, não rota de mídia animada. Esta consolidação não converte imagens nem altera elementos visuais. O [padrão documental](../training/documentation-standard.md), marcadores `standard-biography-metadata` e `standard-image-formats`, é carregado pelas [referências de inicialização](../../../../agent/init/documentation-standards/references.json); template, instruções operacionais e skill de autoria selecionada permanecem intactos.

Fontes: [validação/persistência de imagens](../../../../backend/lib/documentation/image_assets.rb), [leitor de bio/ícone](../../../../backend/app/services/catalog/files.rb), [API de projetos](../../../../backend/app/controllers/api/projects_controller.rb), [componente de ícone](../../../../frontend/components/project-list.tsx) e [carregador de inicialização](../../../../backend/lib/documentation/agent_initialization.rb).
