# Guia de uso e verificação

[English](../../en/guides/source-workflow.md)

<!-- reading-section: source-guides-source-workflow -->

> RASCUNHO DE DESENVOLVIMENTO NÃO APROVADO — avaliação consultiva registrada separadamente.

O comando httprobe aceita uma lista de domínios no stdin e proba para servidores http e https funcionais. O comando utiliza um enfoque baseado em trabalhadores para provar cada domínio em paralelo, permitindo uma teste eficiente de vários domínios em paralelo. A configuração do comando é controlada por meio de flags, que podem ser configurados para personalizar o comportamento de procura. Por exemplo, o flag `--prefer-https` pode ser usado para priorizar provas https sobre provas http. O comando de saída é uma lista de domínios que têm servidores http ou https funcionais, que pode ser útil para identificar potenciais vulnerabilidades ou testar a disponibilidade de domínios.

O comando httprobe utiliza uma combinação de provas http e https para testar a disponibilidade de domínios. A decisão de usar provas http ou https é determinada pelo flag `--prefer-https`, que pode ser configurado para priorizar provas https sobre provas http. Se o flag `--prefer-https` não for configurado, o comando utilizará tanto provas http quanto provas https. O comportamento do comando está limitado pela disponibilidade dos tipos `http.Client` e `tls.Config`, que são usados para configurar o cliente HTTP e a configuração TLS, respectivamente. O comando de saída é uma lista de domínios que têm servidores http ou https funcionais, que pode ser útil para identificar potenciais vulnerabilidades ou testar a disponibilidade de domínios.

## Referências de código

- `main.go:1-211` — SHA-256 `0a1698aa428638a82693483c2cf268d4293dd5f055c957bfb4d84f25f78c5ff3`
- `main.go:213-234` — SHA-256 `70f9982030746630cbc9701671d42599500568dfc7c17ff00755216028fe66fb`
- `go.mod:1-3` — SHA-256 `e95be53098e2bcfb957e9c31283803806ba8c465de81607cf474e58caf190952`
- `README.md:1-4` — SHA-256 `dee28625c6d6187c9daf31dc8d8e72c0c197a460e6f820abed29f4531ec1b76e`
- `README.md:11-28` — SHA-256 `0834cf7060c8f1809711c357fc709697255c5d27d24cb2675da5fd8eff9725a1`
