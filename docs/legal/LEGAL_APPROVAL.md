# Registro de aprovação jurídica — EULA / Privacidade / LGPD

Documento de controle do portão de produção. **Não edite sem a revisão
jurídica efetivamente concluída.**

## Como registrar a aprovação

Após a assessoria jurídica revisar `EULA.md`, `PRIVACY_POLICY.md`,
`LICENSE-COMMERCIAL.md` e `docs/legal/EULA_REVIEW_CHECKLIST.md`, altere o
campo `Status:` do bloco abaixo de `PENDENTE` para o valor de aprovação
(documentado no `PRODUCTION_GATE.md`) e preencha os campos de responsável e
data. O portão de produção (`scripts/release/production_gate.py`) só aprova
o requisito `legal_approval` quando esse campo estiver com o valor de
aprovação (fora de blocos de exemplo).

## Campos

- Status: PENDENTE
- Responsável pela revisão:
- Data:
- Documentos revisados: (EULA.md, PRIVACY_POLICY.md, LICENSE-COMMERCIAL.md)
- Observações/ressalvas:

## Pendências conhecidas para a assessoria

Ver `docs/legal/EULA_REVIEW_CHECKLIST.md` (pontos de EULA, LGPD,
licença comercial e terceiros).
