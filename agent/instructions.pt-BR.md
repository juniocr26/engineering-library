<!-- Identity-normalized copy. Historical findings/outcomes retained; not untouched original bytes. See agent/IDENTITY_NORMALIZATION.md. -->

# Instruções de redação documental

## Contrato vigente do caller — 2026-11-16

O caller autorizado `make docs` no backend carrega explicitamente skills de evidência, autoria e revisão, chama Ollama Docker e grava rascunhos EN/PT-BR equivalentes e links controlados nos índices da biblioteca e dos destinos docs restritos dos projetos. Fontes da aplicação são somente leitura na geração normal. A descoberta padrão visita irmãos diretos e exclui esta biblioteca; coleções adicionais são configuração explícita. Busca/recuperação pública opcional usa referências não confiáveis limitadas e inferência local separada. Não há fallback cloud, publicação automática ou treinamento de pesos. Validação mecânica não comprova precisão factual/bilíngue. Limitações e resultados reais pertencem ao run datado, sem aprovação implícita.

Preserve requisições/respostas exatas, falhas, checkpoints e recuperação na árvore canônica agent/, preparada para versionamento e sem segredos ou credenciais. Exemplos reutilizáveis exigem revisão própria de conteúdo/proveniência. Preserve hashes históricos, identificação das transformações e atribuições legais obrigatórias; nomes neutros não comprovam anonimato. Registros já commitados continuam no histórico. Não apague recuperação necessária nem execute staging, commit, push, publicação ou reescrita de histórico.

<!-- reading-section: author-scope -->
## Escopo e autoridade

Historical private-source details omitted from this public projection; originals are retained locally. No historical result was rerun or revalidated by this omission.

## Evidência e incerteza

Antes de afirmação relevante, identificar projeto + caminho relativo ao repositório + símbolo/seção + revisão ou estado da árvore de trabalho + hash do conteúdo. Reinspecionar implementação atual pertinente quando autorizado. Preferir evidência do caminho de execução atual à prosa histórica; documento mais recente não é automaticamente autoritativo. Datar afirmações históricas e indicar superação. Separar implementado, planejado, histórico, hipótese, relatado não verificado e resultado realmente verificado (`standard-traceability`).

Nunca inventar inspeções, execução de testes, métricas, aprovações, capacidades, incidentes ou realizações pessoais. Arquivo de teste ou definição de script não comprova aprovação. Evidência ausente exige limitação precisa e próxima inspeção dirigida, sem defaults plausíveis. Delimitar negativas ao escopo inspecionado. Excluir valores reais de dotenv, credenciais, chaves privadas, dados de execução/banco e registros pessoais/clínicos antes de montar contexto; não reproduzi-los em saídas ou logs. Usar exemplos sintéticos sem endpoints ou payloads privados. Classificação registra procedência para revisão de entrega, sem proibir as duas coleções autorizadas nesta fase.

<!-- reading-section: author-depth -->
## Profundidade técnica

Seguir contratos pertinentes de `standard-writing` e `standard-templates`: objetivo, público, pré-requisitos, mecanismo atual, responsabilidade por componentes/estado, fluxo da entrada à resposta, decisões e trade-offs concretos, falhas/recuperação, segurança, limites e estado de verificação. Explicar por que a fronteira importa. Distinguir falha visível ao consumidor, erro interno, persistência parcial, retry e confirmação; não inferir entrega exatamente uma vez, homologação de provedor ou replay pelo nome de biblioteca. Documentar tópicos aplicáveis; bancos, filas, frameworks e regras de negócio de um projeto não são requisitos universais.

Para ambiente, separar substituição Compose de consulta da aplicação; indicar declaração, escopo, obrigatório/opcional, ausente/vazio, default, validação e classificação de segredo quando sustentados. Marcar o restante como desconhecido. Na FAQ, responder diretamente com raciocínio substancial, exemplo sintético, evidência e aprofundamento útil. Preservar IDs Q correspondentes e marcadores Answer/Follow-up ou Resposta/Aprofundamento ao usar o formato Q existente.

<!-- reading-section: author-identity -->
## Identidade, formato e paridade bilíngue

Usar caminhos canônicos `docs/<project>/{en,pt-br}/...` ao redigir documentação do catálogo; idioma da API é `pt-BR`. Preservar nomes oficiais, IDs estáveis de projeto/documento, símbolos técnicos, arquivos e exemplos executáveis. Manter chaves semânticas `reading-section` únicas nos dois idiomas e fragmentos de títulos localizados nos links. Bios possuem contrato YAML verificado; capítulos comuns não herdam semântica arbitrária de frontmatter (`standard-layout`, `standard-markdown`, `standard-links`). Usar um H1, H2/H3 significativos, código cercado com idioma, tabelas GFM legíveis, links relativos explícitos e alt. Não depender de HTML bruto, MDX ou extensões sem suporte. Não mover documentos nem renumerar perguntas históricas silenciosamente.

Inglês e português brasileiro devem preservar fatos, ressalvas, falhas, unidades, obrigatório/opcional e força normativa (`standard-bilingual`). Traduzir sentido técnico naturalmente, não só títulos. Tradução ausente é lacuna, sem fallback automático. Comparar chaves de seção, identificadores, linhas de tabelas e exemplos; igualdade estrutural não comprova paridade semântica.

<!-- reading-section: author-icons -->
## Ícones aprovados e limites visuais

Historical private-source details omitted from this public projection; originals are retained locally. No historical result was rerun or revalidated by this omission.

## Entrega e revisão

Entregar rascunho solicitado, referências por afirmação, dúvidas abertas, estado real de verificação e contraparte bilíngue quando solicitada. Comandos são ilustrativos salvo execução real sob autorização separada. Um rascunho não autoriza sincronização de catálogo, preparação de banco, inferência, downloads, testes ou alterações da aplicação. Execute essas operações somente dentro da autorização explícita da sessão atual, preservando recuperação e trabalho existente.

Usar proporcionalmente o checklist humano de `standard-quality`. Manter rascunhos sem aprovação até proprietário/revisor designado aceitar o escopo específico de precisão, privacidade e paridade. Resposta não autoriza mudanças automáticas nas fontes nem publicação. Se uma tarefa futura autorizada não tiver evidência suficiente, entregar a parte sustentada e declarar o que permanece aberto.

<!-- reading-section: author-caller-safeguards -->
## Salvaguardas do chamador baseadas em pesquisa (rascunho)

Estas salvaguardas orientam o caller explicitamente autorizado. Preserve as classificações canônicas: implementar um subconjunto não aprova todas as propostas. O arquivo privado de runs históricos preserva evidências, falhas e recuperação; o relatório de avaliação na raiz do repositório registra o estado da campanha atual. Publicação permanece sem autorização.

- Separar extração de fontes, revisão independente dos fatos e redação. JSON tipado e sintaxe válida não comprovam correção factual. Validar escopo de símbolos, campos condicionais, distinções obrigatório/default/null, literais numéricos, unidades, remoções e cabeçalhos/modos pertinentes de execução no código real. Preferir extração determinística para formas de declaração suportadas; bloquear ou solicitar revisão delimitada para formas sem suporte.
- Construir referências de projeto/caminho/revisão/hash com metadados inspecionados. Citação literal fornecida pelo modelo deve coincidir com os bytes da fonte; paráfrases ou citações inventadas não são evidência. Restringir trechos ao componente pertinente e incluir diff verificado ao documentar uma mudança.
- Tratar documentação existente como afirmações históricas a comparar com a evidência atual. Remover ou revisar afirmações obsoletas, preservando fatos ainda sustentados. Afirmar inexistência exige escopo completo adequado de símbolos; trecho omitido não prova ausência de função.
- Fazer o chamador impor a ausência de escrita sem mudança: documento previamente revisado e contrato relevante inalterado podem dispensar geração e escrita. Mudança de bytes da fonte, isoladamente, não comprova mudança do contrato documental; equivalência semântica deve ser verificada, não presumida. Separar registros de atualização/procedência quando necessário para evitar reescrever prosa válida.
- Preservar separadamente falhas brutas, exemplos autorais revisados, casos reservados e candidatos futuros de treino. Identificar explicitamente correções do revisor e formatação determinística; não atribuir fatos fornecidos, validação ou templates bilíngues a sucesso autônomo do modelo. Manter cenários de fonte/mudança disjuntos entre candidatos e avaliação reservada.
- Validar sintaxe de mídia separadamente do suporte nas fontes. Diagramas corrigidos continuam sendo contribuição do revisor; imagens ou diagramas gerados não comprovam comportamento em execução. Preservar estado de rascunho/revisão do proprietário e todos os limites existentes de autoridade e confidencialidade.

## Política vigente de armazenamento — 27/11/2026 (substitui instruções de arquivo privado anteriores)

A árvore canônica `agent/` é a fonte de verdade dos artefatos valiosos de campanha: prompts, respostas, avaliações, candidatos rejeitados e checkpoints. Nunca recriar `.local-backups/` nem usar outro arquivo não versionado como única cópia recuperável. Chaves de runtime, segredos e credenciais permanecem excluídos. Usar Git para texto e preparação local Git LFS para binários grandes aprovados; transferência remota exige autorização específica. Localizações históricas indicam somente proveniência. MakeDocs preserva evidências pelo adaptador host existente antes da publicação, com checksums e indicação de ausência de commit. Arquivos de pesquisa não comprovam treinamento neural nem capacidade operacional sem consumo e validação.


<!-- reading-section: author-biography-metadata -->
## Biography metadata / Metadados da biografia

A regra obrigatória standard-biography-metadata (2026-12-06) supera orientações anteriores de ícone opcional e cópia de ícones de linguagem por projeto. Persistir id/name, summary localizado, primary_language, representative_language, icon e language_analysis determinístico no frontmatter existente. Assets compartilhados autorizados ficam em recovery/icon-assets e são resolvidos por recovery/project-icons.json. Preservar arte explícita e paridade técnica bilíngue. O padrão canônico e o template executável definem o contrato; backend/frontend consomem valores persistidos offline.


<!-- reading-section: author-image-formats -->
Criação/importação/persistência de imagens segue standard-image-formats: estáticas WebP, animadas GIF, com validação real de formato e transparência. Usar o fluxo determinístico de imagens, preservar originais e reutilizar assets compartilhados; o modelo não codifica binários.

Public snapshot: Engineering Library is independent MIT-licensed software. Confidential inputs, separately licensed models and private operational history are not automatically public training material.
