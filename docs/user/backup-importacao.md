# Backup, importação, exportação e restauração

## Backup ZIP completo (`Database.backup_zip`)

Contém: `korvetlia.db` (cópia consistente via API de backup do SQLite,
inclui WAL), `manifest.json` (versão do app, versão do schema, contagens,
SHA-256) e `checksums.json`. Gerado antes de operações destrutivas e
pelo botão Backup da tela de Configurações.

**Nunca** sincronize o arquivo do banco via Dropbox/Google Drive/rede:
use sempre o ZIP (arquivos SQLite abertos em nuvem corrompem).

## Restauração (`Database.restore_from_zip`)

Valida presença dos itens e checksum SHA-256; recusa arquivo inválido
com erro catalogado (`IMP-XLSX-001`). Testada em
`tests/integration/test_flows.py::test_backup_restore_roundtrip`.

## Importação / exportação

- **Planilha**: `import_workbook_xlsx` lê as 78 tabelas técnicas,
  valida cabeçalhos contra o contrato, ignora linhas vazias/de fórmula
  e neutraliza formula injection (`'=`). Relatório com abas lidas/erros.
- **CSV**: `export_entity_csv` (anti-injection na escrita).
- **JSON**: `export_database_json` (todas as entidades).
- **XLSX do banco**: `build_workbook(--from-db)` via
  `scripts/build_workbook.py`; **ODS** gerado pelo LibreOffice no build.

Fluxo seguro: prévia → contagens (lidos/válidos/rejeitados/duplicados) →
confirmação → gravação transacional. Conflitos e duplicidades são
reportados; nada é sobrescrito silenciosamente. Round-trip
importar→editar→exportar→reimportar é coberto por teste
(IDs, relações e centavos preservados).
