# Assinaturas, credenciais e distribuição segura — Korvetlia Suite 0.4.0

> **Estado real em 30/12/2026:** o **keystore Android de release** está presente
> nos GitHub Actions secrets (`ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`,
> `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`), e o workflow mobile assina/verifica
> APK universal, APK por ABI e AAB com `apksigner`/`jarsigner` (fail-closed).
> **Atualização 31/12/2026:** `UPDATER_PRIVATE_KEY_PEM` foi cadastrado no
> repositório (chave privada existente em `.korvetlia-private/updater/`, `0600`,
> independente da UOL; valor nunca exibido; key_id confere com
> `key_ef907f5edf4ed630`). **Continuam ausentes:** certificado Authenticode
> Windows (+senha), Apple Developer (certificado P12, identidade, time,
> provisioning, notarização), service account Google Play e chave da API App
> Store Connect. O workflow `dashboard-release.yml` falha no
> `preflight` enquanto qualquer um desses segredos faltar; **nenhuma release
> comercial foi publicada**. A chave privada do atualizador existe apenas fora do
> repositório (`.korvetlia-private/updater/updater-private.pem`, `0600`).

## 1. Chaves independentes (nunca misturar)

| Uso | Chave pública | Onde fica a privada | Observação |
|---|---|---|---|
| Licenciamento UOL (`KVS1`) | `key_3b2af21d4909fc85` em `shared/dashboard/uol-keyring.json` | `.korvetlia-private/lm-prod/` (fora dos repositórios, `0600`) | **Não modificar, não copiar, não reutilizar para updates** |
| Manifesto do atualizador | `key_ef907f5edf4ed630` em `shared/updater-keyring.json` | `.korvetlia-private/updater/updater-private.pem` (fora dos repositórios, `0600`) + secret CI `UPDATER_PRIVATE_KEY_PEM` | Independente da UOL; **secret cadastrado em 31/12/2026** (valor nunca exposto) |
| Assinatura Android de release | Certificado da release keystore | GitHub Actions secrets `ANDROID_KEYSTORE_*` | **Presente**; materializado em `$RUNNER_TEMP` `0600`, `keystore.properties` `0600`, removido em `always()` |
| Assinatura Windows (Authenticode) | Certificado PFX | Secrets `WINDOWS_CERT_PFX_BASE64`, `WINDOWS_CERT_PASSWORD` | **Ausente** — bloqueia release |
| Assinatura Apple (macOS/iOS) | Certificados/identidades Apple | Secrets `APPLE_CERTIFICATE_P12_BASE64`, `APPLE_CERTIFICATE_PASSWORD`, `APPLE_SIGNING_IDENTITY`, `APPLE_TEAM_ID`, `IOS_PROVISIONING_PROFILE_BASE64`, `IOS_PROVISIONING_PROFILE_SPECIFIER`, `APPLE_ID`, `APPLE_APP_SPECIFIC_PASSWORD` | **Ausentes** — bloqueia release |
| Lojas | Service account Play / chave API App Store Connect | `GOOGLE_PLAY_SERVICE_ACCOUNT_JSON`, `APP_STORE_CONNECT_API_KEY_P8`, `APP_STORE_CONNECT_KEY_ID`, `APP_STORE_CONNECT_ISSUER_ID` | **Ausentes** — bloqueia publicação em lojas |

Regras:

- Nenhuma chave privada, senha, `.p12`, `.pfx`, `.pem`, keystore ou provisioning
  profile é versionado. `keystore.properties` está no `.gitignore` do projeto
  Android.
- O keyring público do atualizador só contém a chave pública; o cliente nunca
  recebe a privada.
- A chave privada do atualizador **não** pode ser igual/derivada da chave UOL nem
  ser usada para assinar licenças ou apps.
- `KORVETLIA_UPDATER_FEED_URL` deve apontar para HTTPS em produção; `http://` é
  aceito apenas em testes locais/CI.

## 2. Prontidão verificável (sem expor valores)

```bash
python3 apps/korvetlia-suite-dashboard/scripts/check_release_readiness.py
```

Resultado em 30/12/2026:

- **Android build:** PRONTO (4 secrets presentes).
- **Windows build:** BLOQUEADO (faltam `WINDOWS_CERT_PFX_BASE64`,
  `WINDOWS_CERT_PASSWORD`).
- **Apple build/iOS:** BLOQUEADO (faltam certificado P12/senha, identidade, time e
  provisioning).
- **macOS notarization:** BLOQUEADO (faltam `APPLE_ID`,
  `APPLE_APP_SPECIFIC_PASSWORD`, `APPLE_TEAM_ID`).
- **Updater signing:** **PRONTO** (`UPDATER_PRIVATE_KEY_PEM` cadastrado no repositório em 31/12/2026; chave pública confere com `key_ef907f5edf4ed630`).
- **Store publishing:** BLOQUEADO (faltam service account Google Play e chave da
  API App Store Connect).

## 3. Manifesto do atualizador

Formato: `korvetlia-update-manifest` v1 (ver `UPDATER.md`). O script auxiliar
`build_update_manifest_payload.py` monta o payload a partir dos artefatos desktop
assinados (Linux AppImage, Windows NSIS, macOS DMG) com URLs
`https://github.com/Korvetlia-Labs/korvetlia-suite/releases/download/<tag>/<arquivo>`,
SHA-256 e tamanho; em seguida:

```bash
python3 apps/korvetlia-suite-dashboard/scripts/sign_update_manifest.py \
  --payload update-payload.json \
  --private-key /caminho/seguro/updater-private.pem \
  --out update-manifest.json
```

Checklist antes de publicar:

1. Todos os artefatos finais assinados por plataforma e hashes medidos do arquivo final.
2. URLs HTTPS estáveis do GitHub Release.
3. Manifesto assinado com `key_ef907f5edf4ed630` (independente da UOL).
4. Verificação local com `POST /api/updates/verify` e teste de atualização/rollback.
5. Workflow `dashboard-release.yml` aprovado (environment `release`).

## 4. Automação de release (`dashboard-release.yml`)

> **Ambiente protegido:** o environment `release` foi criado em 30/12/2026 com revisor obrigatório (`JonaDeBritoLabs`), `prevent_self_review=false` e deployment branch policy somente para tags `v*`. Os segredos de build/assinatura permanecem no nível do repositório (os jobs de build não usam environment); o environment protege a publicação da GitHub Release.

Disparado exclusivamente por tag `v*` (próxima versão definida: **v0.4.0**; a tag
`v1.0.0` e a pasta congelada são proibidas/revalidadas por SHA-256). Jobs:

1. **preflight:** valida tag × versão (`Cargo.toml`), integridade de `v1.0.0`,
   presença de TODOS os segredos (sem imprimir valores) e falha fechado.
2. **build-linux / build-windows / build-macos / build-android / build-ios:**
   compilação, assinatura e verificação por plataforma. O job Android gera
   explicitamente APK universal (`outputs/apk/universal/release`), APKs por ABI
   (`outputs/apk/<abi>/release`) e AAB (`outputs/bundle/universalRelease`) e
   coleta os três layouts; o job de montagem usa o `THIRD_PARTY_NOTICES.md`
   versionado (não regenera no runner). Windows importa o PFX
   temporariamente e usa `certificateThumbprint` + `signtool` via bundler Tauri,
   verificando `Get-AuthenticodeSignature`; macOS importa P12 em keychain
   temporário, assina, submete `notarytool --wait`, grampeia e valida `codesign`/
   `spctl`; Android usa keystore dos secrets; iOS importa certificado/profile.
3. **assemble-release:** baixa artefatos, gera SBOM CycloneDX, usa
   `docs/desktop-mobile/RELEASE-NOTES-0.4.0.md` (com hashes anexados ao final),
   instala `cryptography` em venv temporário, assina o manifesto do atualizador,
   gera `SHA256SUMS.txt` e executa `verify_release_artifacts.py` (rejeita
   `unsigned`/`debug`, exige formatos/plataformas, confere hashes e verifica
   Ed25519 do manifesto contra o keyring público).
4. **publish-github-release:** cria a GitHub Release oficial (sem reutilizar tag) e
   anexa todos os artefatos.
5. **publish-google-play:** envia o AAB assinado para a track de produção.
6. **publish-app-store:** envia o IPA assinado ao App Store Connect/TestFlight via
   chave da API. A aprovação/submissão final à App Store depende da Apple/Apple
   Developer e deve ser confirmada no App Store Connect.

> Os passos de assinatura Windows/macOS/iOS e publicação em lojas foram preparados
> segundo a documentação oficial, mas **não puderam ser executados neste ambiente
> por ausência dos segredos/contas**. A primeira execução real deve ser tratada
> como homologação do pipeline.

## 5. Sequência manual por plataforma (referência)

### Android (já automatizado no CI)

1. Secrets `ANDROID_KEYSTORE_*` presentes → workflow materializa keystore e
   `keystore.properties` (`0600`) fora do versionamento.
2. `tauri android build --apk [--split-per-abi] --ci` e `--aab --ci` geram artefatos
   assinados; `apksigner verify` e `jarsigner -verify` são obrigatórios.
3. Publicação: AAB assinado na Google Play (service account) e APK universal/por
   ABI como canal direto controlado.

### Windows (bloqueado externamente)

1. Fornecer PFX válido (Authenticode SHA-256) e senha nos secrets.
2. Workflow importa o certificado e builda com `certificateThumbprint`,
   `digestAlgorithm=sha256` e timestamp RFC 3161.
3. Verificar `Get-AuthenticodeSignature` = `Valid` em EXE/NSIS/MSI.
4. Homologar instalação/execução/atualização/desinstalação em Windows 10/11 x64 e
   Windows 11 ARM64 antes de publicar.

### macOS (bloqueado externamente)

1. Fornecer certificado Developer ID Application, identidade, Team ID, Apple ID e
   senha de app específica (ou chave API).
2. Workflow assina `.app` com hardened runtime, assina DMG, submete ao
   `notarytool --wait`, grampeia (`stapler`) e valida `codesign`/`spctl`.
3. Homologar instalação/Gatekeeper em Intel e Apple Silicon.

### iOS/iPadOS (bloqueado externamente)

1. Fornecer certificado de distribuição Apple, App Store provisioning profile,
   Team ID, identidade e chave da API App Store Connect.
2. Workflow importa certificado/profile e executa `tauri ios build --export-method
   app-store-connect`; valida o IPA e envia ao App Store Connect/TestFlight.
3. Homologar em iPhone/iPad físicos; a publicação na App Store depende da revisão
   da Apple.

## 6. Secrets do GitHub Actions — lista completa

Build/assinatura: `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`,
`ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`, `WINDOWS_CERT_PFX_BASE64`,
`WINDOWS_CERT_PASSWORD`, `APPLE_CERTIFICATE_P12_BASE64`,
`APPLE_CERTIFICATE_PASSWORD`, `APPLE_SIGNING_IDENTITY`, `APPLE_TEAM_ID`,
`IOS_PROVISIONING_PROFILE_BASE64`, `IOS_PROVISIONING_PROFILE_SPECIFIER`,
`UPDATER_PRIVATE_KEY_PEM`.

Notarização/lojas: `APPLE_ID`, `APPLE_APP_SPECIFIC_PASSWORD`,
`GOOGLE_PLAY_SERVICE_ACCOUNT_JSON`, `APP_STORE_CONNECT_API_KEY_P8`,
`APP_STORE_CONNECT_KEY_ID`, `APP_STORE_CONNECT_ISSUER_ID`.

Nunca cadastrar a chave privada UOL no repositório do Dashboard; o License Manager
permanece privado.
