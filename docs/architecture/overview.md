# Arquitetura — Korvetlia Suite

```
                ┌─────────────────────────────────────────────┐
  UI Kivy ─────▶│  application/services.py (API interna)       │
  REST local ──▶│  application/validators.py · i18n.py         │
  Import/Export▶│                                             │
                └──────────────┬──────────────────────────────┘
                               │  usa
                ┌──────────────▼──────────────────────────────┐
                │  domain/  schema_def (fonte única)           │
                │           money · calculations · errors      │
                └──────────────┬──────────────────────────────┘
                               │
        ┌──────────────────────▼──────────────────────┐
        │  infrastructure/                             │
        │  database (SQLite) · workbook (ODS/XLSX)     │
        │  catalogs · licensing · connectors · REST    │
        └──────────────────────────────────────────────┘
```

## Fonte única de verdade

`app/domain/schema_def.py` define as 78 entidades canônicas. Dele derivam:

- `schema/*.json` + `schema/migrations/0001_initial.sql`
  (`scripts/generate_schema.py`);
- o DDL SQLite aplicado em runtime (`Database.apply_schema`);
- as tabelas técnicas da planilha (`infrastructure/workbook.py`).

Alterar o contrato = editar `schema_def.py`, regenerar, migrar e testar
(`tests/contracts/` falha se houver divergência).

## Regras estruturantes

- **Identidade**: UUID persistente (PK) + código legível único (`CLI-000001`).
- **Dinheiro**: `Decimal` no código; inteiro em centavos (`*_cents`) no
  SQLite e nas tabelas da planilha; visões exibem unidades via `/100`.
- **Histórico**: arquivamento lógico (`arquivado`), cancelamentos/estornos
  preservados, snapshots JSON em vendas/orçamentos/documentos finalizados.
- **Separações**: cabeçalho×itens; títulos×liquidações; competência×caixa;
  transferência interna sem efeito no resultado; retirada≠despesa operacional.
- **Offline-first**: SQLite local por dispositivo, WAL, FK ligadas,
  backup ZIP consistente (API de backup do SQLite, com checksums).
  Nunca sincronizar o arquivo do banco via nuvem de arquivos.
- **Erros**: catálogo com códigos permanentes (`domain/errors.py`);
  `KorvetliaError` carrega código + contexto (entidade/campo/local).

## Camadas (seção 13.3)

| Camada | Pacote | Responsabilidade |
|---|---|---|
| Interface | `app/ui/` | Shell Kivy, telas genéricas por entidade, dashboard, calculadoras |
| Domínio | `app/domain/` | Schema, dinheiro, cálculos, erros |
| Aplicação | `app/application/` | Casos de uso (`KorvetliaService`), validadores, i18n |
| Infraestrutura | `app/infrastructure/` | SQLite, workbook, catálogos, licenças, conectores, REST local |

Regras de negócio **nunca** na UI: a tela chama `service`/`db` e exibe o
resultado ou o erro catalogado.
