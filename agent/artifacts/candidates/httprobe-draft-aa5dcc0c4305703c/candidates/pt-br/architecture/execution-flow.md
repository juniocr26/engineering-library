# Arquitetura e fluxo de execução

[English](../../en/architecture/execution-flow.md)

<!-- reading-section: source-architecture-execution-flow -->

> RASCUNHO DE DESENVOLVIMENTO NÃO APROVADO — avaliação consultiva registrada separadamente.

A função `main` é o ponto de entrada do programa. Ela inicializa vários parâmetros e variáveis, como nível de concorrência, probes e tempo de espera. A função `main` então cria um cliente HTTP com um transporte personalizado e configura canais para enviar e receber URLs. O programa então espera por entrada do usuário, lê o domínio e envia-o para o cliente HTTP para verificação. O programa então espera por saída do cliente HTTP e imprime os resultados.

A função `main` usa uma combinação de parâmetros e variáveis para controlar seu comportamento. O parâmetro `concorrência` determina o número de trabalhadores usados para verificar o domínio. O parâmetro `probes` permite ao usuário adicionar URLs de probe adicionais. O parâmetro `tempo` estabelece o tempo máximo permitido para o processo de verificação. O programa usa um transporte personalizado para verificar o domínio e envia os resultados para o canal de saída. O programa também usa um `WaitGroup` para esperar pela conclusão do processo de verificação.

## Referências de código

- `main.go:29-88` — SHA-256 `0fe58b8cab0dd031a5d152e9a5ef31c9e0c6444e0c5e5ef6724b041d7f582d43`
- `main.go:89-148` — SHA-256 `5b33d7a8db2080f1dd65d52943f45a1b9e5058ae48082bbc4c50ae729a3731de`
- `main.go:149-208` — SHA-256 `588cd82fca536a8437ca4df11fe00f7bd16c5b39146b8eedf5d4c1e37e06346d`
- `main.go:209-211` — SHA-256 `460a81a4d9554c9583b698b5ffdba9b226559c2dfff2f61386dc754e78645486`
- `main.go:213-234` — SHA-256 `70f9982030746630cbc9701671d42599500568dfc7c17ff00755216028fe66fb`
- `go.mod:1-3` — SHA-256 `e95be53098e2bcfb957e9c31283803806ba8c465de81607cf474e58caf190952`
- `main.go:1-28` — SHA-256 `ff77ebecb80e82c61009cc41e43bf8a7b89dbe2efeb791f4fe993b1f26609c48`
