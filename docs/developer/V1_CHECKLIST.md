# Checklist persistente de conclusão — v1.0.0

Atualizado em 2026-12-17. Base: `v0.2.0` (preservada). Próxima versão: **v1.0.0**
(sem versões intermediárias). Fonte única do estado de conclusão.

Estados permitidos: **APROVADO** · **PENDENTE** · **BLOQUEADO** · **NÃO APLICÁVEL**
Responsável: **Agente** (executável tecnicamente) · **Proprietário** (credencial/decisão/aprovação humana)

## 1. Produto, testes e qualidade

| Descrição | Responsável | Estado | Evidência | Validação | Bloqueio | Próxima ação |
|---|---|---|---|---|---|---|
| Suíte de testes | Agente | APROVADO | `pytest tests -q` → 195 passed | `python -m pytest tests -q` | — | manter verde |
| Lint | Agente | APROVADO | `ruff check app scripts tests` → All checks passed | idem | — | manter limpo |
| Diagnóstico sem janela | Agente | APROVADO | `python -m app.main --check` → OK, schema 1.0.0, 78 entidades | idem | — | — |
| Dependências (vulnerabilidades) | Agente | APROVADO | `pip-audit -r requirements.txt` → sem vulnerabilidades | idem | — | reexecutar no CI |
| Análise estática (bandit) | Agente | APROVADO | 0 altos; 7 médios de SQL com identificadores constantes | `bandit -q -r app scripts -x "*/__pycache__/*" -ll` | — | — |
| CRUD dos 34 módulos de entidade | Agente | APROVADO | `tests/integration/test_crud_all_modules.py` (34/34) | pytest | — | — |
| 31 calculadoras | Agente | APROVADO | `tests/calculations/test_all_calculators.py` (31 mapeadas) | pytest | — | — |
| ODS/XLSX (fórmulas) | Agente | APROVADO | 106 abas, 725 fórmulas, 0 erros, 0 divergências no LibreOffice | `scripts/build_workbook.py` + recálculo LibreOffice | — | — |
| API local autenticada | Agente | APROVADO | token obrigatório (aleatório se omitido), loopback only | `tests/integration/test_audit_fixes.py` | — | — |
| Identidade visual | Agente | APROVADO | ícone/sidebar/dashboard/sobre + assets no empacotamento + site | testes de branding / build | — | — |

## 2. Licenciamento comercial

| Descrição | Responsável | Estado | Evidência | Validação | Bloqueio | Próxima ação |
|---|---|---|---|---|---|---|
| `LicenseGate`/`GatedDatabase` no núcleo | Agente | APROVADO | `app/infrastructure/license_gate.py` + 16 testes | pytest | — | — |
| Emissor/ledger/recibo/transferência/revogação/backup | Agente | APROVADO | `scripts/issuer.py`, `tests/licensing/` | pytest | — | — |
| `keygen` de produção (fora do repo) | Agente | APROVADO | `tests/licensing/test_issuer_keygen.py` | pytest | — | — |
| Ciclo comercial E2E (chave de teste) | Agente | APROVADO | `tests/licensing/test_commercial_cycle_e2e.py` | pytest | — | — |
| Chave pública Ed25519 de produção em `TRUSTED_KEYS` | Agente | APROVADO | `key_id=prod-0293b1939c314088`; `tests/licensing/test_production_key_registered.py` | `production_gate.py` | — | — |
| Chave de desenvolvimento preservada | Agente | APROVADO | `dev-a2f6b1e31a441905`, fora do repo, 600 | `production_gate.py` | — | — |
| Nenhuma chave privada no repositório | Agente | APROVADO | verificado pelo portão | `production_gate.py` | — | — |
| Validação comercial com a chave privada real | Proprietário | PENDENTE | — | proprietário emite uma `.lic` real com `prod_private.pem` e ativa em instalação limpa; conferir com `issuer.py inspect-license` | chave privada é exclusiva do proprietário | executar o teste real em máquina própria |

## 3. Assinaturas e distribuição

| Descrição | Responsável | Estado | Evidência | Validação | Bloqueio | Próxima ação |
|---|---|---|---|---|---|---|
| Matriz de builds (Linux x2, Windows x2, macOS x3, Android, iOS) | Agente | APROVADO | runs `50137898287`, `50145447783` (v0.2.0) | `gh run view` | — | reexecutar na tag v1.0.0 |
| Instalação Linux DEB/RPM + launcher | Agente | APROVADO | validado no CI (instala e executa `--check`) | job `build-linux.yml` | — | — |
| Instalação Windows Inno silenciosa + execução | Agente | APROVADO | validado no CI | job `build-windows.yml` | — | — |
| Assinatura Authenticode Windows (opcional) | Proprietário | APROVADO (modalidade sem assinatura) | build Windows verde sem certificado; relatório registra `não assinado` | `production_gate.py` → `signing_windows` | certificado pago (opcional) | configurar `WINDOWS_PFX_*` se quiser assinar |
| Developer ID + notarização macOS (opcional) | Proprietário | APROVADO (modalidade sem assinatura) | build macOS verde; relatório registra `não assinado` | `production_gate.py` → `signing_macos` | certificado Apple (opcional) | configurar `MACOS_*`/`APPLE_*` se quiser assinar/notarizar |
| IPA iOS (assinado opcional) | Proprietário | APROVADO (IPA não assinado) | workflow gera IPA não assinado e app de simulador | `production_gate.py` → `signing_ios` | conta Apple Developer (opcional) | configurar `IOS_*` se quiser IPA assinado/TestFlight |
| Keystore de release Android (obrigatória) | Proprietário | BLOQUEADO | AAB atual assinado com keystore efêmera de CI | `production_gate.py` → `signing_android` | `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEY_ALIAS`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_PASSWORD` | gerar keystore própria (gratuita), guardar em cofre e cadastrar secrets |
| Assinatura comercial Linux | Agente | NÃO APLICÁVEL | DEB/RPM/AppImage sem assinatura comercial | `production_gate.py` → `signing_linux` | — | — |
| Validação gráfica em ambiente limpo (macOS/Windows) | Proprietário | BLOQUEADO | runners headless; não há dispositivo real | manual em máquina limpa | ausência de dispositivo/ambiente real | instalar pacote assinado em máquina limpa |
| Publicação em Play Store / App Store | Proprietário | BLOQUEADO | — | — | contas de desenvolvedor + assinaturas | decisão/contas do proprietário |

## 4. Jurídico e comercial

| Descrição | Responsável | Estado | Evidência | Validação | Bloqueio | Próxima ação |
|---|---|---|---|---|---|---|
| Documentos base (EULA, privacidade, licença comercial, terceiros, PI, políticas) | Agente | APROVADO (técnico) | `EULA.md`, `PRIVACY_POLICY.md`, `LICENSE-COMMERCIAL.md`, `THIRD_PARTY_NOTICES.md`, `docs/legal/*`, `docs/commercial/*` | revisão de conteúdo | — | — |
| Revisão jurídica humana (EULA/LGPD/CDC) | Proprietário | PENDENTE | `docs/legal/EULA_REVIEW_CHECKLIST.md` | editar `docs/legal/LEGAL_APPROVAL.md` e registrar aprovação | assessoria jurídica | contratar/realizar revisão |
| Decisões comerciais (preço, canal/pagamento, transferência, atualizações) | Proprietário | PENDENTE | `docs/commercial/COMMERCIAL_DECISIONS.md`, `UPDATES_POLICY.md`, `COMMERCIAL_POLICIES.md` | registrar aprovação no documento | decisão do proprietário | definir e registrar |

## 5. Versão e publicação

| Descrição | Responsável | Estado | Evidência | Validação | Bloqueio | Próxima ação |
|---|---|---|---|---|---|---|
| Portão de produção (12 requisitos) | Agente | APROVADO (implementado) | `scripts/release/production_gate.py`; execução atual 5/12 → NÃO APROVADO | `python scripts/release/production_gate.py --target-version 1.0.0` | — | — |
| Workflow `release-gate.yml` | Agente | APROVADO (implementado) | run `50160118556`: portão bloqueia; `publish` skipped | `gh workflow run release-gate.yml` | — | — |
| Transição de versão para 1.0.0 | Agente | BLOQUEADO | `scripts/release/set_version.py --check` → 0.2.0 | `set_version.py --set 1.0.0` após aprovar o portão | requisitos de assinatura/jurídico/comercial | executar após desbloqueio |
| Tag `v1.0.0` | Agente | BLOQUEADO | tags atuais: v0.1.0, v0.1.0-stable, v0.2.0 | `git tag v1.0.0` | portão 100% APROVADO | criar após portão |
| Release `v1.0.0` publicada | Agente | BLOQUEADO | — | `release-gate.yml` com `confirm_publish=true` + `build_run_id` | portão 100% APROVADO | publicar após portão |
| Site atualizado para 1.0.0 | Agente | BLOQUEADO | site em 0.2.0 | `scripts/check_site.py` + HTTPS 200 | release 1.0.0 publicada | atualizar após release |

## Veredito atual

**NÃO PRONTO PARA PRODUÇÃO** — 5/12 requisitos aprovados no portão. Bloqueios:
4 conjuntos de assinatura (secrets), transição de versão, aprovação jurídica
e decisões comerciais — todos dependem do proprietário.
