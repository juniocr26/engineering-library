# engineering-library — FAQ técnica

[Índice do projeto](../index.md) · [English](../../en/faq/index.md)

Perguntas técnicas, respostas detalhadas e aprofundamentos estão diretamente nesta página. Afirmações históricas conservam suas datas; as correções atuais abaixo prevalecem. Exemplos em primeira pessoa descrevem artefatos do portfólio, sem atribuir experiência profissional. O [roteiro de estudo](study-guide.md) preserva URLs e âncoras existentes por compatibilidade.

[Perguntas técnicas entre projetos](cross-project-boundaries.md): atomicidade, arquitetura, recursos, segurança, testes e recuperação.

## Proveniência da revisão

Q001–Q005 conservam a revisão de 19/10/2026; Q101–Q111 foram consolidadas contra o código `e4289cd7` em 2026-12-07. Nenhum teste de aplicação ou serviço dos repositórios irmãos foi executado. Veja o [registro de escopo e evidências](../operations/documentation-audit-2026-10-19.md).

## Entrevista da Engineering Library

> Referência atual — 2026-12-07: entrega local progressiva antecede avaliação consultiva; AI opera sob demanda. Qualidade automática e revisão humana são independentes; não se estabelece treino neural. Veja [arquitetura atual](../architecture/current-implementation.md).

Comparações conceituais não implicam integração runtime. Fatos implementados, teoria e alternativas hipotéticas são separados explicitamente.

### Q001 — Introdutória: Qual a responsabilidade da Engineering Library?

**Resposta:** Implementado: o repositório mantém documentação bilíngue e a apresenta em um leitor Next.js apoiado por uma API de catálogo Rails. PostgreSQL persiste identidade/visibilidade dos projetos indexados e localizações de anotações compartilhadas; Markdown continua como fonte dos documentos e bios localizadas. `Catalog::Sync` valida as duas bios antes de serializar escritas em transação com advisory lock PostgreSQL. A API pagina projetos ativos; Next lê Markdown delimitado da coleção no servidor. Existe aplicação local implementada, sem alegação de implantação em produção, pagamentos ou aceitação integral da geração por IA.

Aprofundamento: Por que reter respostas antigas em vez de substituí-las por dossiês? Respostas ensinam raciocínio/falhas, dossiês explicam mecanismos; ambos são requisitos. IDs Q adicionais conservam numeração e alinhamento. Aprofundamento: Qual custo da autossuficiência? Fatos repetem entre projetos/biblioteca; revisão e lacunas explícitas precisam manter consistência. Links sozinhos reduziriam duplicação, mas descumpririam entrevistas. Precisão semântica continua revisão humana; links corretos não provam respostas verdadeiras.

### Q002 — Desafiadora: Como o validador impede que links virem leituras inseguras?

**Resposta:** Implementado: `tools/check_catalog.py` valida a árvore atual organizada por projeto e reutiliza parser e verificações de caminhos de `tools/check_docs.py`. O validador antigo também suporta o layout anterior de idiomas na raiz; não é o comando principal do catálogo. A classificação rejeita componentes restritos, externos ao workspace e links simbólicos antes da leitura documental. Links de código recebem verificações de existência/metadados, sem execução. O catálogo acrescenta paridade de caminhos/IDs Q, títulos históricos, proveniência e alcance a partir dos índices da biblioteca e dos projetos. Links inseguros são erros no wrapper atual; URLs externas não são buscadas.

Aprofundamento: É sandbox livre de corrida? Não. lstat seguido de leitura tem janela TOCTOU em filesystem maliciosamente alterado; assume workspace cooperativo. Percurso por descritores no-follow fortaleceria com custo de portabilidade. Aprofundamento: Parser equivale ao GitHub completo? Não. Trata subconjunto documentado de links/referências, headings, fences e IDs. Sintaxe aninhada complexa exige revisão. Erros retornam não zero, JSON registra findings e fixtures isoladas exercitam falhas. Validador expõe lacunas, não decide verdade técnica ou qualidade de tradução.

### Q003 — Intermediária: Como a coleção representa e valida navegação sem implantar aplicação?

**Resposta:** Implementado: caminhos Markdown estáveis formam o contrato de navegação. O validador atual carrega Markdown permitido, extrai âncoras/destinos e percorre o grafo desde a biblioteca e cada índice de projeto/idioma. Essas verificações Python dispensam Rails, PostgreSQL e Next. O leitor em execução tem comportamento separado: `documentationEntries` unifica IDs relativos entre idiomas, omite índices apenas navegacionais, mantém índices substanciais e constrói entradas por categoria/documento. Assim, índices FAQ com respostas tornam-se capítulos automaticamente. Validação estrutural não demonstra paginação no navegador nem disponibilidade da API.

Aprofundamento: Qual custo? Leitura/parser crescem com bytes; percurso com vértices/arestas, mais metadados filesystem; sem medições. Aprofundamento: Estrutura detecta fatos conflitantes/traduções ruins? Não. Detecta IDs/contrapartes/respostas ausentes, mas revisão do código julga significado. Testes isolados comprovam contratos selecionados, não operação livre de corrida sob mutação hostil ou alcance externo.

### Q004 — Por que conteúdo em arquivos e sincronização do catálogo têm fronteiras de consistência diferentes?

**Resposta:** `Catalog::Sync` valida as duas bios e IDs estáveis duplicados antes da transação PostgreSQL. Seu advisory lock serializa sincronizações cooperantes no banco, sem bloquear editores de arquivos. Arquivos podem mudar após a validação; presenters também leem bios do disco depois. Mantenha metadados estáveis durante sync e sincronize explicitamente alterações de bio/nome/slug. Editar o corpo de um capítulo dispensa ingestão no banco. Projetos ausentes ficam inativos; IDs estáveis preservam a identidade do catálogo em renomeações suportadas. Isso não migra favoritos, cuja associação usa o slug textual. Sync bem-sucedido estabelece a atualização indexada sob aquelas entradas, sem snapshot atômico de todos os capítulos ou reparação automática de URLs antigas de favoritos.

### Q005 — O que protege anotações compartilhadas e quais garantias permanecem ausentes?

**Resposta:** Todos os navegadores usam um conjunto local PostgreSQL, delimitado por projeto canônico, documento e idioma obrigatório. Tokens CSRF assinados com expiração e verificação de origem no proxy protegem mutações sem cookies ou perfis. IDs identificam anotações distintas; marcações legadas preservadas usam uma variante determinística de localização. O limite de admissão de 200 marcações não é quota exata sob concorrência. A existência do documento é validada, mas âncoras são conferidas na navegação; conteúdo alterado pode tornar uma posição indisponível. Consulte a [arquitetura atual](../architecture/current-state.md).


## Perguntas sobre aplicação e catálogo

O [caminho anterior da FAQ da aplicação](application-and-catalog.md) permanece disponível. As respostas completas também estão aqui; correções atuais superam a descrição anterior do scaffold.

Leia a [arquitetura atual](../architecture/current-state.md), a [direção futura](../architecture/future-direction.md) e as [perguntas preservadas](study-guide.md). Implementado significa código inspecionado, sem execução neste marco. Alternativas propostas abaixo são análises, não motivações originais sem evidência.

### Q101 — Por que Rails com frontend Next.js separado?

**Resposta:** Rails cuida da sincronização validada do catálogo, anotações relacionais e coordenação protegida de operações; Next renderiza Markdown e controla layout do livro. HTTP separa responsabilidades runtime. Markdown continua fonte dos capítulos; PostgreSQL armazena metadados/anotações. A separação acrescenta builds, dependências e diagnóstico; não prova superioridade em benchmark ou Clean Architecture.

**Aprofundamento:** O frontend pode dispensar Rails em tudo? Lê capítulos no servidor, mas catálogo/anotações/operações usam Rails. Notas compartilhadas exigem persistência e localizações lógicas, não páginas físicas.

### Q102 — O que Compose reproduz e por que Python no host?

**Resposta:** O startup padrão executa frontend, backend e PostgreSQL. Ollama usa perfil `ai` e `restart: "no"`; pesquisa é opcional. O adaptador POSIX do usuário comum adquire código autorizado e controla somente serviços AI permitidos. MakeDocs adquire ownership com readiness/modelo verificados, mantém durante avaliação/correções e libera depois. Leitura, bios/ícones e remoção não iniciam AI.

**Aprofundamento:** Parar containers apaga modelos? Não. Modelos permanecem sob `ollama/`; parada não é exclusão de volume nem backup verificado. Veja [runtime e recuperação](../operations/runtime-and-recovery.md).

### Q103 — O que health verde comprova?

**Resposta:** `RuntimeHealthController.show` lê catálogo/bios e informa disponibilidade do host separadamente. Ollama intencionalmente parado ou heartbeat ausente não tornam a leitura indisponível por si só; erros de banco/catálogo/arquivo ainda podem retornar HTTP 503. Mutações com fontes do host exigem adaptador. Health não certifica restauração, identidade do modelo ou qualidade semântica.

**Aprofundamento:** Entrega significa processamento AI encerrado? Não. Markdown local pode estar disponível enquanto a avaliação consultiva executa; AI para somente sem owners/locks/conexões/jobs ativos. Revisão humana pendente não a mantém ligada.

### Q104 — Como cadastro, duplicatas e relocação funcionam?

**Resposta:** Referências relativas resolvem a partir do checkout da biblioteca no host. O cadastro verifica identidade e cria metadados/bios sem inferência. Identidade estável, caminhos normalizados, aliases físicos e request IDs evitam duplicatas em retries. Commits raiz identificam linhagem; hashes atuais identificam conteúdo. Relocação exige mesma identidade no novo caminho, origem anterior comprovadamente ausente e ausência de cópias ambíguas.

**Aprofundamento:** Renomear repositório distinto migra anotações? Não. Relocação verificada preserva relações suportadas de identidade/referência; não é renomeação genérica de slug, reescrita de marcadores ou migração arbitrária.

### Q105 — Como inferência local e avaliação funcionam hoje?

**Resposta:** UI e CLI padrão compartilham `Documentation::Command` e seu despacho progressivo de rascunhos de projeto. Inicialização explícita carrega padrões e conhecimento por tarefa/hash. O modelo local aprovado gera unidades bilíngues persistidas/entregues antes da avaliação consultiva independente. Rejeição, resposta inválida ou timeout não apagam a saída local. Resumo limitado permanece contrato separado.

**Aprofundamento:** A qualidade está estabelecida? Não. Classificações automáticas e âncoras de fonte são evidência, não aprovação humana. Dataset humano validado do avaliador e métricas confiáveis continuam lacunas; não se implica fine-tuning neural.

### Q106 — O ciclo completo suporta ausência de docs?

**Resposta:** O cadastro inicializa identidade/metadados sem inferência; geração autorizada pode entregar à biblioteca mesmo sem docs na fonte original. Publicação externa permanece protegida separadamente. `CatalogManagement#remove` verifica locks/caminhos, preserva arquivo com hash e journal anterior do catálogo, remove somente diretório/cadastro selecionados e atualiza índice. Fonte, imagens compartilhadas, modelos e histórico do agente são preservados.

**Aprofundamento:** Exclusão pode iniciar Ollama? Não. Não adquire AI. A UI existente oculta autoexclusão da Engineering Library; verificações backend são o limite efetivo de mutação. Esta revisão documental não regenerou nem excluiu projeto real completo.

### Q107 — Por que linguagem representativa pode diferir do líder bruto?

**Resposta:** `project_languages.py` mede linhas elegíveis de código produtivo, excluindo dependências/gerados/testes/configuração. Totais brutos determinam `primary_language`; scores por papel determinam `representative_language`, com backend `1.25` e frontend/outros `1.00`. Ambiguidade usa outro; empate usa nome da linguagem; ausência de implementação resulta em linguagem nula/fallback.

**Aprofundamento:** O peso mede qualidade? Não. O [exemplo sintético Go/TypeScript](../architecture/current-implementation.md) ilustra aritmética, não importância de negócio medida nem inventário de projeto fabricado.

### Q108 — Quem escolhe descrição e ícone do catálogo?

**Resposta:** Autoria baseada em código fornece prosa biográfica; metadados determinísticos escrevem `summary` localizado, análise de linguagens e referência `icon` explícita nas duas bios. Bios padrão de rascunho usam resumo conciso; prosa integral fica em candidato/README. Ícones compartilhados registrados resolvem por `agent/recovery/project-icons.json`; referências explícitas/personalizadas existentes são preservadas. Backend expõe metadados/bytes locais e frontend renderiza sem inferência.

**Aprofundamento:** Quais formatos valem? Assets estáticos novos usam WebP; animações usam GIF. Sem GIF estático ou WebP animado. Decodificação valida formatos; originais históricos ficam intactos. Veja [biografia e imagens](../architecture/current-implementation.md).

### Q109 — Decisão do avaliador vira aprovação humana ou dado confiável de treinamento?

**Resposta:** Não. Resultados automáticos `APPROVED`, `REJECTED` e `INCONCLUSIVE` são independentes do parecer humano. Afirmações literais rejeitadas podem receber 0–2 tentativas, default 2, com reavaliação. Conteúdo/parecer originais e alternativas ficam distintos; outra frase não pode aprovar a correção.

**Aprofundamento:** O que feedback pode melhorar depois? Falhas de gerador/avaliador vinculadas à fonte e correções humanas podem informar artefatos de aprendizado revisados separadamente. Candidatos permanecem `training_eligible: false`; aprovação ou prompts acumulados não treinam pesos neurais.

### Q110 — De onde o agente obtém padrões e conhecimento reutilizável?

**Resposta:** `AgentInitialization` segue `agent/init/config/runtime.json`, referências dos padrões e `agent/knowledge/indexes/runtime.json`. Verifica ambos os idiomas do padrão e inclui seções inglesas selecionadas e skills por tarefa no request. Templates de biografia/imagem estão no padrão existente, não em regras paralelas novas.

**Aprofundamento:** Toda pesquisa entra no prompt? Não. A allowlist por tarefa exclui pesquisa/avaliações/quarentena/fine-tuning. Esses recursos e artefatos preparatórios não comprovam RAG vetorial implantado, dataset validado ou LoRA treinado.

### Q111 — Como a recuperação evita repetir inferência bem-sucedida?

**Resposta:** O canônico `developer-checkpoint/checkpoint.md` referencia estado técnico e manifestos de integridade. `DOCS_DRAFT_RESUME` verifica identidade de fonte/modelo/contexto obrigatório e hashes autênticos de resposta/prosa; recuperação explícita legada completa ou reverte escritas existentes. Leia relatórios históricos com código atual e evidências de processos/locks vivos.

**Aprofundamento:** Um RUNNING obsoleto reinicia AI? Não. Reconciliação exige ownership real; conclusão/revisão humana pendente não reinicia campanha. Preserve originais e política de 40.000.000 bytes por artefato físico; recuperar não autoriza publicar texto sem revisão.
