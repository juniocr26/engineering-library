# Operação, publicação no filesystem e recuperação

[Índice de operações](index.md) · [Arquitetura](../architecture/current-implementation.md) · [English](../../en/operations/runtime-and-recovery.md)

Revisão pelo código: 2026-12-07, `e4289cd7`. Este guia separa operação atual, verificação registrada e política de preservação. Seus links não executam startup, inferência, exclusão ou treinamento.

<!-- reading-section: runtime-and-recovery-1 -->
## Ciclo gerenciado

Use Python 3.10+ e Docker Compose em host POSIX; Windows exige o ambiente WSL2 existente. O launcher gerenciado preserva `.env` existente, prepara os metadados de mounts existentes e inicia o supervisor do usuário comum. O startup normal não executa mais bootstrap de modelos nem inicia AI.

```sh
python3 -B tools/init_dev_env.py up -d --build --wait --wait-timeout 600
python3 -B tools/init_dev_env.py status
python3 -B tools/init_dev_env.py stop
python3 -B tools/init_dev_env.py up -d
python3 -B tools/init_dev_env.py restart
python3 -B tools/init_dev_env.py down
```

São comandos operacionais, não validação somente leitura: startup pode instalar dependências travadas e executa `db:prepare catalog:sync`. Não espera mais o adaptador de host antes de iniciar Rails. `status` também inicializa arquivos locais de ambiente ausentes. Parar só o frontend conserva o adaptador do backend. `down` recusa opções destrutivas de volumes/imagens; parar/remover container não apaga dados em bind mounts nem comprova restauração de backup. Startup Compose direto não prepara o supervisor de host, embora a documentação persistida continue legível.

Os serviços normais são `frontend`, `backend` e `postgres`. Backend depende da saúde do PostgreSQL; frontend depende da saúde do backend. `ollama` pertence ao perfil `ai`, `research` permanece no overlay/perfil opcional de pesquisa e ambos têm `restart: "no"`. Isso também importa para containers já criados; perfis sozinhos não alteram a política de reinício do daemon. Modelos permanecem em `./ollama:/root/.ollama`; PostgreSQL permanece sob `.dockerized-postgres/`. Não é necessário reinstalar modelos após parada normal.

Para operação MakeDocs autorizada, `Command#ensure_ai_runtime` solicita `ai_acquire` pela troca de arquivos existente. `AIRuntime` valida modelo/digest configurados e processo proprietário, reutiliza o container existente com Docker start ou prepara somente o serviço ausente permitido via Compose com `--no-deps --no-recreate --pull never`. Verifica execução, `/api/version`, `/api/tags` e identidade exata do modelo instalado. Modo de busca verifica adicionalmente a saúde do research opcional. Readiness tem tentativas limitadas a 60 segundos após a partida; IPC de aquisição permite 240 segundos. Imagem/modelo ausente ou dependência indisponível gera falha registrada, não download ou substituição.

Ownership abrange geração, persistência, revisão consultiva e correções autorizadas. `ensure`/`at_exit` liberam owners normais; reconciliação periódica trata processos mortos/reinícios do backend. Operação concluída não pode parar outro owner válido. Requisição nova durante desligamento aguarda serialização e pode iniciar o serviço novamente. O host verifica token/PID/ticks de início/identidade de partida do container, lock do comando, conexões estabelecidas do backend à porta 11434 e jobs aceitos vivos com processo/ID correspondentes. Journal obsoleto, PID reutilizado ou revisão humana pendente não mantêm AI ligada por si só. Evidência runtime indisponível adia cleanup com segurança, sem adivinhação. Serviços ociosos recebem Docker stop gracioso com 30 segundos de tolerância, sem remoção de container/volume.

Limite de segurança: somente serviços fixos `ollama`/`research` do projeto Compose deste checkout e seus rótulos de serviço/diretório são elegíveis. Não existe parâmetro de comando/container arbitrário, socket Docker na aplicação, container privilegiado ou endpoint inseguro do daemon. O supervisor POSIX existente controla Docker no host; o modelo nunca produz esses comandos de infraestrutura.

<!-- reading-section: runtime-and-recovery-2 -->
## Diretórios operacionais privados

Os caminhos abaixo são relativos ao checkout. Nunca copie credenciais, código privado bruto, caminhos específicos do host ou envelopes de inferência para documentação pública.

| Local | Papel e autoridade |
| --- | --- |
| `docs/<slug>/{en,pt-br}/` | Markdown oficial do leitor local; entrega não implica aprovação humana nem publicação externa |
| `backend/storage/makedocs/runtime/` | Chave de gerenciamento e locks de gerenciamento/comando; chave nunca é conteúdo documental |
| `backend/storage/makedocs/state/management/` | Jobs existentes de catálogo, logs/configs, arquivos e recibos de remoção |
| `backend/storage/makedocs/state/runs/<run>/` | Entrada/resultado, requests/respostas originais em `generation-events.ndjson`, `draft-status.json`, candidatos e recibos de entrega |
| `backend/storage/makedocs/state/runs/<run>/delivery-preimages/` | Bytes locais anteriores preservados, inclusive imagens originais quando aplicável |
| `backend/storage/makedocs/state/runs/<run>/refinements/` | Conteúdo/avaliação original rejeitado, instrução, resposta, Markdown alternativo, reavaliação e registros de tentativa/resumo |
| `backend/storage/makedocs/evaluations/` | Saídas de fluxos explícitos de avaliação/temporários; não treinamento ou publicação automáticos |
| `backend/storage/makedocs/state/` | Manifestos legados de propriedade, journals de publicação e `removal.pending.json` |
| `backend/storage/makedocs/filesystem/host/` | IPC, workspaces, heartbeat, `lifecycle.log`, `ai-runtime.json` e locks de lifecycle |
| `backend/storage/makedocs/filesystem/host/workspaces/<reference-sha256>/` | Snapshot limitado de código/docs preparados e `snapshot.json`; não é dataset nem outro projeto cadastrado |
| `agent/artifacts/candidates/<run>/` | Espelho canônico existente de evidências/candidatos de rascunho, com manifesto de SHA-256/tamanho |
| `agent/research/`, `agent/checkpoints/`, `agent/evals/` | Experimentos históricos, recuperação técnica e evidências de avaliação; não conhecimento confiável automático |
| `agent/knowledge/`, `agent/skills/`, `agent/init/`, `agent/harness/`, `agent/analyzers/` | Recursos mantidos com consumidores distintos; somente conteúdo selecionado explicitamente chega às requisições |
| `agent/authoring.json`, `agent/artifacts/fine-tuning/`, `agent/models/` | Exemplos/preparação de autoria ou artefatos de modelo quando presentes; nomes não comprovam conjunto validado de treinamento nem pesos treinados |
| `agent/recovery/`, `ollama/` | Registros aprovados de modelos/assets, manifestos/partições de recuperação e armazenamento runtime dos modelos |
| `developer-checkpoint/checkpoint.md` | Única entrada operacional legível por humanos, referenciando registros técnicos em vez de duplicá-los |

Chaves dos workspaces calculam hash da referência relativa normalizada; a fonte preparada conserva nome do diretório do repositório e limites de aquisição. Snapshot preparado não é clone Git completo nem backup verificado.

Candidatos originais/revisados, avaliações rejeitadas/inconclusivas e feedback humano têm papéis probatórios distintos. `HostFilesystem.preserve_attempt` registra origem, referências de entrada/modelo/contexto/fonte, classificação, tamanho e SHA-256 dos espelhos de rascunho, incluindo `trusted_knowledge_eligible: false` e `training_eligible: false`. O espelho pode ser adiado por indisponibilidade de transporte enquanto originais privados ficam duráveis; caminho esperado não comprova espelho completo.

A política de preservação exige retenção dos originais, confidencialidade/generalização antes de conhecimento reutilizável, particionamento determinístico sem perdas acima de 40.000.000 bytes por artefato AI físico versionável, manifestos SHA-256 e reconstrução verificada. Ferramentas existentes de restauração de modelos/pesquisa implementam formatos particionados específicos; não são particionador universal automático para qualquer arquivo novo. Registros de refinamento recusam JSON grande e o adaptador recusa arquivos canônicos grandes até o particionamento. As representações privada/canônica têm consumidores diferentes; não crie hierarquias redundantes nem remova uma sem conferir a recuperação. Aprovação automática não promove candidato a dataset validado de treinamento.

<!-- reading-section: runtime-and-recovery-3 -->
## Aquisição e primeira geração

`HostFilesystem.resolve` e `prepare` usam referência relativa cadastrada, identidade de linhagem Git e a primitiva de descritores/no-follow em `agent/tools/documentation_workspace.py`. Defaults são 32 MiB por arquivo adquirido, 512 MiB de código total, 128 MiB de documentação, 200.000 entradas visitadas e 100.000 arquivos adquiridos. São limites de aquisição distintos da seleção de contexto e não garantem cobertura completa. Repositório analisado nunca é executado.

O `docs/` original do projeto pode não existir. O destino preparado pode ser criado sem escrever no original. Entrega padrão de rascunhos vai para os caminhos existentes do leitor da biblioteca, não automaticamente para o projeto externo. Diretórios originais são criados somente pela publicação separada e protegida. Mudanças de fonte invalidam verificações aplicáveis de reuso/publicação, sem alegar que a nova revisão foi documentada.

Em filesystems sem distinção de caixa, aliases como `pt-BR`/`pt-br` são aceitos apenas com identidade física. Caminhos distintos sensíveis a caixa não são mesclados. O inventário de linguagens exclui evidência gerada/de dependências/testes/configuração separadamente da seleção técnica; consulte [biografia e análise de linguagens](../architecture/current-implementation.md).

<!-- reading-section: runtime-and-recovery-4 -->
## Sequência de publicação

A sequência antiga de resumo em dois destinos condicionada primeiro à avaliação permanece contrato de publicação legado, não portão de entrega do fluxo padrão atual de projeto.

```mermaid
sequenceDiagram
  participant Job as Operação existente do catálogo
  participant Cmd as Comando MakeDocs
  participant Host as Adaptador de host e lifecycle AI
  participant Docs as Markdown local da biblioteca
  Job->>Host: Preparar snapshot autorizado
  Job->>Cmd: Gerar/atualizar projeto selecionado
  Cmd->>Host: Adquirir AI e verificar readiness
  loop Cada unidade bilíngue concluída
    Cmd->>Cmd: Preservar resposta original e candidato
    Cmd->>Docs: Entregar Markdown verificado e navegação
  end
  Cmd-->>Job: Progresso de entrega e caminhos legíveis no leitor
  Cmd->>Cmd: Avaliação consultiva e alternativas limitadas
  Cmd->>Cmd: Persistir estados finais de geração/avaliação
  Cmd->>Host: Liberar ownership AI
  Host->>Host: Reconciliar owners, locks, requests e jobs
  Host-->>Host: Parar serviços AI ociosos
  Cmd-->>Job: Documentação entregue, revisão humana independente
```

O leitor existente lê arquivos físicos da biblioteca sem aprovação do avaliador. Geração/entrega podem concluir enquanto a operação externa ainda avalia; não pare AI só porque apareceu Markdown. Qualidade rejeitada/inconclusiva não invalida entrega bem-sucedida. Revisão humana não exige AI ociosa ligada. `CatalogManagement#generate` registra `documentation-delivered-unreviewed` após confirmação de geração, persistência e entrega pelo filho.

A publicação externa separada de conteúdo aceito mantém verificações de hashes de fonte/diretório/documento, destinos permitidos, versões anteriores e journals recuperáveis. `HostFilesystem.publish` não concede autorização por si só. Escritas em múltiplos arquivos da biblioteca/workspace/original não são transação distribuída; atomicidade por arquivo não substitui autorização de publicação. Recuperar `delivery: pending` legado não promove automaticamente candidatos atuais sem revisão.

<!-- reading-section: runtime-and-recovery-5 -->
## Erros e recuperação

| Evidência | Interpretação e próximo passo autorizado |
| --- | --- |
| `/up` funciona com Ollama parado | Estado normal esperado da biblioteca; leitura não requer inferência |
| Heartbeat do host ausente | Leitura pode continuar; mutações gerenciadas de fonte/lifecycle exigem adaptador, consulte logs privados |
| Falha de startup/verificação do modelo | Preserve erros do job/lifecycle e documentos; não baixe/troque modelo nem apague armazenamento |
| Geração parcial | Retenha unidades bilíngues, respostas originais, candidatos e recibos; confira limites válidos de recuperação |
| Avaliação rejeita/expira/é inválida | Preserve docs entregues e decisão/erro original; revisão humana permanece independente |
| Job/run informa `RUNNING` sem processo | Concilie processo/boot/lock reais; não reinicie campanhas históricas automaticamente |
| Conflito de hash/propriedade | Preserve edições humanas e versões anteriores; compare evidência em vez de apagar manifesto |
| `<slug>.pending.json` ou `delivery: pending` | Confira journal/config legado e autorização para completar/reverter publicação antes de agir |
| `removal.pending.json` | Recupere com bytes anteriores do catálogo e arquivo verificado; ambiguidade bloqueia |
| Revisão humana pendente | Preserve documentos/avaliações; AI ociosa pode parar e ser adquirida em correção posterior autorizada |

`DOCS_DRAFT_RESUME=<run>` verifica identidade de projeto/fonte/modelo/contexto obrigatório e integridade da resposta/prosa; não reutiliza contrato diferente só para economizar trabalho. `--recover complete`/`--recover rollback`, delimitados por `--project`, recuperam journal estrito existente sem iniciar nova autoria. A existência do arquivo de lock não comprova owner ativo.

O checkpoint do desenvolvedor é contexto operacional legível por humanos e mantido explicitamente durante trabalho autorizado, não checkpoint de modelo nem daemon. A política prevê atualização em marcos e aproximadamente a cada 30 minutos durante trabalho prolongado autorizado, reservando recursos para persistência segura e relatório final. Antes de retomar, compare revisão/estado com processos vivos, journals técnicos e manifestos SHA-256; preserve histórico pendente e evite inferência válida repetida. Git versiona código/conhecimento/manifestos revisados, mas não substitui dados runtime sem commit. O caminho antigo na raiz é somente fallback legado; relatórios históricos não prevalecem sobre código atual e não se cria segunda entrada ativa. Encerramento abrupto pode impedir escrita final, portanto perda zero não é garantida.

### Exclusão documental sem AI

`CatalogManagement#remove` adquire o lock existente do comando, valida projeto cadastrado e diretório documental autorizado direto, recusa symlinks/traversal e recuperação conflitante, calcula hash de arquivo privado completo, registra journal com estado anterior do catálogo, remove diretório servido/cadastro e sincroniza índice. Falhas usam recuperação existente por arquivo/journal. Repositórios/fontes/docs originais, imagens compartilhadas, outros projetos, modelos, conhecimento do agente e histórico de avaliação/treinamento não são destinos de exclusão. Arquivo local é evidência recuperável, não backup externo verificado.

Esse caminho nunca chama `ensure_ai_runtime`. O frontend existente oculta a própria ação de remoção da Engineering Library; essa escolha de UI não significa proibição especial de autoexclusão em todo consumidor backend. Confirmação e autorização em desenvolvimento permanecem iguais. Nenhum projeto real é apagado para validar documentação.

<!-- reading-section: runtime-and-recovery-6 -->
## Health e diagnóstico

```sh
docker compose ps -a
docker compose logs --tail=100 backend frontend
curl --fail --silent --show-error http://127.0.0.1:3198/up
# Only when AI is already running; exec does not start a stopped service:
docker compose exec -T ollama ollama list
```

`RuntimeHealthController.show` lê catálogo/bios e informa disponibilidade do host em campo próprio; ausência de Ollama ou heartbeat, isoladamente, não é falha de infraestrutura. Erros de catálogo/banco/arquivo ainda podem produzir HTTP 503. PostgreSQL usa `pg_isready`; health do frontend consulta `/up` do backend e sua homepage. Health verde não certifica todos os registros, restauração, identidade do modelo, qualidade factual ou aceite integral. A API do catálogo pode sincronizar metadados e não é consulta estritamente somente leitura ao banco.

O checkpoint de 2026-12-07 registra verificação runtime em macOS/Docker Desktop com containers Linux ARM64: leitura/bios/ícones/health sem AI, capítulo bilíngue isolado real, timeout de review preservando saída, parada automática, dois owners reais e cleanup de owner morto, remoção temporária e reinício de backend/frontend. Registra amostra de inferência por volta de 4,18 GiB e contabilização de container parado de 0 B; são observações, não promessa de economia da RAM total do host/VM. O daemon global Docker não foi reiniciado; Windows/WSL2, hosts Linux independentes, Mac Intel, busca real e nova correção factual não receberam validação runtime naquele registro. Esta consolidação apenas confronta documentação com esses registros/código atual.

Fontes: [AIRuntime](../../../../tools/ai_runtime.py), [launcher gerenciado](../../../../tools/init_dev_env.py), [supervisor](../../../../tools/library_runtime.py), [adaptador de host](../../../../tools/host_filesystem.py), [locais](../../../../backend/lib/documentation/locations.rb), [gerenciamento de catálogo](../../../../backend/lib/documentation/catalog_management.rb), [controller de health](../../../../backend/app/controllers/runtime_health_controller.rb), [Compose](../../../../compose.yaml) e [checkpoint do desenvolvedor](../../../../developer-checkpoint/checkpoint.md).
