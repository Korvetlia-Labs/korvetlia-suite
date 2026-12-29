# uol-hardware

A fonte canônica do crate `uol-hardware` está no repositório independente e privado
`korvetlia-suite-license-manager` (workspace Rust). O produto `korvetlia-suite`
não duplica o código-fonte administrativo nem o License Manager; ele recebe apenas
os artefatos de cliente (UOL Agent e adaptadores) via `02_BUILD/packages/`.

- Contrato de protocolo e formatos: `01_PRODUCAO/UOL_LICENSING/docs/UOL-PROTOCOLO.md`
- Esquemas JSON: `01_PRODUCAO/UOL_LICENSING/schemas/`
- Adaptadores de planilha: `01_PRODUCAO/UOL_LICENSING/integrations/`
