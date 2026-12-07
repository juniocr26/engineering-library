# Relatório consolidado — MakeDocs: profundidade, estrutura, linguagem e ícones

Historical private-source details omitted from this public projection; originals are retained locally. No historical result was rerun or revalidated by this omission.

## Continuidade e preservação do estado anterior

A investigação anterior não foi reiniciada. Foram usados os checkpoints, resultados aceitos, entradas, revisões e manifestos existentes. Nenhuma campanha de treinamento/fine-tuning foi iniciada; o modelo existente não foi baixado, substituído ou retreinado. Não houve staging, commit, push, reset, alteração de histórico, modificação de schema, teste permanente ou componente visual.

A primeira observação desta campanha detectou ausência transitória do catálogo/documentação da biblioteca enquanto um registro iniciado anteriormente ainda terminava. A operação externa `881d9a2d51434b18ae447243dc32e5e6` restaurou esse estado; não foi uma alteração corretiva manual desta execução. `baseline-provenance-clarification.json` distingue essa observação do snapshot tomado logo depois, inclusive o diretório de evidência criado pelo próprio agente.

No repositório fonte, os seis arquivos gerados aceitos anteriormente estavam ausentes. Foram repostos a partir dos artefatos aceitos, com conferência dos hashes, antes de ampliar o conteúdo. Não foram restaurados indiscriminadamente os documentos manuais anteriormente excluídos. Das 22 exclusões preexistentes rastreadas, quatro caminhos agora contêm saídas autorizadas: os dois índices principais e os dois `testing/verification.md`. Restam 18 exclusões anteriores e `.DS_Store` preexistente, separados das mudanças desta campanha no inventário. Nenhuma exclusão foi introduzida por esta execução.

## Comparação A / B / C

Historical private-source details omitted from this public projection; originals are retained locally. No historical result was rerun or revalidated by this omission.

## Ganho técnico e avaliação qualitativa

Historical private-source details omitted from this public projection; originals are retained locally. No historical result was rerun or revalidated by this omission.

## Integrações reutilizáveis no MakeDocs

- Planejamento por responsabilidades e densidade de evidência, sem decidir complexidade apenas pelo número de arquivos.
- Preservação de biografia, capítulos e identidades aceitas antes de ampliar tópicos.
- Extrator Python AST com decisões, guardas, efeitos, campos, propriedades, consumidores e relações estáticas de exceções.
- Consumo do produtor Go já aprovado e dos renderizadores existentes para retornos e if-return. Controle sintético passou sem executar o código do projeto analisado.
- Roteamento lexical inicial para outras linguagens, sem fingir equivalência com análise semântica do compilador.
- Composição bilíngue com revisão da fonte, enumeração fechada de fatos e cache por entrada exata. Índices por categoria e publicação transacional nos dois destinos.
- Inventário seguro de declarações de testes; resultados de execução e cenários são evidências separadas e verificadas por hash.
- Detecção de linguagem e escolha do ícone no mesmo fluxo de entendimento, planejamento, geração, revisão, publicação e sincronização.

## Modelo local e conhecimento efetivamente consumido

Foi mantido `llama3.2:3b`, digest `a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72`, contexto 16.384, temperatura 0, seed 42 e `keep_alive=0`. Não houve novo treino ou download.

As seis tentativas de autoria livre preservadas foram rejeitadas por erros reais: confusão entre listas de caminhos e diretórios, backup descrito fora da condição que o executa, códigos de saída invertidos, enumeração superficial de funções e português inadequado. Nenhuma delas foi publicada como documentação melhorada. A implementação experimental foi preservada em `rejected-free-authoring/`, e a revisão independente registra os problemas em `reviews.json` e no histórico aditivo `review-events.ndjson`.

A estratégia entregue usa prosa nativa anteriormente aceita, explicações bilíngues derivadas de fatos estáticos e exemplos observados. O modelo local seleciona somente IDs de fatos fornecidos; não inventa a prosa dessas explicações. O chamador verifica cardinalidade, proveniência e correspondência com a fonte. Isso é autoria híbrida declarada, não evidência de melhoria neural ou de autoria livre confiável. A primeira composição completa fez 12 chamadas de seleção; ajustes específicos posteriores precisaram de uma nova seleção da FAQ e uma do artigo de testes. A execução final reaproveitou as 12 seleções por cache exato e não repetiu inferência. A tentativa de composição com o contrato anterior incorreto também foi preservada, sem publicação.

O manifesto final registra os hashes realmente consumidos em cada execução:

| Recurso existente | Uso efetivo |
| --- | --- |
| `agent/instructions.en.md#author-evidence`, `#author-depth`, `#author-identity` | Evidência, profundidade e identidade do contrato de autoria |
| `agent/skills/evidence/SKILL.md` | Delimitação de fatos e proveniência |
| `agent/skills/review/SKILL.md` | Critérios de revisão; JSON válido não equivale a aceitação factual |
| `agent/skills/authoring/project.md` | Contrato anterior de biografia/capítulos e publicação preservado |
| `agent/skills/authoring/refinement.md` | Novo suplemento aditivo de decomposição e composição verificada |
| `agent/research/final-intensive-20261121/documentation-done-v3.json` | Identidade aprovada do modelo e resultado anterior |
| `agent/research/makedocs-recovery-20261127/source-prose-admission.json` | Proveniência da prosa nativa previamente aceita |
| Manifestos/resultados aceitos anteriores | Recuperação e reaproveitamento de capítulos correspondentes à mesma fonte |
| `agent/tools/go_source_ast.py`, produtor Go empacotado e renderizadores existentes | Controle real de análise sintática reutilizada, sem novo produtor |
| Registro local de ícones, revisões, feedback, cenários e observações de testes | Entrada versionável com hash e limites explícitos |

O feedback foi preservado como diagnóstico; não se afirma que o modelo aprendeu com ele. A mudança de estratégia foi explícita no suplemento. O comando de recuperação verificou 1.994 arquivos de conhecimento e seis pequenos blobs embutidos. Verificação de integridade não significa que todos os 1.994 arquivos foram lidos semanticamente ou enviados integralmente ao modelo. Instruções aprovadas e skills antigas permanecem inalteradas.

## Linguagem predominante e ícone

Historical private-source details omitted from this public projection; originals are retained locally. No historical result was rerun or revalidated by this omission.

## Validações executadas

Historical private-source details omitted from this public projection; originals are retained locally. No historical result was rerun or revalidated by this omission.

## Artefatos e recuperação

Oito tentativas desta ampliação têm manifestos canônicos com hashes conferidos; nenhuma divergência foi encontrada. A execução inicial do ícone foi acrescentada à campanha de recuperação anterior, sem apagar seus registros. Prompts, respostas, resultados, revisões, escolhas/cache e manifestos de publicação foram retidos. Uma requisição experimental interrompida não é apresentada como resposta completa do modelo. Os backups operacionais privados do publicador não foram exportados como diretório paralelo de preservação; somente artefatos permitidos foram transferidos à estrutura canônica.

`.local-backups/` continua ausente. Nenhum diretório equivalente de backup não versionável foi criado. O snapshot comparativo está em `agent/research/.../baseline/`, dentro da estrutura canônica, com propósito e hashes explícitos. Os novos artefatos estão preparados no working tree e não ignorados; **não estão commitados ou enviados ao remoto** por restrição do proprietário.

O estado existente do blob de pesos já commitado pelo proprietário tem 2.019.377.376 bytes; não é um ponteiro LFS e o executável/filtro Git LFS não está disponível nesta instalação. Isso é uma limitação preexistente de transporte/recuperação remota, não uma correção desta campanha. Não foi iniciada partição, migração, otimização, instalação de LFS ou alteração de histórico. A restauração local anterior foi respeitada; não foi repetida a cópia de 2 GB para fabricar nova evidência.

## Repositórios, arquivos e mudanças preexistentes

Historical private-source details omitted from this public projection; originals are retained locally. No historical result was rerun or revalidated by this omission.

## Limitações, bloqueios e oportunidades restantes

Historical private-source details omitted from this public projection; originals are retained locally. No historical result was rerun or revalidated by this omission.

## Sugestões equivalentes de Conventional Commit

Historical private-source details omitted from this public projection; originals are retained locally. No historical result was rerun or revalidated by this omission.

