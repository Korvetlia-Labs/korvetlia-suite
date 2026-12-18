# Portão de produção — checklist para a v1.0.0

Objetivo: só publicar a `v1.0.0` quando todos os requisitos abaixo estiverem
**APROVADOS** pelo portão objetivo (`scripts/release/production_gate.py`).

Checklist persistente de conclusão: `docs/developer/V1_CHECKLIST.md`.

Estados possíveis:

- **APROVADO** — verificado automaticamente e comprovado.
- **REPROVADO** — verificado e falhou (corrigir).
- **BLOQUEADO** — depende de configuração/credencial do proprietário.
- **PENDENTE DE VALIDAÇÃO HUMANA** — exige decisão/aprovação humana registrada.

## Como rodar

Local (com o venv do projeto e display/xvfb):

```bash
xvfb-run -a python scripts/release/production_gate.py \
  --target-version 1.0.0 --json dist/gate.json --markdown dist/gate.md
```

Remoto: workflow **Portão de produção (v1.0.0)**
(`.github/workflows/release-gate.yml`, `workflow_dispatch`). Ele avalia os
secrets do repositório, roda a suíte de testes e o lint, e só libera o job
de publicação se **todos** os requisitos estiverem APROVADOS.

### Requisitos avaliados pelo portão

Requisitos **bloqueantes** impedem a publicação. Itens **consultivos**
(revisão jurídica recomendada e decisões comerciais configuráveis) são
reportados no relatório, mas não bloqueiam a release técnica: o proprietário
decide quando publicar comercialmente.

| id | Requisito | Estado atual (0.2.0) | Como obter APROVADO |
|---|---|---|---|
| `licensing_production_key` | Chave Ed25519 de produção em `TRUSTED_KEYS` | **APROVADO** (`prod-0293b1939c314088`) | Registrada somente a pública; privada permanece com o proprietário |
| `licensing_dev_key` | Chave de desenvolvimento preservada | **APROVADO** | — |
| `licensing_no_private_key` | Nenhum bloco PEM privado no repositório | **APROVADO** | — |
| `signing_windows` | Authenticode (Windows) — **opcional** | **APROVADO** (não assinado) | Sem secrets, a modalidade sem assinatura é permitida; com secrets o workflow assina e verifica |
| `signing_macos` | Developer ID + notarização (macOS) — **opcional** | **APROVADO** (não assinado) | Modalidade sem assinatura/notarização permitida; com secrets assina e notariza |
| `signing_ios` | Certificado/perfil Apple (iOS) — **opcional** | **APROVADO** (IPA não assinado) | IPA estruturalmente válido é sempre gerado; com secrets exporta o IPA assinado |
| `signing_android` | Keystore de release (Android) — **obrigatória** | **APROVADO** (secrets configurados) | Keystore própria no cofre do proprietário; AAB e APK universal assinados e verificados no CI |
| `signing_linux` | Assinatura comercial (Linux) | **NÃO APLICÁVEL** | DEB/RPM/AppImage não exigem assinatura comercial |
| `version_target` | Arquivos de versão em `1.0.0` | **BLOQUEADO** | `python scripts/release/set_version.py --set 1.0.0` (após resolver os demais) |
| `legal_approval` _(consultivo)_ | `docs/legal/LEGAL_APPROVAL.md` com `Status: APROVADO` | **PENDENTE DE VALIDAÇÃO HUMANA** | Revisão jurídica real de EULA/LGPD (recomendada antes da venda) |
| `commercial_decisions` _(consultivo)_ | `docs/commercial/COMMERCIAL_DECISIONS.md` com `Status: APROVADO` | **PENDENTE DE VALIDAÇÃO HUMANA** | Proprietário decide preço/canal/transferência/atualizações (ver `PRICING_PROPOSAL.md`) |
| `tests` | `python -m pytest tests -q` | **APROVADO** | Manter verde |
| `lint` | `ruff check app scripts tests` | **APROVADO** | Manter limpo |

## Ações do proprietário (exatas)

### 1. Gerar a chave Ed25519 de produção (ambiente próprio e seguro)

O comando abaixo cria a privada com permissão 600 **fora do repositório**
e imprime apenas a chave pública pronta para colar em `TRUSTED_KEYS`:

```bash
cd /home/divertidamente/Documentos/Programas/Projetos/Korvetlia/korvetlia-suite
.venv/bin/python scripts/issuer.py keygen \
  --out "$HOME/.config/korvetlia/keys/prod_private.pem"
```

- Guarde a chave privada em cofre e faça backup off-line (não versionar,
  não enviar por chat, não colocar em CI).
- O comando recusa gravar dentro do repositório.
- Copie o bloco JSON impresso (entrada `key_id`, `purpose: production`,
  `public_key_b64`) para `TRUSTED_KEYS` em
  `app/infrastructure/licensing.py`, sem remover a entrada de
  desenvolvimento.
- Teste a emissão/validação com um par de teste separado (os testes de
  `tests/licensing/` cobrem esse fluxo sem tocar na chave real).

### 2. Configurar os secrets (somente se quiser a assinatura comercial)

Nenhum certificado pago é obrigatório: Windows, macOS, iOS e Linux podem ser
distribuídos sem assinatura comercial (a matriz por plataforma está em
`SIGNING_AND_NOTARIZATION.md`). A única assinatura obrigatória é a do
**Android**, com uma keystore de release própria (gratuita):

```bash
keytool -genkeypair -v -keystore korvetlia-release.jks \
  -alias korvetlia -keyalg RSA -keysize 4096 -validity 10000 \
  -dname "CN=Korvetlia Labs, O=Korvetlia Labs, C=BR"
```
Guarde a keystore e as senhas em cofre com backup (perdê-la impede
atualizações na Play Store) e cadastre `ANDROID_KEYSTORE_BASE64`,
`ANDROID_KEY_ALIAS`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_PASSWORD`.

Opcionalmente (assinatura comercial):

GitHub → repositório `Korvetlia-Labs/korvetlia-suite` → **Settings → Secrets
and variables → Actions → New repository secret**:

- Windows: `WINDOWS_PFX_BASE64`, `WINDOWS_PFX_PASSWORD`
- macOS: `MACOS_CERT_P12_BASE64`, `MACOS_CERT_PASSWORD`,
  `MACOS_KEYCHAIN_PASSWORD`, `MACOS_IDENTITY`, `APPLE_ID`,
  `APPLE_APP_PASSWORD`, `APPLE_TEAM_ID`
- iOS: `IOS_CERT_P12_BASE64`, `IOS_CERT_PASSWORD`,
  `IOS_KEYCHAIN_PASSWORD`, `IOS_TEAM_ID`, `IOS_PROVISIONING_PROFILE`
- Android: `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEY_ALIAS`,
  `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_PASSWORD`

São 4 secrets obrigatórios (Android) e 14 opcionais (Windows/macOS/iOS);
nome, finalidade, origem, formato e validação de cada um estão em
`docs/developer/SIGNING_AND_NOTARIZATION.md`.

Detalhes em `docs/developer/SIGNING_AND_NOTARIZATION.md`.

### 3. Registrar as aprovações humanas

- Jurídico: após a assessoria revisar `EULA.md`, `PRIVACY_POLICY.md`,
  `LICENSE-COMMERCIAL.md` e `docs/legal/EULA_REVIEW_CHECKLIST.md`, editar
  `docs/legal/LEGAL_APPROVAL.md` e trocar `Status: PENDENTE` por
  `Status: APROVADO`.
- Comercial: após decidir preço, canal/meio de pagamento, política de
  transferência e de atualizações, editar
  `docs/commercial/COMMERCIAL_DECISIONS.md` e trocar `Status: PENDENTE` por
  `Status: APROVADO`.

## Procedimento de publicação da v1.0.0

1. Resolver todos os itens **BLOQUEADO** e **PENDENTE DE VALIDAÇÃO HUMANA**
   acima.
2. Rodar o portão localmente e confirmar `0` no código de saída
   (`APROVADO` em todos os itens).
3. Executar a transição coordenada de versão:

   ```bash
   .venv/bin/python scripts/release/set_version.py --set 1.0.0
   ```

   Isso atualiza `app/__init__.py`, `pyproject.toml`,
   `packaging/android/buildozer.spec` e `docs/api/openapi.json`.
   Ajustar os testes que fixam a versão (se houver) e o `CHANGELOG`/
   `docs/release-notes/v1.0.0.md`.
4. Commit e push em `main`; aguardar o **CI** verde.
5. Criar a tag `v1.0.0` (não mover/tags anteriores) e rodar
   **Build Matrix** na tag; aguardar todos os jobs verdes.
6. Disparar **Portão de produção (v1.0.0)** com:
   - `target_version = 1.0.0`
   - `tag = v1.0.0`
   - `confirm_publish = true`
   - `build_run_id = <id do run do build-matrix>`
7. O job `publish` baixa os artefatos, confere completude/hashes
   (`scripts/release/verify_release.py`), regenera `SHA256SUMS.txt` e cria a
   release estável com `--verify-tag` e as notas de
   `docs/release-notes/v1.0.0.md`.
8. Baixar os artefatos da release e conferir `sha256sum -c SHA256SUMS.txt`;
   atualizar o site para a versão 1.0.0.

## Ferramentas de apoio

- `scripts/release/production_gate.py` — matriz objetiva do portão.
- `scripts/release/set_version.py` — transição coordenada de versão
  (`--check` / `--set`).
- `scripts/release/verify_release.py` — completude e SHA256 dos artefatos de
  uma release.
- `scripts/issuer.py` — emissão, transferência, ativações, revogação,
  backup do ledger e `keygen` de produção.
