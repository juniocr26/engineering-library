# Contratos e decisões dos componentes

> RASCUNHO DE DESENVOLVIMENTO NÃO APROVADO — avaliação consultiva registrada separadamente.

A classe CatalogPresenter é responsável por gerar uma página de catálogo com base no projeto e idioma fornecidos. O método `call` recebe um slug de projeto e um idioma como entrada e retorna um hash contendo os detalhes do projeto, incluindo seu ID, slug, nome e descrição. Se o arquivo JSON de catálogo existir, o método chama a classe `Sync` para obter os dados do projeto. O método então ordena os projetos pelo seu nome de exibição e ID estável, e retorna os primeiros `SIZE` projetos junto com suas informações de paginagem.

O método `call` tem várias condições que determinam seu comportamento:

* Se o arquivo JSON de catálogo existir, o método chama a classe `Sync` para obter os dados do projeto.

* Se os dados do projeto estiverem disponíveis, o método retorna os detalhes do projeto, incluindo seu ID, slug, nome e descrição.

* Se os dados do projeto não estiverem disponíveis, o método retorna um hash vazio.

O método `call` tem várias limitações:

* Não trata casos onde os dados do projeto não estiverem disponíveis.

* Não trata casos onde o arquivo JSON de catálogo não existir.

* Não trata casos onde os dados do projeto estiverem corrompidos.

* Não trata casos onde os dados do projeto não estejam no formato esperado.

A classe CatalogPresenter usa várias importantes ramificações e limitações, incluindo:

* A condição `Files.root.join('.catalog.json').exist?`, que verifica se o arquivo JSON de catálogo existe.

* A condição `Files.root.join('.catalog.json').symlink?`, que verifica se o arquivo JSON de catálogo é um link.

* A expressão `total.to_f / SIZE`, se a divisão

## Referências de código

- `backend/app/services/catalog/page.rb:14-15` — SHA-256 `28642d05826a185fe353b10ad9489863f19bc69b658ada169536c28cc1e6262b`
- `backend/app/services/catalog/presenter.rb:1-2` — SHA-256 `169c7b727ab62505b4cd046bee2721f646dd34c6e0aca36815357d797275dadd`
- `backend/app/services/catalog/presenter.rb:3-12` — SHA-256 `a235c8e8c82e6ac47608f194945e1a79091d2df5a767ae7b08523520b1c3e79a`
- `backend/app/services/catalog/presenter.rb:13-14` — SHA-256 `28642d05826a185fe353b10ad9489863f19bc69b658ada169536c28cc1e6262b`
- `backend/app/services/catalog/page.rb:1-3` — SHA-256 `4131affff067808024b7733c05fd3b174d774943a13525ad0fbed174d37e2e25`
- `backend/app/services/catalog/page.rb:4-13` — SHA-256 `1f1051a0129a54b97f1bf1c24e1f40bcc6f6617b7f1fc73192427e9b2143c4b1`
