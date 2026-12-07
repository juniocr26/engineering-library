# Questões técnicas e limites de verificação

[English](../../en/faq/implementation-decisions.md)

<!-- reading-section: source-faq-implementation-decisions -->

> RASCUNHO DE DESENVOLVIMENTO NÃO APROVADO — avaliação consultiva registrada separadamente.

A função `main` é o ponto de entrada do programa. Ela inicializa a variável `concurrency`, que controla o número de trabalhadores concorrentes, e a variável `probes`, que armazena flags de probe adicionais. A função `main` também inicializa a flag `skipDefault`, que determina se deve-se saltar os probes padrão, e a variável `to`, que define o tempo de espera em milisegundos. A função `main` então lida com as bandeiras de comando e cria um objeto `http.Transport` com o tempo de espera e configuração de TLS especificados. Ela também cria um objeto `http.Client` com o objeto `http.Transport` e configura os canais de trabalhadores para probes de HTTPS e HTTP.

A função `main` usa um `sync.WaitGroup` para esperar pela conclusão dos canais de trabalhadores. Em seguida, ela entra em um loop onde ela recebe flags de probe do canal `probes` e verifica se o probe está ouvindo usando a função `isListening`. Se o probe está ouvindo, ela envia o URL do probe para o canal `output`. A função `main` também lidam com erros e timeouts, e ela usa o objeto `http.Transport` para fazer requisições HTTP. A função `main` retorna os URLs de probe no canal `output`.

## Referências de código

- `main.go:149-208` — SHA-256 `588cd82fca536a8437ca4df11fe00f7bd16c5b39146b8eedf5d4c1e37e06346d`
- `main.go:209-211` — SHA-256 `460a81a4d9554c9583b698b5ffdba9b226559c2dfff2f61386dc754e78645486`
- `main.go:213-234` — SHA-256 `70f9982030746630cbc9701671d42599500568dfc7c17ff00755216028fe66fb`
- `go.mod:1-3` — SHA-256 `e95be53098e2bcfb957e9c31283803806ba8c465de81607cf474e58caf190952`
- `main.go:1-28` — SHA-256 `ff77ebecb80e82c61009cc41e43bf8a7b89dbe2efeb791f4fe993b1f26609c48`
- `main.go:29-88` — SHA-256 `0fe58b8cab0dd031a5d152e9a5ef31c9e0c6444e0c5e5ef6724b041d7f582d43`
- `main.go:89-148` — SHA-256 `5b33d7a8db2080f1dd65d52943f45a1b9e5058ae48082bbc4c50ae729a3731de`
