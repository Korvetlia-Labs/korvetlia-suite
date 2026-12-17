# Decisões comerciais — controle do portão de produção

Documento de controle do portão de produção. **Não edite sem as decisões
efetivamente tomadas pelo proprietário.**

## Como registrar a aprovação

Depois que o proprietário definir preço, canal de venda/pagamento, política
de transferência e política de atualizações, altere o campo `Status:` do
bloco abaixo de `PENDENTE` para o valor de aprovação (documentado no
`PRODUCTION_GATE.md`). O portão de produção
(`scripts/release/production_gate.py`) só aprova o requisito
`commercial_decisions` quando esse campo estiver com o valor de aprovação
(fora de blocos de exemplo).

## Campos

- Status: PENDENTE
- Preço da licença (pagamento único):
- Canal de venda / meio de pagamento:
- Política de transferência entre computadores:
- Política de atualizações (distinta do direito de uso vitalício):
- Responsável pela decisão:
- Data:

## O que já está decidido (política vigente)

- Pagamento único e licença vitalícia, sem mensalidade/anuidade.
- Compra individual, intransferível a terceiros.
- Um computador ativo por vez; transferência e recuperação sem custo
  adicional.
- Sem limite arbitrário de reinstalações/transferências.
- Ativação e funcionamento offline.

## O que ainda depende do proprietário

- Preço e meio de pagamento (não inventar gateway/preço).
- Texto da política de transferência e de atualizações.
- Política de suporte e garantia.
