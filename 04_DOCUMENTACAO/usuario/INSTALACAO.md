# INSTALAÇÃO — KORVETLIA SUITE v1.0.0

> **Atualização do fluxo de licenciamento (Dashboard 0.3.0):** a ativação oficial do Korvetlia Suite é feita **exclusivamente no Dashboard**, digitando um **serial textual** recebido do suporte — sem importar `.uolreq`/`.uollic`. A planilha completa ODS/XLSX é incluída gratuitamente na mesma licença, funciona offline e **não exige segunda ativação**. As menções a `uol-agent`/`.uolreq`/`.uollic` nestes guias referem-se ao fluxo histórico/legado de administração; consulte `04_DOCUMENTACAO/licenciamento/ATIVACAO-PASSO-A-PASSO.md` e `docs/desktop-mobile/LICENSING.md`.

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Requisitos

- Computador desktop com **Microsoft Excel** (preferencial Windows) ou **LibreOffice Calc** (Windows/Linux) — testado com LibreOffice Calc 26.2 no Linux.
- Espaço em disco: ~15 MB para os arquivos oficiais + espaço para backups.
- Não requer internet, servidor, banco de dados externo, plugins pagos ou conta em nuvem.
- 4 GB de RAM recomendados para abertura confortável do arquivo completo (121 abas, ~300 mil fórmulas).

## 2. Arquivos oficiais

| Arquivo | Uso |
|---|---|
| `KORVETLIA-SUITE.xlsx` | Produto oficial para Microsoft Excel (também abre no LibreOffice/OnlyOffice/WPS com as ressalvas da matriz de compatibilidade) |
| `KORVETLIA-SUITE.ods` | Produto oficial para LibreOffice Calc |
| `KORVETLIA-SUITE-DEMONSTRACAO.xlsx/.ods` | Dados fictícios para treinamento; não usar como base real |
| `intercambio.py` + `modelos/*.csv` | CLI de importação/exportação/backup e modelos CSV UTF-8 |
| `UOLAgent.bas` (Excel) / `KORVETLIA_UOL.bas` (LibreOffice) | Adaptadores opcionais de licenciamento (macros) |
| Manual, guia rápido, EULA, licença proprietária e demais documentos | `04_DOCUMENTACAO/` e raiz do pacote |

## 3. Instalação no Windows (Excel)

1. Crie uma pasta local, por exemplo `C:\Korvetlia\KORVETLIA-SUITE\`.
2. Copie o pacote comercial (`05_VERSOES_COMERCIAIS/v1.0.0/`) para essa pasta.
3. Abra `KORVETLIA-SUITE.xlsx` no Excel Desktop. Se o Excel solicitar habilitação de edição/proteção, permita; as planilhas usam proteção sem senha contra edição acidental.
4. Opcional (licenciamento): instale o `uol-agent.exe` em `%LOCALAPPDATA%\Korvetlia\UOL\uol-agent.exe`; no Excel, abra o arquivo `.xlsm` habilitado para macros ou importe `KORVETLIA_UOL.bas` no Editor VBA (Alt+F11 → Inserir módulo → Importar arquivo) e salve como `.xlsm`. Execute `UOL_VerificarLicenca`. Veja `LICENCIAMENTO.md`.
5. Para importar/exportar, instale Python 3 (o CLI usa somente biblioteca padrão + openpyxl vendorizado) ou use os modelos CSV e copie/cole manualmente.

## 4. Instalação no Linux (LibreOffice Calc)

1. Copie o pacote para uma pasta local (ex.: `~/Korvetlia/KORVETLIA-SUITE/`).
2. Abra `KORVETLIA-SUITE.ods` no LibreOffice Calc. Habilite a edição quando solicitado.
3. Para macros de licenciamento: instale o UOL Agent em `~/.local/bin/uol-agent` (ou ajuste o caminho no módulo); no Calc, `Ferramentas → Macros → Organizar macros → Editar` e importe/cole `KORVETLIA_UOL.bas`; salve como `.ods` ou `.xlsm` habilitado para macros. Execute `UOL_VerificarLicenca`.
4. Backup e CLI: `python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py --help` (a CLI usa o openpyxl vendorizado no próprio pacote; não exige instalação via pip).

## 5. Instalação do UOL Agent e ativação (desktop suportado)

1. Solicite/instale o `uol-agent` (binário Rust) e receba o keyring público confiável (`uol-keyring.json`) do suporte. O Agent não contém chave privada.
2. Gere a solicitação:
   ```bash
   uol-agent request --product korvetlia-suite --name "Seu Nome" --email "seu@email.com" --out minha-licenca.uolreq
   ```
3. Envie o `.uolreq` para jonathandebritolabs@gmail.com (correto: **jonathandebritolabs@gmail.com**) ou importe no Korvetlia Suite License Manager (administrativo, não distribuído).
4. Receba o `.uollic` e ative:
   ```bash
   uol-agent activate minha-licenca.uollic --product korvetlia-suite --keyring korvetlia-keyring.json
   uol-agent status --product korvetlia-suite --json
   ```
5. Execute o adaptador de planilha (`UOL_VerificarLicenca`). O painel `LICENCA` será atualizado.

Sem o Agent/adaptador, o painel `LICENCA` permanece informativo e não há verificação criptográfica — modo compatibilidade.

## 6. Instalação em OnlyOffice / WPS / aplicativos móveis

- Abra o `.xlsx` (preferencial) ou `.ods`. As fórmulas nativas devem ser recalculadas pelo aplicativo.
- **Não há garantia de suporte completo**: macros/adaptadores UOL não são executados, o painel de licença fica apenas informativo e recursos de gráficos/formatação podem variar. Consulte `04_DOCUMENTACAO/compatibilidade/MATRIZ-COMPATIBILIDADE.md`.
- Para telas pequenas, use as abas `MOB_PAINEL`, `MOB_FINANCEIRO` e `MOB_COMERCIAL` (colunas estreitas, cartões empilhados).

## 7. Desinstalação

- Basta remover a pasta do pacote. Backups e arquivos de dados pessoais devem ser preservados por sua conta.
- Se instalou o UOL Agent/macros, remova o binário e o keyring público conforme instruções do License Manager.

## 8. Verificação de integridade

Cada pacote comercial inclui `SHA256SUMS.txt` e `MANIFESTO.json`. Verifique com:

```bash
sha256sum -c SHA256SUMS.txt
```

com `hashlib`/`certutil`/`Get-FileHash` equivalentes no Windows. Não use arquivos cujo hash não confira.

**Suporte:** jonathandebritolabs@gmail.com (correto: **jonathandebritolabs@gmail.com**)
