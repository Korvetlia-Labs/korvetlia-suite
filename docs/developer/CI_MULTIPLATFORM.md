# CI Multiplataforma — Visão Geral

Índice rápido (detalhes nos documentos irmãos):

- **Matriz detalhada de builds/runners/artefatos**: `CI_BUILD_MATRIX.md`
- **Arquiteturas x86_64 + ARM64**: `ARCHITECTURE_MATRIX.md`, `ARM64_SUPPORT.md`
- **Compatibilidade de dependências por arch**: `DEPENDENCY_ARCHITECTURE_AUDIT.md`
- **Segredos e assinatura**: `CI_SECRETS.md`
- **Compatibilidade de plataformas (resumo)**: `PLATFORM_COMPATIBILITY.md`
- **Licenciamento no CI**: `LICENSING_CI.md`

Princípios: runners oficiais por plataforma/arquitetura; testes nativos
em cada runner; artefatos privados com checksums; falhas visíveis (sem
mascarar com continue-on-error); nenhuma release pública automática.
