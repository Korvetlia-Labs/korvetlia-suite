# Testes do fluxo cliente UOL (produto)

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

Os testes criptográficos e administrativos completos ficam no repositório do License Manager (`cargo test --workspace` — 124 testes; `scripts/smoke-e2e.sh` — 30 verificações).

## Teste manual/CLI do lado cliente (desktop Linux/Windows)

Pré-requisitos: binário `uol-agent` compilado a partir do repositório do License Manager; um keyring público de desenvolvimento (`--keyring`) e uma licença emitida pelo License Manager (ou pelo script de smoke).

```bash
# 1) Gerar solicitação (o e-mail/titular são fictícios)
uol-agent request --product korvetlia-suite --name "Titular Teste" --email "titular@exemplo.invalid" --out /tmp/teste.uolreq

# 2) No License Manager (administrativo), importar/emitir a licença para o fingerprint da solicitação
#    e salvar /tmp/teste.uollic

# 3) Ativar e conferir status
uol-agent activate /tmp/teste.uollic --product korvetlia-suite --keyring /caminho/keyring-dev.json --store /tmp/uol-store-teste
uol-agent status --product korvetlia-suite --format kv --store /tmp/uol-store-teste --keyring /caminho/keyring-dev.json
uol-agent status --product korvetlia-suite --json --store /tmp/uol-store-teste --keyring /caminho/keyring-dev.json
```

Resultado esperado no formato `kv`: `LIC_ESTADO=ACTIVE`, `LIC_VALIDO=SIM`, `LIC_PRODUTO=korvetlia-suite`, `LIC_ID=...`, `LIC_TITULAR=...`, `LIC_VALIDADE=PERPETUA`, `LIC_CHAVE=key_...`, `LIC_DISPOSITIVO=<64 hex>`, `LIC_MENSAGEM=...`, `LIC_VERIFICADO_EM=...`.

## Teste dos adaptadores de planilha

Não executado em runtime neste ambiente (sem Excel; Basic não executado). Passos manuais:
1. Abra o workbook (cópia) com macros habilitadas e importe o módulo `KORVETLIA_UOL.bas`.
2. Execute `UOL_VerificarLicenca`.
3. Confira a aba `LICENCA` (células C6:C16): os valores devem refletir o `uol-agent status --format kv`.
4. Teste negativo: renomeie temporariamente o Agent ou desinstale-o e execute novamente; o painel deve exibir `NÃO VERIFICADO`/`ERRO` com mensagem, sem travar a planilha.

Os testes automatizados já executados no produto (fora do runtime de macros) cobrem: presença da aba `LICENCA`, intervalos nomeados `LIC_*`, instruções de ativação, limites em modo compatibilidade e ausência de chaves privadas/URLs externas no workbook.
