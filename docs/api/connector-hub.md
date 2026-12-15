# Connector Hub e Webhooks

Implementação: `app/infrastructure/connectors.py`.

## Conectores disponíveis (reais)

| Conector | Disponibilidade | Credenciais | Dados |
|---|---|---|---|
| `csv-file` | **Disponível** | Acesso local a arquivos | Exporta/importa CSV por entidade |

## Planejados (não funcionais — não prometer)

PDV, ERP externo, banco (OFX/XML local), e-commerce/marketplaces, fiscal,
contabilidade, logística e agendamento externo constam como **planejados**
com a condição: só viram "disponíveis" com API ou exportação real e
utilizável do fornecedor, com credenciais, escopos, dados acessados,
limitações e comportamento em falha documentados. Nenhuma integração é
marcada como entregue sem confirmação real.

## Webhooks (opcionais, somente quando aplicáveis)

- **Desativados por padrão**; ativação é explícita do usuário.
- Assinatura HMAC-SHA256 (`sign_webhook`/`verify_webhook`) + `event_id`
  idempotente; fila local (JSONL) com status e registro de erros.
- Sem URL configurada, nada é "entregue": o registro fica `pendente`/
  `desativado`. Não simular entregas externas.

## API interna (matriz resumo)

| Módulo | Operações principais | Teste |
|---|---|---|
| CRM | clientes/contatos/leads/oportunidades/interações | `test_flows` |
| Comercial | orçamentos→venda (snapshot), pedidos | `test_flows` |
| Financeiro | títulos/liquidações parciais, transferências, saldos | `test_flows` |
| Estoque | movimentações, saldo derivado, compras parciais | `test_flows` |
| Cálculos | 31 calculadoras Decimal | `tests/calculations` |
| Templates/Kits | instanciar, executar checklist, progresso | `test_flows` |
| Backup/IO | ZIP+checksum, CSV/JSON/XLSX round-trip | `test_flows` |
| Licenças | emitir/assinar/verificar/expirar | `tests/licensing` |
