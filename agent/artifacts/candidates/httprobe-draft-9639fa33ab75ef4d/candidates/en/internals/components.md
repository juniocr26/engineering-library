# Component contracts and decisions

[Português brasileiro](../../pt-br/internals/components.md)

<!-- reading-section: source-internals-components -->

> UNAPPROVED DEVELOPMENT DRAFT — advisory evaluation recorded separately.

The `main` function is the entry point of the program. It initializes the `concurrency` variable, which controls the number of concurrent requests sent to the probe server. The `probes` variable is used to store additional probe flags, and the `skipDefault` flag is used to skip the default probes (http:80 and https:443). The `method` variable is used to specify the HTTP method to use for the requests. The program then creates an `http.Client` instance with the specified transport settings and makes requests to the probe server using the `isListening` function.

The `isListening` function checks if a given URL is listening on a specific port. It creates an HTTP request with the specified URL and method, and then checks if the request is successful. If the request is successful, it returns `true`. If the request fails, it returns `false`. The function also sets the `Connection` header to `close` and sets the `Close` property of the request to `true`. The function is used to determine if a URL is listening on a specific port, and it is called for each URL in the `httpsURLs` and `httpURLs` channels.

## Source references

- `main.go:89-148` — SHA-256 `5b33d7a8db2080f1dd65d52943f45a1b9e5058ae48082bbc4c50ae729a3731de`
- `main.go:149-208` — SHA-256 `588cd82fca536a8437ca4df11fe00f7bd16c5b39146b8eedf5d4c1e37e06346d`
- `main.go:209-211` — SHA-256 `460a81a4d9554c9583b698b5ffdba9b226559c2dfff2f61386dc754e78645486`
- `main.go:213-234` — SHA-256 `70f9982030746630cbc9701671d42599500568dfc7c17ff00755216028fe66fb`
- `go.mod:1-3` — SHA-256 `e95be53098e2bcfb957e9c31283803806ba8c465de81607cf474e58caf190952`
- `main.go:1-28` — SHA-256 `ff77ebecb80e82c61009cc41e43bf8a7b89dbe2efeb791f4fe993b1f26609c48`
- `main.go:29-88` — SHA-256 `0fe58b8cab0dd031a5d152e9a5ef31c9e0c6444e0c5e5ef6724b041d7f582d43`
