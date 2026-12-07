# Usage and verification guide

[Português brasileiro](../../pt-br/guides/source-workflow.md)

<!-- reading-section: source-guides-source-workflow -->

> UNAPPROVED DEVELOPMENT DRAFT — advisory evaluation recorded separately.

The httprobe command accepts a list of domains on stdin and probes for working http and https servers. The command uses a worker-based approach to concurrently probe each domain, allowing for efficient testing of multiple domains in parallel. The command's configuration is controlled through the use of flags, which can be set to customize the probing behavior. For example, the `--prefer-https` flag can be used to prioritize https probes over http probes. The command's output is a list of domains that have working http or https servers, which can be useful for identifying potential vulnerabilities or testing the reachability of domains.

The httprobe command uses a combination of http and https probes to test the reachability of domains. The command's decision to use http or https probes is determined by the `--prefer-https` flag, which can be set to prioritize https probes over http probes. If the `--prefer-https` flag is not set, the command will use both http and https probes. The command's behavior is limited by the availability of the `http.Client` and `tls.Config` types, which are used to configure the http client and TLS configuration, respectively. The command's output is a list of domains that have working http or https servers, which can be useful for identifying potential vulnerabilities or testing the reachability of domains.

## Source references

- `main.go:1-211` — SHA-256 `0a1698aa428638a82693483c2cf268d4293dd5f055c957bfb4d84f25f78c5ff3`
- `main.go:213-234` — SHA-256 `70f9982030746630cbc9701671d42599500568dfc7c17ff00755216028fe66fb`
- `go.mod:1-3` — SHA-256 `e95be53098e2bcfb957e9c31283803806ba8c465de81607cf474e58caf190952`
- `README.md:1-4` — SHA-256 `dee28625c6d6187c9daf31dc8d8e72c0c197a460e6f820abed29f4531ec1b76e`
- `README.md:11-28` — SHA-256 `0834cf7060c8f1809711c357fc709697255c5d27d24cb2675da5fd8eff9725a1`
