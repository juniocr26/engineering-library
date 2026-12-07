# Arquitetura e fluxo de execução

> RASCUNHO DE DESENVOLVIMENTO NÃO APROVADO — avaliação consultiva registrada separadamente.

A service de catálogo fornece dois pontos de entrada principais: `Catalog::Sync.call` e `Catalog::Presenter.call`. A classe `Sync` é responsável por sincronizar os dados do catálogo com o sistema de arquivos, enquanto a classe `Presenter` é responsçvel por gerar os dados do catálogo para um projeto e uma linguagem. A classe `Sync` recebe um parámetro `value`, que é usado para determinar o número de páginas a retornar. A classe `Presenter` recebe um parémetro `project` e `language`, e retorna um dicionário contendo os dados do projeto, incluindo seu ID, slug, nome e descriçó. A classe `Presenter` também retorna um dicionário contendo os dados de métricas do projeto, incluindo seu referçó de navegador e categorias. A classe `Sync` retorna um dicionário contendo os dados do catálogo, incluindo o número de páginas, a página atual e o total número de projetos. A classe `Presenter` retorna um dicionário contendo os dados do projeto, incluindo seu ID, slug, nome e descriçó, como bem como os dados de métricas do projeto. A classe `Sync` tem uma limitação de que apenas os projetos existentes no sistema de arquivos âo retornados, enquanto a classe `Presenter` tem uma limitação de que apenas os projetos com um referçó de navegador válido âo retornados. A classe `Sync` tem uma limitação de que apenas os projetos com métricas válidas âo retornados, enquanto a classe `Presenter` tem uma limitação de que apenas os projetos com categorias válidas âo retornados. A classe `Sync` retorna um erro se o sistema de arquivos não existir ou se os dados do catálogo não estiverem disponíveis, mentre`

## Referências de código

- `backend/app/services/catalog/page.rb:4-13` — SHA-256 `1f1051a0129a54b97f1bf1c24e1f40bcc6f6617b7f1fc73192427e9b2143c4b1`
- `backend/app/services/catalog/page.rb:14-15` — SHA-256 `28642d05826a185fe353b10ad9489863f19bc69b658ada169536c28cc1e6262b`
- `backend/app/services/catalog/presenter.rb:1-2` — SHA-256 `169c7b727ab62505b4cd046bee2721f646dd34c6e0aca36815357d797275dadd`
- `backend/app/services/catalog/presenter.rb:3-12` — SHA-256 `a235c8e8c82e6ac47608f194945e1a79091d2df5a767ae7b08523520b1c3e79a`
- `backend/app/services/catalog/presenter.rb:13-14` — SHA-256 `28642d05826a185fe353b10ad9489863f19bc69b658ada169536c28cc1e6262b`
- `backend/app/services/catalog/page.rb:1-3` — SHA-256 `4131affff067808024b7733c05fd3b174d774943a13525ad0fbed174d37e2e25`
