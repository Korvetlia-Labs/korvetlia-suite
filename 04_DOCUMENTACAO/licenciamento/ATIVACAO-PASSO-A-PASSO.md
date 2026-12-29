# ATIVAÇÃO PASSO A PASSO — UOL

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

> Necessário: computador desktop suportado (Windows ou Linux), UOL Agent instalado e keyring público confiável recebido do suporte.

## 1. Gerar a solicitação (.uolreq)

```bash
uol-agent request --product korvetlia-suite --product-version 1.0.0 \
  --name "Nome do Titular" --email "titular@exemplo.com" \
  --out minha-licenca.uolreq
```

Envie `minha-licenca.uolreq` para **jonathandebritolabs@gmail.com** (ou importe no License Manager, se você for o administrador). O arquivo contém apenas dados de titular, produto e fingerprint SHA-256 do dispositivo — sem IP/MAC.

## 2. Receber e ativar (.uollic)

```bash
uol-agent activate minha-licenca.uollic --product korvetlia-suite --keyring korvetlia-keyring.json
```

- Em caso de sucesso, o estado é salvo em `.uolstate` (diretório de dados local, permissão restrita).
- Códigos de saída: `0` sucesso; `2` licença inválida/não ativada; `3` uso incorreto; `4` I/O; `5` hardware/criptografia.
- Erros possíveis: assinatura inválida, produto incorreto, dispositivo diferente (`WRONG_DEVICE`), chave desconhecida (`UNKNOWN_KEY`), licença suspensa/revogada/expirada.

## 3. Conferir o status

```bash
uol-agent status --product korvetlia-suite --json
uol-agent status --product korvetlia-suite --format kv
```

O formato `kv` emite pares `CHAVE=valor`:

```
LIC_ESTADO=ACTIVE
LIC_VALIDO=SIM
LIC_PRODUTO=korvetlia-suite
LIC_ID=LIC-...
LIC_TITULAR=...
LIC_EMAIL=...
LIC_VALIDADE=PERPETUA
LIC_CHAVE=key_...
LIC_DISPOSITIVO=<64 hex>
LIC_MENSAGEM=Licença ativa e válida neste dispositivo.
LIC_VERIFICADO_EM=2026-06-15T12:00:00Z
```

## 4. Atualizar a planilha

### Excel (Windows, desktop)
1. Salve o workbook como `.xlsm` habilitado para macros ou use o arquivo modelo com macros.
2. `Alt+F11` → Inserir → Módulo → Importar `KORVETLIA_UOL.bas`.
3. Execute a macro `UOL_VerificarLicenca` (ou crie um botão na aba `LICENCA`).
4. O painel `LICENCA` (células C6:C16 / nomes `LIC_*`) será preenchido. `UOL_MostrarStatus` exibe um resumo.

### LibreOffice Calc (Windows/Linux)
1. `Ferramentas → Macros → Organizar macros → Editar` (ou gerenciador de macros do documento).
2. Importe/cole o módulo `KORVETLIA_UOL.bas`.
3. Execute `UOL_VerificarLicenca`. O adaptador grava as células C6:C16 da aba `LICENCA`.

> **Segurança:** os adaptadores não contêm chaves privadas, não acessam a rede e não usam shell livre — apenas executam o `uol-agent` local com argumentos fixos. Habilite macros somente de fontes confiáveis. Em ambientes com macros bloqueadas, o painel permanece informativo (modo compatibilidade).

## 5. Diagnóstico rápido

| Situação | Verificação | Ação |
|---|---|---|
| `NÃO VERIFICADO` | Nenhum adaptador executado | Execute `UOL_VerificarLicenca` |
| `NOT_ACTIVATED` | None `.uolstate` | Gere `.uolreq`, receba `.uollic` e ative |
| `WRONG_DEVICE` | Licença de outro computador | Solicite substituição ao suporte |
| `UNKNOWN_KEY` | Keyring desatualizado/ausente | Use o keyring público correto ou recompile o Agent com a chave confiável |
| `EXPIRED` | Licença temporária/legada vencida (não usada em novas licenças comerciais vitalícias) | Solicite suporte/orientação |
| `SUSPENDED`/`REVOKED` | Ação administrativa | Contate o suporte; a revogação pode não se propagar offline automaticamente |
| Agente não encontrado | Caminho errado | Instale em `%LOCALAPPDATA%\Korvetlia\UOL\uol-agent.exe` (Windows) ou `~/.local/bin/uol-agent` (Linux), ou ajuste o módulo |

**Contato oficial:** jonathandebritolabs@gmail.com
