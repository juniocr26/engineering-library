# Architecture and execution flow

[Português brasileiro](../../pt-br/architecture/execution-flow.md)

<!-- reading-section: source-architecture-execution-flow -->

> UNAPPROVED DEVELOPMENT DRAFT — advisory evaluation recorded separately.

The `main` function serves as the entry point for the program. It initializes various flags and variables, including concurrency, probes, and timeouts. The `main` function then creates an HTTP client with a custom transport and sets up channels for sending and receiving URLs. The program then waits for input from the user, reads the domain, and sends it to the HTTP client for verification. The program then waits for the output from the HTTP client and prints the results.

The `main` function uses a combination of flags and variables to control its behavior. The `concurrency` flag determines how many workers are used to verify the domain. The `probes` flag allows the user to add additional probe URLs. The `timeout` flag sets the maximum time allowed for the verification process. The program uses a custom transport to verify the domain and sends the results to the output channel. The program also uses a `WaitGroup` to wait for the completion of the verification process.

## Source references

- `main.go:29-88` — SHA-256 `0fe58b8cab0dd031a5d152e9a5ef31c9e0c6444e0c5e5ef6724b041d7f582d43`
- `main.go:89-148` — SHA-256 `5b33d7a8db2080f1dd65d52943f45a1b9e5058ae48082bbc4c50ae729a3731de`
- `main.go:149-208` — SHA-256 `588cd82fca536a8437ca4df11fe00f7bd16c5b39146b8eedf5d4c1e37e06346d`
- `main.go:209-211` — SHA-256 `460a81a4d9554c9583b698b5ffdba9b226559c2dfff2f61386dc754e78645486`
- `main.go:213-234` — SHA-256 `70f9982030746630cbc9701671d42599500568dfc7c17ff00755216028fe66fb`
- `go.mod:1-3` — SHA-256 `e95be53098e2bcfb957e9c31283803806ba8c465de81607cf474e58caf190952`
- `main.go:1-28` — SHA-256 `ff77ebecb80e82c61009cc41e43bf8a7b89dbe2efeb791f4fe993b1f26609c48`
