# Estrutura comercial inicial

Documento de trabalho baseado em `PRICING_PROPOSAL.md`. **Os valores e políticas
abaixo são a estrutura inicial de referência, ainda sujeitos à aprovação formal
registrada em `COMMERCIAL_DECISIONS.md` e à revisão jurídica.** Não há gateway de
pagamento implementado.

## Edições

| Edição | Público | Recursos | Preço inicial de referência |
|---|---|---|---|
| **Essencial** | MEI/autônomo | CRM, financeiro, estoque, planilha, calculadoras | R$ 397 (pagamento único) |
| **Profissional** | Pequena empresa | Essencial + templates, kits, relatórios, DRE, inadimplência | R$ 697 (pagamento único) |
| **Corporativa** | Equipe/loja | Profissional + API local, conectores | R$ 1.297 (pagamento único) |

Justificativa: pagamento único é o diferencial competitivo frente a softwares
de gestão por assinatura; os valores escalonam por profundidade de recursos e
perfil de uso. Todos os recursos já existem no produto; a edição define o
conjunto liberado pela licença (`EDITION_FEATURES`).

## Políticas propostas

- **Uso**: vitalício, sem mensalidade, renovação ou expiração da versão
  adquirida.
- **Dispositivo**: um computador ativo por vez; transferência e recuperação
  gratuitas, sem limite arbitrário.
- **Atualizações**: 12 meses incluídos a partir da compra (proposta);
  atualizações corretivas de segurança sempre gratuitas. Após o período, a
  versão continua funcionando; novas versões são opcionais e pagas.
- **Reembolso**: 7 dias para compra à distância (CDC art. 49), mediante
  solicitação, sem reter a licença emitida (a ser detalhado jurídico).
- **Suporte**: canais oficiais; sem SLA prometido até decisão.
- **Transferência entre pessoas**: não permitida sem autorização do emissor.

## Fluxo operacional (sem integração de pagamento)

1. Cliente contata os canais oficiais da Korvetlia Labs.
2. Proprietário confirma o pagamento pelo meio que definir.
3. Cliente instala e exporta a `.req` (ou informa os dados da instalação).
4. Proprietário emite a `.lic` com `scripts/issuer.py issue` usando a chave
   de produção e registra no ledger.
5. Cliente ativa offline; o recibo `activation.json` pode ser enviado para
   registro.

Não inventar preço final, meio de pagamento, gateway, prazo de suporte ou
garantia além do legal até o proprietário registrar a decisão.
