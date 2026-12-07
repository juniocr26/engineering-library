# Engineering Library

> Plataforma independente de código aberto para documentação técnica por projeto e organização de conhecimento de engenharia. O software Engineering Library e sua documentação própria estão disponíveis sob a licença MIT (SPDX: `MIT`).

[Documentação em português](docs/engineering-library/pt-br/index.md) · [English](README.md)

## Implementação atual

Engineering Library reúne leitor de livros Markdown bilíngues, catálogo, anotações compartilhadas PostgreSQL e elaboração local de documentação com Ollama. Next.js lê capítulos e consulta Rails para metadados, notas, destaques, marcadores e gerenciamento protegido em desenvolvimento. Um adaptador POSIX supervisionado no host resolve referências relativas cadastradas, coordena ownership AI sob demanda e protege a publicação externa separadamente autorizada.

MakeDocs está operacional. O fluxo padrão de projeto persiste/entrega progressivamente biografia e capítulos técnicos bilíngues antes da avaliação consultiva. Rejeição ou timeout não removem Markdown entregue; revisão humana e publicação externa permanecem separadas. Resumo limitado é escopo explícito legado/de pesquisa. Entrega bem-sucedida não comprova qualidade desejada, aceite integral ou fine-tuning neural. Uma futura campanha de qualidade é separada da operação normal.

## Instalação e ciclo operacional

Use Docker com Compose e Python 3.10+ no host POSIX. Node.js, Ruby, Rails e clientes de banco executam nos containers. No Windows use WSL2 integrado ao Docker; PowerShell nativo não executa o adapter atual. Execute na raiz deste checkout:

```sh
# Preserva .env existente; gera credenciais privadas somente se ausente.
# Inicia o supervisor obrigatório no host e os serviços Compose existentes.
python3 -B tools/init_dev_env.py up -d --build --wait --wait-timeout 600
# Frontend: http://127.0.0.1:3199
# Health do backend: http://127.0.0.1:3198/up
python3 -B tools/init_dev_env.py status
python3 -B tools/init_dev_env.py stop
python3 -B tools/init_dev_env.py up -d
python3 -B tools/init_dev_env.py restart
python3 -B tools/init_dev_env.py down
```

O startup executa preparação do banco e sincronização do catálogo Rails. Revise migrations antes de upgrades. Compose sozinho não inicializa o supervisor. O desligamento preserva `.dockerized-postgres/`, `ollama/`, recursos do agente e recuperação privada MakeDocs; prune, resets e exclusão de estado não são limpeza rotineira. Editar `.env` não troca credenciais de inicialização de banco existente.

O projeto Compose público é `engineering-library-opensource`, com rede `engineering-library-opensource_default` e imagens da aplicação `engineering-library-opensource-backend:local` e `engineering-library-opensource-frontend:local`. Binds persistentes são resolvidos a partir deste checkout: `docs/`, `.dockerized-postgres/`, `agent/` e `ollama/`. Use a configuração local desta instalação; revise `COMPOSE_PROJECT_NAME`, `-p` na linha de comando, `COMPOSE_FILE` e mounts gerados antes de mutações. Veja a precedência e os limites de armazenamento no guia de desenvolvimento.

O stack padrão contém frontend, backend e PostgreSQL 18. Ollama fixado opera sob demanda no perfil `ai`, sem restart automático; MakeDocs inicia, verifica API/identidade e libera após o trabalho AI. Revisão humana pendente não o mantém ligado. Portas padrão 3199/3198/5599 são loopback; Ollama não publica porta no host. `/up` verifica catálogo/bios e informa disponibilidade do host separadamente; Ollama parado ou heartbeat ausente não tornam a leitura indisponível por si só. Health não comprova qualidade semântica nem disponibilidade integral de banco/modelo. Anotações são compartilhadas na instalação; não existem contas pessoais.

A inferência de chat textual dimensiona o contexto pelo prompt UTF-8 completo, orçamento de saída e margem de formatação, com piso de 4096 tokens e passos de 2048, até o teto existente `DOCS_CONTEXT_TOKENS` (padrão 16384). Requisições maiores ou não textuais mantêm a janela configurada; o adapter não recorta o conteúdo das mensagens. Isso reduz a alocação em runtime, não o tamanho da imagem nem a capacidade global do Docker. Consulte a capacidade com `docker info --format '{{.MemTotal}}'`. A referência testada tinha 8.321.515.520 bytes (7,75 GiB) de memória Docker; não é um padrão universal nem um mínimo comprovado. O padrão existente `llama3.2:3b` permanece; as alternativas avaliadas ficam preservadas com seus próprios locks de recuperação.

## Ciclo dos projetos

Cadastre no frontend uma referência como `../example-project`, relativa ao checkout da biblioteca no host. O cadastro verifica identidade e inicializa metadados sem inferência; repetição equivalente é idempotente. Relocação exige identidade correspondente, origem anterior ausente e ausência de ambiguidades. Remoção preserva código/documentação manual originais e arquiva conteúdo elegível da biblioteca para recuperação/recadastro.

Sequência esperada: cadastrar → gerar → atualizar → remover cadastro → cadastrar novamente → gerar novamente. Ausência de `docs/` original é suportada; entrega padrão é local, enquanto publicação separadamente autorizada cria diretórios originais. Remoção não inicia Ollama e preserva ícones compartilhados/modelos/histórico do agente. UI e CLI padrão usam `Documentation::Command`. Geração escreve dados: execute apenas para projeto cadastrado especificamente autorizado, por exemplo `docker compose exec -T backend make docs DOCS_ARGS='--project example-project'`. Entrega pendente, conflitos e journals devem ser tratados pelo fluxo documentado, não excluídos.

## Documentação técnica

- [Arquitetura, integração e mapa de código](docs/engineering-library/pt-br/architecture/current-implementation.md)
- [Decisões arquiteturais e limites atuais](docs/engineering-library/pt-br/architecture/decisions.md)
- [Desenvolvimento, Docker e comandos](docs/engineering-library/pt-br/guides/application-development.md)
- [Filesystem do host, publicação e recuperação](docs/engineering-library/pt-br/operations/runtime-and-recovery.md)
- [Variáveis de ambiente e configuração](docs/engineering-library/pt-br/env/index.md)
- [MakeDocs, recursos do agente e avaliação](docs/engineering-library/pt-br/training/local-documentation-command.md)
- [FAQ técnica](docs/engineering-library/pt-br/faq/index.md)
- [Leitor e referências aprovadas de código](docs/engineering-library/pt-br/guides/book-frontend.md)

Consolidação anterior da implementação: 2026-12-07, referência de código `e4289cd7`; a revisão anterior em `246f58be` permanece histórica. Auditorias e relatórios datados permanecem históricos. Esta consolidação não executou geração, treinamento, preparação de banco ou novo teste de aceitação do ciclo. A identidade pública, o licenciamento e as instruções de infraestrutura foram revisados no código `a3f2fdfb9632eb2043560d5062d1905140252880`. Artefatos existentes de agente/recuperação permanecem inalterados; esta tarefa documental não executou containers, geração ou treinamento.

## Licença e limites de distribuição

O software Engineering Library e sua documentação própria estão sob a [licença MIT](LICENSE). Identificador SPDX: `MIT`. Copyright (c) 2026 Júnio César Rosa. Preserve os avisos de copyright e permissão ao redistribuir cópias ou partes substanciais; o texto integral estabelece a exclusão de garantias.

Dependências, modelos, tokenizers, datasets, adaptadores, documentação externa, exemplos de código, imagens, ícones e fontes mantêm suas respectivas licenças, avisos de copyright e exigências de atribuição. A licença do projeto não os relicencia automaticamente. A fonte Great Vibes distribuída mantém SIL OFL 1.1; as skills de origem mantêm seu aviso MIT e copyright próprios. Os termos dos modelos precisam ser verificados por artefato, incluindo o aviso de pesquisa Qwen e o material de licença Llama preservados.

O catálogo atual contém somente Engineering Library. Inventários documentais históricos ainda citam outros projetos, e material identificador de fontes/pesquisa permanece em `agent/`; sua revisão de publicação está pendente. Sua presença não comprova aprovação para redistribuição pública. A aplicação não exige instalação privada, banco privado ou diretório de runtime compartilhado; reutilização seletiva de artefatos do agente exige revisão separada de compatibilidade, integridade, confidencialidade e redistribuição. Esta atualização documental não implementa sincronização automática.


## Recuperação dos artefatos desta distribuição

Os modelos são preservados como assets da Release `v1.0.0` deste mesmo repositório GitHub, em partes existentes de até 40.000.000 bytes. O catálogo `agent/recovery/publication-assets.json` registra URLs, caminhos locais, tamanhos e SHA-256. Baixe cada asset para seu caminho indicado e confira tamanho/hash antes de executar o mecanismo existente `python3 -B agent/recovery/bootstrap.py prepare`. Não sobrescreva um model store existente; para outro modelo, use seu lock e bundle com `agent/recovery/bundle.py restore`. Isso é recuperação offline, sem inferência ou treinamento.

Built with Llama. Os modelos mantêm suas licenças próprias; a MIT do projeto não os relicencia. Qwen2.5-Coder 3B é material separado para pesquisa/avaliação não comercial sob Qwen Research License, com acordo completo e NOTICE preservados; uso comercial exige autorização separada. Outros modelos têm as condições registradas no catálogo e em seus blobs de licença originais. Preservação e integridade não estabelecem qualidade, funcionamento de inferência ou treinamento concluído.
