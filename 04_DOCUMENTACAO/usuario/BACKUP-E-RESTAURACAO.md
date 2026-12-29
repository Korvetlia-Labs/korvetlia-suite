# BACKUP E RESTAURAÇÃO — KORVETLIA SUITE

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Por que e o que fazer backup

A planilha é um arquivo local; não há nuvem nem backup automático embutido. Faça
backups periódicos (diário/semanal, antes de importações e antes de atualizações
de versão) e guarde cópias em mídia/local seguro. O backup deve incluir:
- o arquivo `.xlsx`/`.ods` em uso;
- arquivos locais referenciados por `DOC_DOCUMENTOS`/`FIS_OBRIGACOES` (opcional);
- o próprio backup ZIP gerado pela CLI;
- anotações de versão (ex.: `v1.0.0`).

## 2. Backup pela CLI (recomendado)

```bash
python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py backup \
  --planilha 02_BUILD/excel/KORVETLIA-SUITE.xlsx --destino 06_BACKUPS/
```

Gera `korvetlia-backup-AAAAMMDD-HHMMSS.zip` contendo:
- `KORVETLIA-SUITE.xlsx` — cópia integral do arquivo;
- `manifest.json` — produto, versão, data/hora UTC, nome de origem, tamanho, **SHA-256** e instruções de restauração.

O comando imprime o SHA-256. Para conferir manualmente:

```bash
sha256sum KORVETLIA-SUITE.xlsx   # deve ser igual ao manifest.json
```

No Windows: `certutil -hashfile arquivo.xlsx SHA256`.

## 3. Backup manual

- Feche o arquivo no Excel/LibreOffice antes de copiar (evita cópia parcial).
- Copie o `.xlsx`/`.ods` para pasta com data no nome (ex.: `KORVETLIA-SUITE-2026-06-15.xlsx`).
- Evite editar o backup diretamente; trabalhe sempre em cópia e mantenha o anterior.
- Considere criptografar a mídia/pasta de backup com ferramenta do sistema operacional: **o arquivo da planilha não é criptografado por padrão** (a proteção de planilha não é criptografia).

## 4. Restauração verificada pela CLI

```bash
python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py restaurar \
  --backup 06_BACKUPS/korvetlia-backup-AAAAMMDD-HHMMSS.zip \
  --destino 06_BACKUPS/restaurado.xlsx
```

Procedimento:
1. Lê `manifest.json` e o XLSX interno.
2. Recalcula o SHA-256 do XLSX e compara com o manifesto — se divergir, **aborta** (backup corrompido/alterado).
3. Valida a abertura do XLSX (integridade estrutural) em arquivo temporário.
4. Move para o destino somente se o destino não existir. Com `--forcar`, o arquivo existente é preservado como `<nome>.pre-restore-<timestamp>` antes da substituição.
5. Imprime o SHA-256 verificado.

Saída de erro comum: `ERRO: hash SHA-256 não confere` (backup adulterado/corrompido); `ERRO: destino já existe` (use outro nome ou `--forcar` com cautela).

## 5. Restauração manual

1. Extraia o `.xlsx` do ZIP (ou copie o backup manual) para um novo nome.
2. Confira o SHA-256 com o `manifest.json` (quando existir).
3. Abra no Excel/LibreOffice e verifique abas-chave (`00_INICIO`, `DASH_EXECUTIVO`, `DRE`, `EST_SALDOS`).
4. Substitua o arquivo de trabalho apenas após confirmar que a restauração está íntegra; mantenha o arquivo anterior.

## 6. Boas práticas e limites

- O backup ZIP **não** inclui arquivos externos referenciados por caminho local (documentos, guias, comprovantes).
- Não há backup incremental nem automático; a responsabilidade é do usuário.
- Backups contêm dados empresariais sensíveis: armazene em local seguro, controle acesso e não envie a terceiros sem necessidade.
- Teste periodicamente a restauração em uma cópia para validar o procedimento.
- Ao atualizar para nova versão comercial, guarde o backup da versão anterior; versões comerciais congeladas em `05_VERSOES_COMERCIAIS/` não são alteradas retroativamente.
- A pasta `06_BACKUPS/` do repositório é destinada a backups locais do usuário e não deve ser versionada no Git.
