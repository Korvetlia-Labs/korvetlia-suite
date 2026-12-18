# Proposta comercial (NÃO APROVADA)

Documento de trabalho. **Nenhum valor ou política abaixo foi aprovado pelo
proprietário.** São propostas para decisão, marcadas como tal. Não publique
preços no site nem nos termos antes da aprovação.

## Princípios já aprovados

- Licença individual, pagamento único, uso vitalício, sem mensalidade.
- Um computador ativo por vez; transferência e recuperação gratuitas.
- Ativação offline; dados locais; sem telemetria.

## Proposta de edições

| Edição | Público | Recursos propostos |
|---|---|---|
| **Essencial** | MEI/autônomo | CRM básico, financeiro, estoque, planilha, calculadoras |
| **Profissional** | Pequena empresa | Tudo do Essencial + templates, kits, relatórios, DRE, inadimplência |
| **Corporativa** | Equipe/loja | Tudo do Profissional + API local, conectores, múltiplos operadores no mesmo banco |

## Proposta de preços (pagamento único)

Valores **sugeridos** em BRL, a validar com o proprietário:

| Edição | Preço proposto | Observação |
|---|---|---|
| Essencial | R$ 397 | Entrada acessível para MEI |
| Profissional | R$ 697 | Faixa principal esperada |
| Corporativa | R$ 1.297 | Perfil com equipe |

- Transferência entre computadores: **gratuita** (política aprovada).
- Atualizações: proposta **12 meses incluídos** a partir da compra; depois,
  atualização opcional paga. Alternativa: atualizações corretivas de
  segurança sempre gratuitas. **Decisão do proprietário.**
- Reembolso: proposta de **7 dias** para compra à distância (CDC art. 49),
  mediante solicitação e sem uso de emissão de licença? A definir com revisão
  jurídica.
- Suporte: canais oficiais (GitHub/e-mail a definir), sem SLA prometido.

## Canais de venda (proposta)

1. Venda direta pelos canais oficiais da Korvetlia Labs (pagamento a definir:
   Pix/Stripe/Hotmart ou similar).
2. Emissão manual da `.lic` pelo proprietário com `scripts/issuer.py` após
   confirmação do pagamento.
3. Entrega da licença + instruções de instalação/ativação.

Nenhum gateway foi implementado: se aprovado, integrar depois.

## Comparação de mercado (referência qualitativa, não pesquisa)

Softwares de gestão para pequenos negócios no Brasil costumam cobrar
mensalidades. A proposta de pagamento único é um diferencial competitivo,
mas exigirá comunicação clara de que **uso é vitalício** e **atualizações
seguem política própria**.

## Decisões necessárias do proprietário

- [ ] Preço de cada edição.
- [ ] Canal e meio de pagamento.
- [ ] Política de atualizações (12 meses? só corretivas?).
- [ ] Política de reembolso.
- [ ] Canal de suporte e SLA.
- [ ] Dados do fornecedor (razão social/CNPJ) para os termos.
- [ ] Marca registrada (INPI) ou estratégia de marca.

Depois de decidir, registrar em `docs/commercial/COMMERCIAL_DECISIONS.md`
e atualizar o site e os termos.
