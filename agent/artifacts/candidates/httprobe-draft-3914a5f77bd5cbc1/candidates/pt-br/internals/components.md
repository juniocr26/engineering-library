# Contratos e decisões dos componentes

[English](../../en/internals/components.md)

<!-- reading-section: source-internals-components -->

> RASCUNHO DE DESENVOLVIMENTO NÃO APROVADO — avaliação consultiva registrada separadamente.

A função `main` é o ponto de entrada do programa. Ela inicializa a variável `concurrency`, que controla o número de solicitações concorrentes enviadas ao servidor de teste de probe. A variável `probes` é usada para armazenar flags de probe adicionais, e a variável `skipDefault` é usada para saltar os probes padrão (http:80 e https:443). A variável `method` é usada para especificar o método HTTP a ser usado para as solicitações. O programa então cria uma instância do cliente HTTP com as configurações de transporte especificadas e faz solicitações ao servidor de teste de probe usando a função `isListening`.

A função `isListening` verifica se uma URL específica está ouvindo em um determinado porto. Ela cria uma solicitação HTTP com a URL especificada e método, e então verifica se a solicitação é bem-sucedida. Se a solicitação for bem-sucedida, ela retorna `true`. Se a solicitação falhar, ela retorna `false`. A função também define o cabeçalho `Connection` para `close` e define a propriedade `Close` da solicitação para `true`. A função é usada para determinar se uma URL está ouvindo em um determinado porto, e ela é chamada para cada URL nos canais `httpsURLs` e `httpURLs`.

## Referências de código

- `main.go:89-148` — SHA-256 `5b33d7a8db2080f1dd65d52943f45a1b9e5058ae48082bbc4c50ae729a3731de`
- `main.go:149-208` — SHA-256 `588cd82fca536a8437ca4df11fe00f7bd16c5b39146b8eedf5d4c1e37e06346d`
- `main.go:209-211` — SHA-256 `460a81a4d9554c9583b698b5ffdba9b226559c2dfff2f61386dc754e78645486`
- `main.go:213-234` — SHA-256 `70f9982030746630cbc9701671d42599500568dfc7c17ff00755216028fe66fb`
- `go.mod:1-3` — SHA-256 `e95be53098e2bcfb957e9c31283803806ba8c465de81607cf474e58caf190952`
- `main.go:1-28` — SHA-256 `ff77ebecb80e82c61009cc41e43bf8a7b89dbe2efeb791f4fe993b1f26609c48`
- `main.go:29-88` — SHA-256 `0fe58b8cab0dd031a5d152e9a5ef31c9e0c6444e0c5e5ef6724b041d7f582d43`
