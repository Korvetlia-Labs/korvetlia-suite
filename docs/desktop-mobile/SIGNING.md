# Assinaturas, credenciais e distribuição segura — Korvetlia Suite

> **Estado atual (30/12/2026):** nenhum artefato comercial foi assinado. Os builds
> de desktop e mobile existentes são **artefatos de validação** (CI artifacts,
> retenção curta): APK debug usa apenas a debug keystore efêmera do runner; APK/AAB
> release saem **não assinados**; apps desktop/macOS/iOS saem sem Authenticode,
> codesign/notarização ou provisioning. Este documento prepara a integração segura
> das credenciais; não cria certificados fictícios nem simula assinatura comercial.

## 1. Chaves independentes (nunca misturar)

| Uso | Chave pública | Onde fica a privada | Observação |
|---|---|---|---|
| Licenciamento UOL (`KVS1`) | `key_3b2af21d4909fc85` em `shared/dashboard/uol-keyring.json` | `.korvetlia-private/lm-prod/` (fora dos repositórios, `0600`) | **Não modificar, não copiar, não reutilizar para updates** |
| Manifesto do atualizador | `key_ef907f5edf4ed630` em `shared/updater-keyring.json` | `.korvetlia-private/updater/updater-private.pem` (fora dos repositórios, `0600`) | Gerada em 30/12/2026; independente da UOL; usada por `scripts/sign_update_manifest.py` |
| Assinatura de código desktop/mobile | Certificados comerciais (Authenticode/Apple/Android) | Cofre de secrets do CI / HSM / keystore do release manager | Ainda **não fornecidos** |

Regras:

- A chave privada do atualizador **não** pode ser igual ou derivada da chave UOL, nem ser usada para assinar licenças.
- Nenhuma chave privada, senha, `.p12`, `.pfx`, `.pem`, keystore ou provisioning profile é versionado.
- O keyring público do atualizador só contém a chave pública; testes usam `KORVETLIA_UPDATER_PUBLIC_KEY` (hex/base64) ou `KORVETLIA_UOL_KEYRING`.
- `KORVETLIA_UPDATER_FEED_URL` deve apontar para HTTPS em produção; `http://` é aceito apenas para testes locais/CI.
- A chave de desenvolvimento do atualizador (`dev_public_key`) existe só em testes e nunca valida releases reais.

## 2. Manifesto do atualizador

Formato: `korvetlia-update-manifest` v1 (ver `UPDATER.md`). Assinatura:

```bash
# Em ambiente seguro, com a chave privada fora do repositório:
python3 apps/korvetlia-suite-dashboard/scripts/sign_update_manifest.py \
  --payload /caminho/manifest-payload.json \
  --private-key /caminho/seguro/updater-private.pem \
  --out /caminho/update-manifest.json
```

O script canonicaliza o payload na mesma ordem do Rust (`serde_json::to_vec`),
calcula `payload_sha256`, assina com Ed25519 e grava `signature.alg/key_id/value`.
O app verifica assinatura, `key_id`, hash do payload, tamanho e SHA-256 do
artefato antes de aplicar; o download só é aceito no modo `assistida` e a
aplicação exige `confirm=true`.

Checklist antes de publicar um manifesto:

1. Artefatos finais (já assinados por plataforma) têm SHA-256 e tamanho medidos do arquivo final.
2. `payload.artifacts` contém entradas para cada SO/arquitetura suportada, com URL HTTPS estável.
3. Manifesto assinado com a chave do atualizador (`key_ef907f5edf4ed630`).
4. Verificação local: `POST /api/updates/verify` (com `artifact_sha256`) retorna `valid: true`.
5. Teste de atualização em instalação limpa + preservação de licença/dados + rollback.
6. Autorização expressa de publicação; só então anexar manifesto/artefatos à release.

## 3. Secrets de CI/CD (nomes sugeridos; nunca versionar)

| Plataforma | Secrets / variáveis protegidas | Uso |
|---|---|---|
| Android (release) | `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD` | Gerar `gen/android/keystore.properties` temporário no runner; `apksigner`/Gradle assina APK/AAB. Exigir também conta Google Play e `GOOGLE_PLAY_SERVICE_ACCOUNT_JSON` para publicação. |
| Windows | `WINDOWS_CERT_PFX_BASE64`, `WINDOWS_CERT_PASSWORD` | Importar PFX temporariamente (`certutil`/`Import-PfxCertificate`), assinar com `signtool sign /fd SHA256 /tr <timestamp> /td SHA256` e verificar com `signtool verify /pa`. |
| macOS | `APPLE_CERTIFICATE_P12_BASE64`, `APPLE_CERTIFICATE_PASSWORD`, `APPLE_SIGNING_IDENTITY`, `APPLE_TEAM_ID`, `APPLE_ID`, `APPLE_APP_SPECIFIC_PASSWORD` (ou `APPLE_API_ISSUER`, `APPLE_API_KEY`, `APPLE_API_KEY_P8`) | Criar keychain temporário, `codesign --force --deep --options runtime --timestamp`, empacotar `.dmg`, submeter `xcrun notarytool submit --wait`, `xcrun stapler staple`, validar `spctl -a -vv` e `codesign --verify --deep --strict`. |
| iOS/iPadOS | `APPLE_CERTIFICATE_*`, `APPLE_TEAM_ID`, `IOS_PROVISIONING_PROFILE_*`, `APPLE_API_*` | Importar certificado/perfil em keychain temporário, arquivar com `xcodebuild archive`, exportar IPA (`app-store-connect`) e validar com `codesign --verify`/`altool`/Transporter. Sem credenciais, apenas build de simulador/dispositivo sem assinatura para validação. |
| Atualizador | `UPDATER_PRIVATE_KEY_PEM` (ou arquivo seguro), `UPDATER_PUBLIC_KEY_ID` | Assinar manifesto; verificar que `UPDATER_PUBLIC_KEY_ID == key_ef907f5edf4ed630`; nunca usar segredo UOL. |
| Publicação | Aprovação de ambiente protegido (`release`), `contents: write` apenas no job de release | GitHub Release, upload de AAB no Play, envio App Store Connect. Jobs de build comuns mantêm `contents: read`. |

Nenhum workflow atual usa esses secrets: os workflows existentes são de
validação (`contents: read`) e não publicam. O job de assinatura/publicação deve
ser separado, com `environment:` protegido e revisão manual antes de qualquer
publicação.

## 4. Sequência de assinatura por plataforma (quando credenciais existirem)

### Android

1. Decodificar keystore para arquivo temporário `0600`, fora do workspace versionado.
2. Criar `gen/android/keystore.properties` temporário (`storeFile`, `storePassword`, `keyAlias`, `keyPassword`) e removê-lo em `always()`.
3. `tauri android build --apk --aab --ci` gera artefatos assinados (validar `apksigner verify --verbose --print-certs` e `jarsigner -verify` no AAB).
4. Guardar hashes; publicar AAB no Google Play (track interno → produção) e APK assinado em canal controlado.

### Windows

1. Assinar `korvetlia-suite-desktop.exe` e os instaladores NSIS/MSI com Authenticode (SHA-256 + timestamp RFC 3161).
2. Verificar com `signtool verify /pa /v` e conferir `Get-AuthenticodeSignature`.
3. Testar instalação/execução/atualização/desinstalação em Windows 10/11 x64 e Windows 11 ARM64 antes de release.

### macOS

1. `codesign` com hardened runtime em `.app` e binários internos; assinar `.dmg`.
2. Notarizar (`notarytool`), grampear (`stapler`) e validar `spctl`.
3. Testar em Intel e Apple Silicon; gerar `.dmg` universal quando a validação permitir.

### iOS/iPadOS

1. Arquivar com `xcodebuild archive` usando certificado de distribuição + provisioning profile.
2. Exportar IPA (`app-store-connect`), validar assinatura e enviar ao App Store Connect/TestFlight.
3. Sem credenciais: apenas simulador/dispositivo sem assinatura (validação técnica, não distribuível).

## 5. Bloqueios atuais

- Sem certificado Authenticode, conta Apple Developer/certificados/perfis, conta Google Play/keystore de release ou autorização expressa de publicação.
- Consequência: **não** há release estável, tag nova, GitHub Release, IPA/AAB assinados ou deploy do site. O website continua sem links de download de artefatos não assinados.
