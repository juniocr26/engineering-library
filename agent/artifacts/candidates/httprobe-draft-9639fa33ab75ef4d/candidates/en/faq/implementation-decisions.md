# Technical questions and verification boundaries

[Português brasileiro](../../pt-br/faq/implementation-decisions.md)

<!-- reading-section: source-faq-implementation-decisions -->

> UNAPPROVED DEVELOPMENT DRAFT — advisory evaluation recorded separately.

The `main` function is the entry point of the program. It initializes the `concurrency` variable, which controls the number of concurrent workers, and the `probes` variable, which stores additional probe flags. The `main` function also initializes the `skipDefault` flag, which determines whether to skip the default probes, and the `to` variable, which sets the timeout in milliseconds. The `main` function then parses the command-line flags and creates an `http.Transport` object with the specified timeout and TLS configuration. It also creates an `http.Client` object with the `http.Transport` object and sets up the worker channels for HTTPS and HTTP probes.

The `main` function uses a `sync.WaitGroup` to wait for the completion of the worker channels. It then enters a loop where it receives probe flags from the `probes` channel and checks if the probe is listening using the `isListening` function. If the probe is listening, it sends the probe URL to the `output` channel. The `main` function also handles errors and timeouts, and it uses the `http.Transport` object to make HTTP requests. The `main` function returns the probe URLs in the `output` channel.

## Source references

- `main.go:149-208` — SHA-256 `588cd82fca536a8437ca4df11fe00f7bd16c5b39146b8eedf5d4c1e37e06346d`
- `main.go:209-211` — SHA-256 `460a81a4d9554c9583b698b5ffdba9b226559c2dfff2f61386dc754e78645486`
- `main.go:213-234` — SHA-256 `70f9982030746630cbc9701671d42599500568dfc7c17ff00755216028fe66fb`
- `go.mod:1-3` — SHA-256 `e95be53098e2bcfb957e9c31283803806ba8c465de81607cf474e58caf190952`
- `main.go:1-28` — SHA-256 `ff77ebecb80e82c61009cc41e43bf8a7b89dbe2efeb791f4fe993b1f26609c48`
- `main.go:29-88` — SHA-256 `0fe58b8cab0dd031a5d152e9a5ef31c9e0c6444e0c5e5ef6724b041d7f582d43`
- `main.go:89-148` — SHA-256 `5b33d7a8db2080f1dd65d52943f45a1b9e5058ae48082bbc4c50ae729a3731de`
