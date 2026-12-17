# Preparação para a versão estável v1.0.0

Estado em 2026-12-17 (base: `v0.2.0`, tag preservada).

O portão objetivo de produção está em `docs/developer/PRODUCTION_GATE.md`
(checklist persistente em `docs/developer/V1_CHECKLIST.md`) e
é executado por `scripts/release/production_gate.py` (e pelo workflow
`.github/workflows/release-gate.yml`). A publicação da `v1.0.0` só deve
ocorrer com todos os requisitos **APROVADOS**.

## Critérios técnicos já comprovados (APROVADO)

- [x] Matriz multiplataforma verde no GitHub Actions (Linux x2, Windows
  x64/ARM64, macOS x3, Android, iOS) — run `50137898287` / iOS `50145447783`.
- [x] 174+ testes passando; ruff limpo; `python -m app.main --check` OK.
- [x] `pip-audit` sem vulnerabilidades conhecidas (pytest 9.0.3); bandit sem
  achados altos.
- [x] ODS/XLSX recalculados no LibreOffice: 106 abas, 725 fórmulas, zero
  erros, zero divergências ODS×XLSX.
- [x] Licenciamento vitalício obrigatório (`LicenseGate`/`GatedDatabase`),
  chave de desenvolvimento preservada fora do repositório, recibo de
  ativação, ledger e gerenciador do proprietário (emissão, transferência,
  ativações, revogação, backup).
- [x] Release `v0.2.0` publicada e íntegra (20 assets, checksums 19/19).
- [x] Site institucional publicado (HTTPS 200).
- [x] Nenhuma chave privada no repositório (verificado pelo portão).
- [x] Identidade visual oficial no app, empacotamento e documentação.

## Critérios bloqueados (dependem do proprietário)

- [ ] **Chave Ed25519 de produção**: gerar com
  `scripts/issuer.py keygen --out <caminho fora do repo>` e registrar só a
  pública em `TRUSTED_KEYS`.
- [ ] **Certificados de assinatura**: `WINDOWS_PFX_*`, `MACOS_*`, `IOS_*`,
  `ANDROID_*` em Settings → Secrets.
- [ ] **Revisão jurídica**: `docs/legal/LEGAL_APPROVAL.md` → `Status: APROVADO`.
- [ ] **Decisões comerciais**: `docs/commercial/COMMERCIAL_DECISIONS.md` →
  `Status: APROVADO`.
- [ ] **Transição de versão**: `scripts/release/set_version.py --set 1.0.0`
  (só depois dos itens acima).
- [ ] **Publicação**: workflow `release-gate.yml` com `confirm_publish=true`.

## Procedimento

Ver `docs/developer/PRODUCTION_GATE.md` (passo a passo, comandos exatos e
matriz de requisitos).
