---
id: engineering-library
name: Engineering Library
summary: Plataforma independente de conhecimento de engenharia de código aberto com leitor
  bilíngue de livros Markdown e agente local de documentação, sob licença MIT.
primary_language: Ruby
representative_language: Ruby
icon: language:Ruby
language_analysis:
  language: Ruby
  reliable: true
  primary_language: Ruby
  representative_language: Ruby
  distribution:
    Ruby: 60.0139
    Python: 11.8461
    TypeScript: 28.14
  source_lines:
    Ruby: 6895
    Python: 1361
    TypeScript: 3233
  scores:
    Ruby: 8618.75
    Python: 1401.75
    TypeScript: 3233.0
  backend_weight: 1.25
  method: nonblank noncomment production source lines; lexical approximation v2
  exclusions:
  - ".git"
  - ".next"
  - ".venv"
  - __pycache__
  - agent
  - bin
  - build
  - config
  - coverage
  - dist
  - docker
  - docs
  - fixtures
  - generated
  - infra
  - log
  - logs
  - migrations
  - node_modules
  - obj
  - scripts
  - spec
  - storage
  - target
  - test
  - tests
  - tmp
  - tools
  - vendor
  - venv
  limitations: Lexical approximation, not a compiler; docstrings and mixed templates
    count as container language; ambiguous roles use other at 1.0; ties use language
    name; third-party banner detection is heuristic. Source-only, no execution.
  exclusion_rules:
  - generated headers
  - minified/config/declaration/test filenames
  - recognized third-party library banners
  - identical resources/public build copies
  fallback: null
  analyzer_sha256: 0eb20b5ac7d16b607193f59c412b58a356fa73b23513ebcdbb593f054f0ea5a5
  source_revision: 8497ed5a31eb3b4e12e6b7e8f4973aa15ecd877b
  scope: complete local safe implementation inventory; files over 1 MiB omitted
  omitted: []
  file_count: 128
  source_inventory_sha256: 16e8778c3b3148f429016f9eb21a3534204b0d306a90f4df0ba046ada32f0f71
  role_source_lines:
    backend: 7058
    other: 1198
    frontend: 3233
---

Engineering Library é uma plataforma independente de código aberto para conhecimento de engenharia, sob a licença MIT (SPDX: `MIT`). Reúne leitor bilíngue de livros Markdown, catálogo por projeto, anotações compartilhadas e fluxos locais de documentação assistida por IA. Materiais de terceiros mantêm suas próprias licenças e exigências de atribuição.
