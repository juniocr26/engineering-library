# Engineering Library

> Engineering Library é uma iniciativa de código aberto voltada à educação em engenharia de software, ao compartilhamento de conhecimento técnico e à documentação assistida por IA com base em evidências. A publicação como código aberto ainda não foi liberada juridicamente: o `LICENSE` raiz atual é um aviso proprietário restritivo, não uma licença de código aberto, e está identificado como rascunho sujeito a revisão e sem validação jurídica.

[Documentação em português](docs/engineering-library/pt-br/index.md) · [English](README.md)

## Situação de código aberto e contribuições

O objetivo do projeto é apoiar estudo, uso, modificação, redistribuição e contribuições da comunidade. Esses objetivos não substituem o `LICENSE` raiz vigente: até que o proprietário aprove uma substituição e confirme titularidade e direitos de terceiros, não trate o código ou a documentação do projeto como disponíveis sob uma licença de código aberto. Esta página não concede licença nem implica um selo de licença.

O projeto reúne educação em engenharia de software, compartilhamento técnico, backend Rails/PostgreSQL, frontend Next.js/TypeScript, agentes locais de IA, MakeDocs, análise de código-fonte, orquestração de agentes, gerenciamento de contexto, avaliação de modelos e experimentação reproduzível. Alguns fluxos continuam experimentais; a documentação gerada é um rascunho que exige revisão factual e bilíngue. Inferência, engenharia de prompts, enriquecimento de conhecimento, avaliação e melhorias de agentes não são fine-tuning neural. O repositório não comprova fine-tuning de pesos ou adapters.

As políticas de contribuição e revisão ainda não foram formalizadas em `CONTRIBUTING.md`. Quando os recursos de issues e pull requests do repositório estiverem disponíveis, use-os para relatar bugs reproduzíveis ou propor mudanças delimitadas; não presuma prazo de revisão nem aceitação. Inclua evidências e validação pertinentes, mantenha alinhadas as documentações em inglês e português brasileiro e registre modelo/tag de pesquisa, licença, configuração, procedência dos dados, método de avaliação e checksums. Preserve avisos e restrições de terceiros. Não envie credenciais, dados pessoais ou de produção, código-fonte confidencial ou material sem permissão de redistribuição. Artefatos externos e textos gerados que contenham material de terceiros não são relicenciados pela licença raiz do projeto.

Antes de qualquer publicação, cada dependência, trecho de código-fonte, dataset, modelo, checkpoint, asset e documento gerado precisa ser revisado segundo seus próprios termos aplicáveis. Pesos publicamente acessíveis não são necessariamente de código aberto, e a intenção de tornar o projeto aberto não autoriza redistribuir material de terceiros.

## Implementação atual

Engineering Library reúne leitor de livros Markdown bilíngues, catálogo, anotações compartilhadas PostgreSQL e elaboração local de documentação com Ollama. Next.js lê capítulos e consulta Rails para metadados, notas, destaques, marcadores e gerenciamento protegido em desenvolvimento. Um adapter POSIX supervisionado no host resolve referências relativas cadastradas e publica rascunhos aceitos na biblioteca e na documentação original.

MakeDocs está operacional. Seus resumos limitados continuam como rascunhos sujeitos a revisão factual e bilíngue; publicação bem-sucedida não comprova qualidade desejada, aceitação integral do projeto ou fine-tuning neural. Uma futura campanha de qualidade é separada da operação normal.

## Instalação e ciclo operacional

Use Docker com Compose e Python 3.10+ no host POSIX. Node.js, Ruby, Rails e clientes de banco executam nos containers. No Windows use WSL2 integrado ao Docker; PowerShell nativo não executa o adapter atual. Execute na raiz deste checkout:

```sh
# Preserva .env existente; gera credenciais privadas somente se ausente.
# Inicia o supervisor obrigatório no host e os serviços Compose existentes.
python3 -B tools/init_dev_env.py up -d --build --wait --wait-timeout 600
# Frontend: http://127.0.0.1:3099
# Health do backend: http://127.0.0.1:3098/up
python3 -B tools/init_dev_env.py status
python3 -B tools/init_dev_env.py stop
python3 -B tools/init_dev_env.py up -d
python3 -B tools/init_dev_env.py restart
python3 -B tools/init_dev_env.py down
```

O startup executa preparação do banco e sincronização do catálogo Rails. Revise migrations antes de upgrades. Compose sozinho não inicializa o supervisor. O desligamento preserva `.dockerized-postgres/`, `ollama/`, recursos do agente e recuperação privada MakeDocs; prune, resets e exclusão de estado não são limpeza rotineira. Editar `.env` não troca credenciais de inicialização de banco existente.

O stack padrão contém frontend, backend, PostgreSQL 18 e Ollama fixado. Portas padrão 3099/3098/5499 são loopback; Ollama não publica porta no host. `/up` verifica Rails e adapter obrigatório, não qualidade semântica ou disponibilidade integral de banco/modelo. Anotações são compartilhadas na instalação; não existem contas pessoais.

## Ciclo dos projetos

Cadastre no frontend uma referência como `../example-project`, relativa ao checkout da biblioteca no host. O cadastro verifica identidade e inicializa metadados sem inferência; repetição equivalente é idempotente. Relocação exige identidade correspondente, origem anterior ausente e ausência de ambiguidades. Remoção preserva código/documentação manual originais e arquiva conteúdo elegível da biblioteca para recuperação/recadastro.

Sequência esperada: cadastrar → gerar → atualizar → remover cadastro → cadastrar novamente → gerar novamente. Ausência de `docs/` original é suportada; a publicação cria diretórios. UI e CLI padrão usam `Documentation::Command`. Geração escreve dados: execute apenas para projeto cadastrado especificamente autorizado, por exemplo `docker compose exec -T backend make docs DOCS_ARGS='--project example-project'`. Entrega pendente, conflitos e journals devem ser tratados pelo fluxo documentado, não excluídos.

## Documentação técnica

- [Arquitetura, integração e mapa de código](docs/engineering-library/pt-br/architecture/current-implementation.md)
- [Decisões arquiteturais e limites atuais](docs/engineering-library/pt-br/architecture/decisions.md)
- [Desenvolvimento, Docker e comandos](docs/engineering-library/pt-br/guides/application-development.md)
- [Filesystem do host, publicação e recuperação](docs/engineering-library/pt-br/operations/runtime-and-recovery.md)
- [Variáveis de ambiente e configuração](docs/engineering-library/pt-br/env/index.md)
- [MakeDocs, recursos do agente e avaliação](docs/engineering-library/pt-br/training/local-documentation-command.md)
- [FAQ técnica](docs/engineering-library/pt-br/faq/index.md)
- [Leitor e referências aprovadas de código](docs/engineering-library/pt-br/guides/book-frontend.md)

Revisão atual: 26/11/2026, referência de implementação `246f58be`. Auditorias e relatórios datados permanecem históricos. Esta consolidação não executou geração, treinamento, preparação de banco ou novo teste de aceitação do ciclo. Referências históricas ao repositório privado e artefatos existentes de agente/recuperação são preservados.
