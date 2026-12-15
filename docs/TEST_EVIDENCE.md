# Evidências de Teste — Auditoria de Aceite 0.1.0 (2026-12-15)

Ambiente: Linux, Python 3.12.3, venv do projeto (`uv`), LibreOffice 24.2.7.2,
Kivy 2.3.2 (headless via `SDL_VIDEODRIVER=dummy`), SQLite 3.45 (WAL).

## Comandos e resultados (reproduzíveis)

| # | Comando | Resultado real |
|---|---|---|
| 1 | `git rev-parse --show-toplevel; git status --short; git log -1` (em `korvetlia-suite/`) | raiz correta; árvore limpa; `5a2592d` |
| 2 | `.venv/bin/python -m pytest tests -q` (antes das correções) | **39 passed** |
| 3 | Sonda de schema (contagem de `schema.json`) | 78 entidades · 1.114 campos · 124 relações |
| 4 | Sonda UI (módulos/binds/serviços/catálogos/segredos) | 20 módulos; serviços DRE/ABC/etc. ausentes; 0 segredos versionados |
| 5 | `.venv/bin/python -m ruff check app scripts tests --select E9,F --fix` | 95 → 0 achados (após fixes) |
| 6 | `.venv/bin/python -m pytest tests -q` (após correções) | **54 passed** (39 + 15 novos) |
| 7 | `KORVETLIA_DB=/tmp/... python -m app.main --check` | schema 1.0.0, integridade `ok`, 78 entidades |
| 8 | Smoke Kivy headless (build + 8 larguras + busca global + telas) | OK; 39 módulos; gráfico presente |
| 9 | `python scripts/build_workbook.py` (XLSX + ODS via LibreOffice) | XLSX 122.911 B · ODS 56.506 B |
| 10 | Recálculo LO no ODS (grep `content.xml`) | Calculadora 91,666…; inadimplência PAGAR=1, RECEBER vencido=0 (correto p/ DEMO) |
| 11 | `python scripts/validation/benchmark.py 3000` | inserir 3.000 clientes em 3,823 s (1,27 ms/reg); listar 200 em 9,0 ms; dashboard em 0,8 ms |
| 12 | `python scripts/release/sbom.py` | SPDX-JSON com 20 pacotes |
| 13 | REST loopback + token (teste automatizado) | 401 sem token; 200 com token; `0.0.0.0` recusado |
| 14 | Backup adulterado (teste automatizado) | `restore_from_zip` recusa com `IMP-XLSX-001` |

## Cobertura por arquivo de teste

- `tests/contracts/` — contrato × schema/SQLite/migração (5).
- `tests/calculations/` — valores de referência independentes (11).
- `tests/unit/` — dinheiro/validadores/bool + smoke UI headless (10).
- `tests/integration/test_flows.py` — fluxos §25 (comercial, financeiro,
  estoque, SSI/serviços, backup round-trip, planilha round-trip, templates/kits).
- `tests/integration/test_audit_fixes.py` — correções desta auditoria (13):
  bool normalizado, DRE competência, inadimplência, orçamento×realizado,
  custo médio/ABC, documento snapshot, formulário+revisão, montador de kits,
  duplicar/versionar template, busca global, importação c/ conflitos,
  backup adulterado, REST token/loopback, contrato OpenAPI, catálogos 30/12.
- `tests/licensing/` — Ed25519 válido/adulterado/expirado (4).

Total: **54 testes, 0 falhas, 0 ignorados** neste ambiente.

## Sessão de licenciamento comercial (2026-12-15, continuação)

| Comando | Resultado real |
|---|---|
| Fingerprint da chave dev (derivada da privada local, sem imprimir segredo) | `a2f6b1e3…d39a`; pública derivada == embutida no código |
| `.venv/bin/python -m pytest tests/licensing -q` | 23 passed (v1 legados + v2 novos) |
| `.venv/bin/python -m pytest tests -q` (suíte completa) | **80 passed** |
| `.venv/bin/python -m ruff check app scripts tests` | limpo |
| Smoke headless da tela Licenciamento (SDL dummy + dev storage opt-in) | `TELA LICENCIAMENTO OK`; dashboard abre sem licença (dados não bloqueados) |
| `scripts/issuer.py` issue/inspect/transfer com `--test-key` (subprocesso, teste) | emissão + ledger `issued`/`transferred`; inspeção confirma `key_id desconhecido` p/ chave efêmera (esperado) |

Nenhum teste usa a chave privada real como fixture; o teste de
correspondência dev↔pública só roda quando o arquivo externo existe
localmente e é pulado no CI (arquivo fora do Git e do workspace).

## Etapa final de segurança (mesma sessão)

| Comando | Resultado real |
|---|---|
| Migração da chave dev (cmp + fingerprint + assinar/verificar com cópia externa + decrypt do backup `.enc`) | idêntica; fingerprint bate; `VALIDA`; round-trip do backup confere |
| `.venv/bin/python -m pytest tests -q` | **86 passed** (80 + 6 adaptadores móveis com fakes) |
| Ruff (E9,F) | limpo |
| CI remoto @1e52f0d | CI ✓ · Linux ✓ · Windows ✓ · macOS ✓ · Android ✗ (receitas p4a: libtool — corrigido) · iOS em toolchain longa |
Testes **não executados** (pendentes, não mascarados): builds móveis,
editores proprietários de planilha, CI remoto (sem push autorizado),
acessibilidade com usuários, volumes ≥10k registros.
