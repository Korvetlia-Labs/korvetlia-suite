# Políticas comerciais — aquisição, licença, suporte (rascunho)

Documento de trabalho. As condições já aprovadas pelo proprietário estão
listadas como **definidas**; o restante está como **pendente de decisão**.
Nada aqui autoriza publicar preço, meio de pagamento ou promessa que não
esteja aprovada.

## Definido pelo proprietário

- **Licença individual**: uma compra = uma licença para uma pessoa/empresa
  adquirente, intransferível a terceiros, não compartilhável, não
  emprestável e não revendável.
- **Pagamento único**, **uso vitalício** da versão adquirida.
- **Sem mensalidade, anuidade ou renovação**.
- **Uma instalação ativa por vez**.
- **Transferência gratuita** quando o comprador trocar de computador, sem
  limite arbitrário de transferências/reinstalações.
- **Recuperação gratuita** após formatação, reinstalação, falha, perda ou
  substituição do equipamento.
- **Funcionamento offline** após a ativação; ativação, diagnóstico,
  recuperação e exportação de suporte permanecem acessíveis mesmo sem
  licença.
- Licença perpétua **não** significa atualizações perpétuas (ver
  `UPDATES_POLICY.md`).

## Pendente de decisão do proprietário

| Item | Situação |
|---|---|
| Preço da licença | **pendente** — não inventar |
| Canal de venda e meio de pagamento | **pendente** — sem gateway implementado; aquisição pelos canais oficiais da Korvetlia Labs |
| Política de atualizações | **pendente** — ver `UPDATES_POLICY.md` |
| Política de reembolso / arrependimento (CDC art. 49) | **pendente** — requer decisão e revisão jurídica |
| Garantia legal / prazos | **pendente** — requer revisão jurídica |
| Canal de suporte e SLA | **pendente** — canais oficiais da Korvetlia Labs; sem SLA definido |
| Dados do fornecedor (razão social/CNPJ/endereço) | **pendente** — não inventar; necessários nos termos de venda |

## Fluxo operacional preparado (sem gateway)

1. Cliente entra em contato pelos canais oficiais da Korvetlia Labs e
   adquire a licença (meio de pagamento definido pelo proprietário).
2. Proprietário emite a `.lic` com `scripts/issuer.py issue` (chave privada
   de produção no cofre do proprietário) e registra no ledger.
3. Cliente instala o aplicativo, exporta a solicitação `.req` na tela de
   ativação (opcional quando a licença for emitida manualmente sem vínculo)
   e informa a `.lic` recebida (colar ou importar arquivo).
4. O aplicativo valida a assinatura Ed25519, o produto e o vínculo com a
   instalação; grava a licença e o recibo `activation.json`.
5. O cliente envia o recibo (opcional) para o proprietário registrar a
   ativação com `scripts/issuer.py import-activation`.
6. Suporte/recuperação: o cliente exporta nova `.req` e o proprietário
   reemite via `scripts/issuer.py transfer` ou `issue --from-req` (gratuito,
   sem limite arbitrário), registrando no ledger.

## Suporte e diagnóstico

- O cliente pode exportar `korvetlia-suporte.json` (sem dados do negócio)
  na tela de ativação/licenciamento.
- O proprietário consulta ativações com `scripts/issuer.py activations`.
- Limitações offline (revogação não instantânea; cópia integral da
  instalação) estão documentadas em `docs/licensing/SECURITY_LIMITATIONS.md`.

## Ações para fechar a v1.0.0

Registrar as decisões em `docs/commercial/COMMERCIAL_DECISIONS.md` e trocar
o campo `Status:` pelo valor de aprovação (ver `docs/developer/PRODUCTION_GATE.md`).
