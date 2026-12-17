# Checklist persistente — conclusão da v1.0.0

Atualizado em 2026-12-17. Base atual: `v0.2.0` (preservada). Próxima versão:
**v1.0.0** (sem versões intermediárias). Este checklist é a fonte única do
estado de conclusão; atualize-o a cada etapa.

Estados: **APROVADO** · **REPROVADO** · **BLOQUEADO** · **PENDENTE DE VALIDAÇÃO HUMANA**

## Produto e qualidade

| Item | Estado | Evidência |
|---|---|---|
| Suíte de testes | APROVADO | `pytest tests -q` → 194 passed |
| Lint | APROVADO | `ruff check app scripts tests` → All checks passed |
| Verificação sem janela | APROVADO | `python -m app.main --check` → OK, schema 1.0.0, 78 entidades |
| Dependências | APROVADO | `pip-audit -r requirements.txt` → sem vulnerabilidades |
| Análise estática (bandit) | APROVADO | 0 achados altos |
| CRUD (34 módulos de entidade) | APROVADO | `tests/integration/test_crud_all_modules.py` |
| Calculadoras (31) | APROVADO | `tests/calculations/` (31 funções mapeadas e testadas) |
| ODS/XLSX no LibreOffice | APROVADO | 106 abas, 725 fórmulas, 0 erros, 0 divergências |
| API local autenticada | APROVADO | token obrigatório (gera aleatório se omitido), loopback only |
| Identidade visual | APROVADO | ícone/sidebar/dashboard/sobre + site + documentação |
| Licenciamento obrigatório vitalício | APROVADO | `LicenseGate`/`GatedDatabase`, 16+ testes |
| Ciclo comercial ponta a ponta (chave de teste) | APROVADO | `tests/licensing/test_commercial_cycle_e2e.py` |
| Gerenciador do emissor | APROVADO | issue/inspect/transfer/activation/revoke/ledger backup + `keygen` |

## Distribuição

| Item | Estado | Evidência |
|---|---|---|
| Matriz de builds (Linux x2, Windows x2, macOS x3, Android, iOS) | APROVADO | runs `50137898287`, `50145447783` (v0.2.0) |
| Instalação Linux DEB/RPM + launcher | APROVADO | validado no CI (instala em árvore temporária e executa `--check`) |
| Instalação Windows Inno silenciosa + execução | APROVADO | validado no CI |
| Validação gráfica em ambiente limpo (macOS/Windows) | BLOQUEADO | runners headless; requer validação humana em máquina real |
| Assinatura Authenticode (Windows) | BLOQUEADO | secrets `WINDOWS_PFX_*` ausentes |
| Developer ID + notarização (macOS) | BLOQUEADO | secrets `MACOS_*` ausentes |
| Certificado/provisionamento Apple (iOS) | BLOQUEADO | secrets `IOS_*` ausentes |
| Keystore de produção Android | BLOQUEADO | secrets `ANDROID_*` ausentes (AAB atual é efêmero) |

## Licenciamento de produção

| Item | Estado | Evidência / ação |
|---|---|---|
| Chave Ed25519 de produção em `TRUSTED_KEYS` | APROVADO | pública registrada como `prod-0293b1939c314088` (fingerprint `0293b193…af04`) |
| Chave de desenvolvimento preservada | APROVADO | `dev-a2f6b1e31a441905`, fora do repo, permissões 600 |
| Nenhuma chave privada no repositório | APROVADO | verificado pelo portão |
| Validação comercial com a chave definitiva | PENDENTE DE VALIDAÇÃO HUMANA | proprietário emite uma `.lic` real com a privada e ativa; testes automatizados cobrem o ciclo com chave de teste |

## Jurídico e comercial

| Item | Estado | Ação |
|---|---|---|
| Revisão jurídica EULA/LGPD | PENDENTE DE VALIDAÇÃO HUMANA | editar `docs/legal/LEGAL_APPROVAL.md` após assessoria |
| Decisões comerciais (preço/canal/políticas) | PENDENTE DE VALIDAÇÃO HUMANA | editar `docs/commercial/COMMERCIAL_DECISIONS.md` |
| Documentos base (EULA, privacidade, licença comercial, terceiros) | APROVADO (técnico) | presentes; revisão jurídica acima |

## Versão e publicação

| Item | Estado | Ação |
|---|---|---|
| Portão de produção (`production_gate.py`) | APROVADO (implementado) | 12 requisitos; execução atual 5/12 → NÃO APROVADO |
| Workflow `release-gate.yml` | APROVADO (implementado) | run `50160118556`: portão bloqueia corretamente; `publish` skipped |
| Transição coordenada para 1.0.0 | BLOQUEADO | `scripts/release/set_version.py --set 1.0.0` após resolver bloqueios |
| Tag `v1.0.0` | BLOQUEADO | somente após portão 100% aprovado |
| Release `v1.0.0` publicada | BLOQUEADO | workflow com `confirm_publish=true` + `build_run_id` |
| Atualização do site para 1.0.0 | BLOQUEADO | após a release |

## Próxima ação exata

Proprietário:
1. `python scripts/issuer.py keygen --out "$HOME/.config/korvetlia/keys/prod_private.pem"`
   e registrar a entrada pública em `TRUSTED_KEYS`.
2. Configurar os 14 secrets de assinatura (ver `docs/developer/PRODUCTION_GATE.md`).
3. Revisão jurídica → `docs/legal/LEGAL_APPROVAL.md` (`Status:` de aprovação).
4. Decisões comerciais → `docs/commercial/COMMERCIAL_DECISIONS.md`.

Depois: `set_version.py --set 1.0.0` → commit/tag `v1.0.0` → build-matrix na
tag → `release-gate.yml` com `confirm_publish=true` → verificar downloads →
atualizar site.

## Veredito atual

**NÃO PRONTO PARA PRODUÇÃO** — existem 5 requisitos BLOQUEADOS por
credenciais/configuração do proprietário e 2 PENDENTES DE VALIDAÇÃO HUMANA.
A chave Ed25519 de produção já está integrada (APROVADO).
