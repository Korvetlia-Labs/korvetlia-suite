# ESTRUTURA UOL NO PRODUTO (LADO CLIENTE)

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

Esta pasta contém apenas o **lado cliente** do licenciamento. O aplicativo
administrativo **KORVETLIA SUITE LICENSE MANAGER** (UOL Core, Storage, Protocol,
Hardware, banco SQLite, UI, chaves privadas) vive em repositório Git próprio e
privado: `$HOME/Documentos/Projetos/Korvetlia Suite/korvetlia-suite-license-manager`.

## Conteúdo

| Caminho | Conteúdo |
|---|---|
| `integrations/excel/KORVETLIA_UOL.bas` + README | Adaptador VBA que executa `uol-agent status --product korvetlia-suite --format kv` e atualiza a aba `LICENCA` |
| `integrations/libreoffice/KORVETLIA_UOL.bas` + README | Adaptador LibreOffice Basic com a mesma função |
| `schemas/` | JSON Schemas dos formatos UOL (`.uolreq`, `.uollic`, `.uolstate`, `.uolbackup`, `.uolreport`, keyring) e schema SQLite administrativo (referência) |
| `keys/README.md` | Procedimento de chaves (nenhuma chave privada; pública de produção gerada fora do repositório) |
| `docs/UOL-PROTOCOLO.md` | Protocolo consolidado (cópia do contrato técnico) |
| `docs/UOL-ESPECIFICACAO-AUSENTE.md` | Registro da ausência da especificação externa |
| `tests/README.md` | Como testar o fluxo cliente com o Agent e o License Manager |
| `apps/license-master/README.md` | Aponta para o repositório independente do License Manager |
| `crates/*/README.md` | Apontam para a fonte canônica no repositório do License Manager |

## Regra de ouro

Nenhuma chave privada, banco administrativo, credencial ou dado real de cliente
pode existir nesta pasta ou no pacote comercial. O pacote do cliente contém, no
máximo, o `uol-agent` (binário), keyring público e adaptadores.
