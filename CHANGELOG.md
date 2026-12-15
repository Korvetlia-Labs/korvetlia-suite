# Changelog — Korvetlia Suite

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).

## [0.1.0] — 2026-12-15 (candidata inicial)

### Adicionado
- Auditoria do workspace e preservação dos logos oficiais (`assets/brand/original/`).
- Contrato canônico de dados: 78 entidades, schema JSON + DDL SQLite gerados
  de uma única fonte (`app/domain/schema_def.py`).
- Planilha universal ODS/XLSX: 28 abas visíveis + 78 tabelas técnicas,
  fórmulas comuns (sem macros), validações, dados fictícios DEMO removíveis.
- Aplicativo Kivy: shell com sidebar adaptativa, dashboard por indicadores,
  telas de entidade ligadas aos serviços, calculadoras e backup ZIP.
- Persistência SQLite: FK, transações, WAL, créditos em centavos inteiros,
  arquivamento lógico, snapshots de documentos/vendas.
- Serviços: conversão orçamento→venda, estoque por movimentações,
  liquidação parcial de títulos, transferências sem efeito no resultado,
  comissões, recebimento parcial de compras, pipeline ponderado, KPIs.
- Calculadoras com `Decimal` (preço/margem/markup, ponto de equilíbrio,
  parcelamento Price, juros, CAC/LTV/ROI/ROAS, ticket médio, fluxo de caixa…).
- Catálogos proprietários: 20 templates e 10 kits operacionais originais.
- Licenciamento offline Ed25519 (`.lic`); chave privada fora do repositório.
- API interna de serviços; REST local opcional em 127.0.0.1 (desktop);
  Connector Hub (CSV real; demais apenas planejados/documentados).
- i18n: pt-BR, en-US, es-419 (BCP-47).
- Catálogo central de erros; logs locais sem dados sensíveis.
- Testes automatizados (39) cobrindo cálculos, contratos, fluxos,
  backup/restauração, round-trip de planilha e licenciamento.
- Documentação: auditoria, estado de execução, benchmarking, guias.

### Limitações conhecidas (não são funcionalidades)
- Builds Android/iOS/Windows/macOS aguardam runners/credenciais (matriz real
  em `docs/developer/builds.md`); compilação desktop Linux validada.
- Compatibilidade Excel/Google Sheets/ONLYOFFICE/WPS validada estruturalmente
  (ambiente Linux/LibreOffice); testes nesses editores estão pendentes.
- Conectores externos (PDV/ERP/banco/e-commerce/fiscal) somente planejados.
- REST local sem OpenAPI gerado automaticamente (documentado manualmente).

