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

## Continuidade final (2026-12-15)

| Evidência | Resultado real |
|---|---|
| `scripts/recovery/migrate_dev_key_backup.py` (testes com fixture falsa) | legado CBC descriptografa; v2 GCM detecta adulteração; fluxo completo em tmp OK; sem TTY aborta (exit 2) sem apagar nada |
| Execução real do script de recuperação nesta sessão | `ABORTADO: terminal interativo necessario` — frase-passe e backup intactos (esperado: agente sem TTY) |
| Últimos runs @32839ce | falham com anotação de billing (0 steps) — bloqueio externo, não de código |

## Suspensão da conta GitHub (2026-12-15, fim da sessão)

| Verificação | Resultado real |
|---|---|
| `gh auth status` | token de `Korvetlia-Labs` inválido (conta suspensa) |
| `gh repo view` (temp suite e org) | HTTP 403 “Your account was suspended” |
| `git ls-remote origin` | `remote: Your account is suspended` (403) |
| Estado local | `main @ 8bba217` íntegro, árvore limpa, suíte local 90 passed (pré-bloqueio) |

## Continuidade final — verificações complementares (2026-12-15)

| Evidência | Resultado real |
|---|---|
| Backup v2 no disco do proprietário | `dev_private.pem.enc.v2` (175 B, `KORBKP02`, 600k iter.); senha errada ⇒ `InvalidTag`; `BACKUP_PASSPHRASE.txt` ausente |
| Fingerprint da chave dev (reverificado) | `a2f6b1e3…d39a` confere |
| Kivy no PyPI (recheck) | última versão ainda `2.3.2`; nenhum wheel `win_arm64` |
| Regressão local | **90 passed**, ruff limpo |
| Billing | runs novos seguem recusados (“recent account payments have failed…”); matrix cancelada para não consumir fila |

## Sessão CI multiplataforma + ARM64 (2026-12-15)

| Evidência | Resultado real |
|---|---|
| `ci.yml` (Ubuntu) | ✅ success repetido (lint+drift+pytest+planilha+SBOM) |
| Linux x86_64 + AArch64 (`ubuntu-24.04`/`-arm`) | ✅ DEB/RPM/AppImage + smoke `--check` nas duas |
| Windows x64 | ✅ testes nativos + PyInstaller + smoke exe + portátil ZIP + Inno |
| Windows ARM64 | ❌ `kivy_deps.gstreamer_dev` sem distribuição win_arm64 (log do job) |
| macOS arm64 + Intel + Universal2 | ✅ .app/DMG nas duas; merge `lipo` verificado (fat arm64+x86_64) |
| Android | 🔨 cadeia p4a destravada passo a passo (SDK tools, skip_update, libffi/ltdl, Cython, pins); último run longo interrompido pelo bloqueio de billing |
| iOS | 🔨 toolchain+create+build simulador OK; scheme dinâmico corrigido; runs seguintes bloqueados por billing |
| Billing | ❌ *"recent account payments have failed or your spending limit needs to be increased"* — jobs novos não iniciam (ação do proprietário) |
| Local | `pytest` **86 passed** · ruff limpo · YAML dos 7 workflows válido |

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

## Sessão final de validação multiplataforma (2026-12-16)

Conta `Korvetlia-Labs` restabelecida; billing desbloqueado; remote
`origin` → `https://github.com/Korvetlia-Labs/korvetlia-suite` (privado).
Regressão local re-executada: **90 passed**, ruff limpo, YAML dos 7
workflows válido. Chave dev fora do workspace verificada (perms 600/600,
backup AES-256-GCM v2 presente, passphrase removida).

| Workflow | Run ID | Commit | Resultado |
|---|---|---|---|
| `CI Korvetlia Suite` | 49859898822 | b4ce6c9 | ✅ success (lint+drift+pytest+planilha+SBOM) |
| Build Linux (x86_64+AArch64) | 49846231809 | 5117c5a | ✅ success (DEB/RPM/AppImage + smoke nas duas) |
| Build Windows x64 | 49846231998 (job x64) | 5117c5a | ✅ success (EXE/portátil/Inno) |
| Build Windows ARM64 | 49846231998 (job arm64) | 5117c5a | ❌ `kivy_deps.gstreamer_dev` sem distribuição win_arm64 (bloqueio upstream, documentado) |
| Build macOS (arm64+x86_64+Universal2) | 49846231933 | 5117c5a | ✅ success (.app/DMG + merge lipo verificado) |
| Build Android (APK/AAB) | 49859899020 | b4ce6c9 | ✅ success (APK debug + AAB release; badging+ABIs nativas verificadas; smoke no emulador success) |
| Build iOS (sim+device IPA unsigned) | 49846231955 | 5117c5a | ✅ success (toolchain+projeto+build simulador+smoke+IPA unsigned) |
| Build Matrix | — | — | não redispatchado; todos os builds individuais verdes acima |

Artefatos publicados (run IDs acima): Android
`korvetlia-suite-0.1.0-android` (96.894.407 bytes); iOS
`korvetlia-suite-0.1.0-ios` (37.962.101 bytes); macOS arm64/x86_64/
Universal2 (~50 MB cada); Windows x64 (~48 MB); Linux x86_64+AArch64
(~175-180 MB).

Android ABI verificado no job: APK badging + ABIs nativas (arm64-v8a +
x86_64) presentes; AAB release gerado com keystore de produção ou
fallback efêmero documentado. Smoke no emulador (instala+abre) success no
run 49859899020.

Windows ARM64 permanece bloqueado por ausência de wheel
`kivy_deps.gstreamer_dev~=0.3.3` para win_arm64 (Kivy upstream); não
declarado como plataforma suportada. Nenhum segredo/chave/licença emitida;
nenhuma release/tag criada; website intocado (Gate pendente).

## Windows ARM64 — investigação nativa (2026-12-16)

Ambiente real: runner `windows-11-arm` (Windows 11, VS 2022 Enterprise com
ferramentas MSVC ARM64, Python 3.12 ARM64).

| Evidência | Resultado real |
|---|---|
| Upstream Kivy | 2.3.2 sem wheel `win_arm64`; `kivy_deps.*` somente `win_amd64` (PyPI JSON) |
| GStreamer ARM64 | Instalador MSVC ARM64 oficial 1.28.0 (SHA256 `99c41b2a…1b9357` verificado); `.pc` presente |
| SDL2/GLEW ARM64 | Compilados para `arm64-windows` via vcpkg (SDL2, SDL2_ttf, SDL2_image, SDL2_mixer, GLEW, pkgconf) |
| Kivy ARM64 | `Kivy-2.3.2-cp312-cp312-win_arm64.whl` gerado do sdist oficial e instalado; `kivy 2.3.2 python ARM64` |
| Testes no ARM64 | `87 passed, 2 skipped, 1 failed` no run 49895839790 — a falha era o assert de modo POSIX 0600; teste corrigido |
| PyInstaller | Falhou no glob de plugins `gst*.dll` (pefile em arquivo não-PE); hook adicional criado |
| Bloqueio atual | Billing do Actions no repositório privado: "recent account payments have failed or your spending limit needs to be increased" — jobs novos não iniciam |

O estado acima **não** declara Windows ARM64 suportado: falta validar
PyInstaller, smoke do executável, ZIP portátil e instalador Inno ARM64
quando o billing for restabelecido pelo proprietário.

## Release v0.1.0 publicada (2026-12-16)

Tag `v0.1.0` criada em `751463d` e publicada como release pré-release no
repositório privado. 17 artefatos validados (SHA256 conferidos por
download remoto via `gh release download`):

- Linux x86_64 e ARM64: DEB, RPM, AppImage (6 arquivos)
- Windows x64: portátil (ZIP) e instalador (Inno Setup) — 2 arquivos
- macOS ARM64, x86_64 e Universal2: DMG + app.zip — 5 arquivos
- Android: APK debug + AAB release — 2 arquivos
- iOS: IPA não assinado + simulador app — 2 arquivos

Não publicados (não validados): Windows ARM64 (empacotamento pendente),
iOS assinado (certificados ausentes), macOS assinado (certificados ausentes).

URL: https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.1.0

## Release estável v0.1.0-stable (2026-12-16)

Tag `v0.1.0-stable` em `936e094` (a tag `v0.1.0` e seus 17 artefatos foram
preservados). Release com `prerelease=false` e `draft=false`, 9 assets
(8 pacotes + `SHA256SUMS.txt`), todos baixados de volta e verificados:
**8/8 SUCESSO**.

| Plataforma | Pacotes incluídos | Validação |
|---|---|---|
| Linux x86_64 | AppImage, DEB, RPM | DEB/RPM instalados em árvore temporária e executados (`--check`); AppImage executado |
| Linux ARM64 | AppImage | smoke `--check` no runner ARM64 do CI |
| Linux ARM64 | DEB, RPM | estrutura verificada (exec bit + `/usr/bin` symlink); execução não testada |
| Windows x64 | portátil ZIP, instalador Inno | `exe --check` validado no runner Windows do CI; instalador não executado |

Defeito real corrigido nesta etapa: o DEB era gerado com todos os arquivos
em 0644 (binário não executável) e sem launcher em `/usr/bin`, embora o
`.desktop` chamasse `KorvetliaSuite`. `scripts/release/make_deb.py` agora
preserva o bit de execução e cria o symlink; `packaging/linux/nfpm.yaml`
também ganhou o symlink. Os DEB/RPM publicados foram reempacotados a partir
do payload do CI com árvore da aplicação byte a byte idêntica à original
(`diff -r` vazio); os workflows Linux passam a instalar e executar DEB e
RPM de verdade, e o workflow Windows passa a instalar o Inno em silêncio e
executar o app instalado.

Não incluídos na release estável: Windows ARM64 (em investigação),
macOS (não assinado/notarizado), Android (keystore efêmera/APK debug) e
iOS (IPA não assinado). O billing do Actions no repositório privado segue
bloqueado; os workflows estão prontos para retomar.

## Release 0.2.0 — matriz multiplataforma completa (2026-12-17)

Primeira matriz em que TODOS os alvos ficaram verdes no GitHub Actions
(repositório público, minutos gratuitos). Commit `34b6aee`.

| Alvo | Run | Resultado |
|---|---|---|
| CI | 50137872192 | ✅ success |
| Linux x86_64 | 50137898287 (job; rerun) | ✅ success |
| Linux aarch64 | 50137898287 | ✅ success |
| Windows x64 | 50137898287 | ✅ success |
| Windows ARM64 | 50137898287 | ✅ success (PyInstaller + ZIP + Inno + smoke do instalado) |
| macOS x86_64 | 50137898287 | ✅ success |
| macOS arm64 | 50137898287 | ✅ success |
| macOS Universal2 | 50137898287 | ✅ success |
| Android | 50137898287 | ✅ success |
| iOS | 50145447783 | ✅ success |

Falhas reais corrigidas para chegar aqui:
- Linux/Android: `pytest` sem display (exit 102) → `xvfb-run`.
- Windows/macOS: smoke de UI sem OpenGL → backend GL `mock` e skip preciso
  apenas em runners headless (a UI é validada em Linux com xvfb).
- Windows ARM64: DLLs nativas do vcpkg copiadas para o prefixo do Python e
  hook do PyInstaller ignorando imports sem caminho.
- macOS: smoke forçava SDL dummy → removido.
- Teste CBC legado: flake de padding (CBC não autentica).
- Linux x86_64: falha transitória do `sum.golang.org` no `go install nfpm`
  → rerun passou.

Release publicada: https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.2.0
20 assets (19 arquivos + SHA256SUMS), baixados novamente e verificados:
**19/19 SUCESSO**.

## Gerenciador de licenças de produção (2026-12-17)

Implementado por TDD (4 testes escritos e vistos falhar antes):
- Recibo de ativação assinado pela instalação (`activation.json`) e
  verificação criptográfica; recibo adulterado é rejeitado.
- Emissor: `import-activation`, `activations`, `revoke`, `backup-ledger`,
  `restore-ledger` (backup com SHA256; restauração recusa adulteração).
- Ativações por licença/dispositivo com alerta quando a mesma licença
  aparece em mais de um dispositivo.
- Suíte: **174 passed**, ruff limpo.
