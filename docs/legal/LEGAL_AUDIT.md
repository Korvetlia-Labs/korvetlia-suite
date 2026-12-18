# Auditoria jurídica técnica — preparação para revisão profissional

Documento de trabalho. **Não é parecer jurídico e não registra aprovação.**
Consolida o estado dos documentos do Korvetlia Suite, riscos e pendências
para apreciação por advogado(a) habilitado(a) em direito brasileiro.

## Inventário do que existe

| Documento | Cobre | Estado |
|---|---|---|
| `LICENSE` | Aviso de direitos reservados; código público ≠ licença de uso | Bom; sem texto de licença comercial |
| `NOTICE` | Titularidade, identidade visual, terceiros | Bom |
| `EULA.md` | Contrato de licença de usuário final (9 cláusulas) | Rascunho incompleto |
| `LICENSE-COMMERCIAL.md` | Licença comercial, dados do cliente, suporte | Rascunho incompleto |
| `PRIVACY_POLICY.md` | Local-first, minimização, direitos | Rascunho técnico |
| `THIRD_PARTY_NOTICES.md` | Dependências diretas e nativas | Bom; falta oferta de fonte LGPL |
| `docs/legal/COPYRIGHT_AND_IP.md` | PI e terceiros | Sumário |
| `docs/legal/EULA_REVIEW_CHECKLIST.md` | Pontos para revisão | Checklist |
| `docs/commercial/UPDATES_POLICY.md` | Uso vitalício × atualizações | Distinção técnica |

## Achados por gravidade

### Alta (corrigir antes de comercializar)

1. **EULA sem lei aplicável, foro, vigência, rescisão e aceite.** Um contrato
   de adesão precisa desses elementos e de forma de aceite (no ato da
   ativação) para ser exigível.
2. **Limitação de responsabilidade genérica ("como está")** sem a ressalva
   legal do CDC (art. 25 §1º; art. 51, I e IV): direitos básicos do
   consumidor são irrenunciáveis. Precisa de cláusula redigida por
   profissional.
3. **Política de privacidade sem base legal (LGPD art. 7º), encarregado/DPO
   (art. 41), canal do titular, prazo de retenção e plano de incidentes
   (art. 48).** O produto é local-first, mas o site no GitHub Pages (EUA)
   levanta a questão de transferência internacional (arts. 33-36).
4. **Direito de arrependimento (CDC art. 49)** em venda à distância: não há
   política de reembolso nos documentos.
5. **Dados do fornecedor** (razão social/CNPJ/endereço/contato) ausentes
   nos termos de venda e na privacidade.

### Média

6. **Licença comercial sem escopo explícito de dispositivos/usuários**,
   preço, meio de pagamento, garantia legal e política de atualizações
   aprovada.
7. **Transferência entre computadores**: mecanismo técnico de reemissão
   existe; a regra comercial (sem custo, sem limite) precisa constar no
   EULA assinado.
   Limitação offline: uma instalação antiga desconectada não é desativada
   remotamente; o contrato precisa tratar disso.
8. **Revogação offline** não é instantânea: documentar no EULA.
9. **Marca "Korvetlia"/"Korvetlia Suite"**: verificar registro no INPI ou
   uso de fato; não inventar titularidade.
10. **Obrigações LGPL do GStreamer**: avisos presentes; falta a oferta
    escrita de código-fonte das versões usadas (ou link oficial) nos
    materiais distribuídos.

### Baixa

11. Registro de direitos autorais (obra de software) — opcional, conforme
    estratégia.
12. Avisos de copyright dentro dos binários/instaladores (página "Sobre" já
    exibe o logo e a versão; verificar texto completo).
13. Termos de suporte/SLA: não definidos (não inventar).

## Inconsistências entre documentos

- `LICENSE-COMMERCIAL.md` e `EULA.md` ainda descrevem acesso a dados sempre
  liberado; com o portão obrigatório, sem licença válida as funcionalidades
  protegidas ficam bloqueadas (dados não são apagados). Os textos foram
  ajustados, mas a redação final precisa de revisão.
- `PRIVACY_POLICY.md` diz "vigência a partir da primeira distribuição
  comercial" e cita 2026-12-15; atualizar data e versão.
- O site público descreve o modelo comercial, mas não há página de termos de
  venda: os termos finais devem ser publicados com o canal de venda.

## Estrutura recomendada para a versão final (a ser redigida pelo(a) advogado(a))

1. EULA: definições, concessão (individual, perpétua, 1 dispositivo ativo,
   transferível com reemissão), restrições, ativação offline, revogação,
   atualizações (política aprovada), garantia legal, limitação de
   responsabilidade com ressalvas do CDC, suporte, rescisão, lei/foro.
2. Termos de venda: preço, pagamento, entrega da chave, reembolso (art. 49),
   dados do fornecedor.
3. Privacidade: controlador/operador, bases legais, dados tratados (mínimos),
   compartilhamento (GitHub Pages), retenção, direitos, DPO/canal, incidentes,
   transferência internacional.
4. Licença comercial: escopo, dispositivos, transferência, suporte,
   atualizações.
5. Avisos de terceiros + oferta LGPL.

## O que NÃO está aprovado

Nenhuma revisão jurídica profissional foi realizada. `docs/legal/LEGAL_APPROVAL.md`
permanece **PENDENTE**. O portão de produção trata esse item como
**consultivo** (não bloqueia a release técnica), mas a distribuição comercial
deve aguardar a decisão do proprietário após a revisão.
