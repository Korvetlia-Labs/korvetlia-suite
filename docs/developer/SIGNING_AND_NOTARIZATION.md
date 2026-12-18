# Assinatura digital e notarização — guia por secret

A assinatura das **licenças** (Ed25519, chave de produção em `TRUSTED_KEYS`)
é um mecanismo **independente** da assinatura dos executáveis/pacotes
tratada aqui.

Nenhum certificado é fornecido pelo projeto. Os workflows usam as etapas de
assinatura condicionadas aos Secrets abaixo. Sem eles, os artefatos saem
**não assinados** e isso é registrado no relatório de build.

## Política de distribuição (matriz por plataforma)

| Plataforma | Assinatura comercial | Regra do portão |
|---|---|---|
| Linux | Não aplicável | `signing_linux` = NÃO APLICÁVEL (DEB/RPM/AppImage sem assinatura comercial) |
| Windows | **Opcional** | Sem secrets: modalidade "não assinado" permitida. Com secrets: Authenticode verificado. Parcial: BLOQUEADO |
| macOS | **Opcional** | Sem secrets: não assinado/não notarizado permitido (Gatekeeper pode exigir abertura manual). Com Developer ID: assinado; com `APPLE_*`: notarizado. Parcial: BLOQUEADO |
| iOS | **Opcional** | Sem secrets: IPA estruturalmente válido e NÃO assinado permitido (sem distribuição pública Apple). Com secrets: IPA assinado. Parcial: BLOQUEADO |
| Android | **Obrigatória** | Keystore de release própria (gratuita) exigida para a identidade do app; sem ela: BLOQUEADO |

Nenhuma compra de certificado é obrigatória para publicar a release no GitHub.
A assinatura comercial continua configurável depois, sem mudar o código.

## Onde configurar

GitHub → repositório `Korvetlia-Labs/korvetlia-suite` → **Settings →
Secrets and variables → Actions → New repository secret**. (Alternativa:
secrets da organização `Korvetlia-Labs` com acesso ao repositório.)

Nunca versione certificados, senhas ou keystores no Git nem envie esses
arquivos por chat/e-mail. Arquivos binários (`.pfx`, `.p12`, `.jks`,
`.mobileprovision`) são codificados em base64 **localmente**, no computador
do proprietário:

```bash
base64 -w0 certificado.p12   # Linux
# macOS: base64 -i certificado.p12
# PowerShell: [Convert]::ToBase64String([IO.File]::ReadAllBytes("certificado.p12"))
```

## Secrets, um a um

### Windows — Authenticode (`build-windows.yml`)

| Secret | Finalidade | Origem | Formato | Como configurar | Como validar |
|---|---|---|---|---|---|
| `WINDOWS_PFX_BASE64` | Certificado de code signing | CA reconhecida pela Microsoft (aquisição do proprietário) | arquivo `.pfx` em base64 (texto de uma linha) | Criar secret com o base64 do `.pfx` | Rodar `build-windows.yml`; o passo "Assinatura Authenticode" assina o `setup.exe` e o passo "Verificar assinatura" exige `Status=Valid` |
| `WINDOWS_PFX_PASSWORD` | Senha do `.pfx` | Definida na exportação do certificado | texto | Criar secret | Mesmo passo de verificação |

O workflow assina apenas o instalador Inno (`korvetlia-suite-<v>-windows-<arch>-setup.exe`) com `signtool sign /fd SHA256` e verifica com
`Get-AuthenticodeSignature` (falha se `Status -ne 'Valid'`).

### macOS — Developer ID + notarização (`build-macos.yml`)

| Secret | Finalidade | Origem | Formato | Como configurar | Como validar |
|---|---|---|---|---|---|
| `MACOS_CERT_P12_BASE64` | Certificado Developer ID Application | Apple Developer Program (Keychain → exportar `.p12`) | `.p12` em base64 | Criar secret | `codesign --verify --deep --strict` no `.app` (feito no workflow) |
| `MACOS_CERT_PASSWORD` | Senha do `.p12` | Definida na exportação | texto | Criar secret | Import no keychain do runner |
| `MACOS_KEYCHAIN_PASSWORD` | Senha do keychain temporário criado no runner | Escolhida pelo proprietário (uso transitório) | texto | Criar secret | `security create-keychain`/`unlock-keychain` |
| `MACOS_IDENTITY` | Identidade de assinatura | Chaveiro do Mac (`security find-identity -v -p codesigning`), ex.: `Developer ID Application: Nome (TEAMID)` | texto | Criar secret | `codesign --sign "$MACOS_IDENTITY"` |
| `APPLE_ID` | Conta Apple para notarização (`notarytool`) | Conta Apple Developer do proprietário | e-mail | Criar secret | `xcrun notarytool submit ... --wait` |
| `APPLE_APP_PASSWORD` | Senha de app específica da Apple | appleid.apple.com → Segurança → Senhas específicas de app | texto | Criar secret | `notarytool submit` aceita a credencial |
| `APPLE_TEAM_ID` | Team ID da conta Apple | Apple Developer → Membership | 10 caracteres | Criar secret | `notarytool submit --team-id` |

Com todos presentes: o `.app` é assinado (`codesign --force --deep`), o DMG
é assinado, notarizado (`xcrun notarytool submit --wait`) e grampeado
(`xcrun stapler staple` + `validate`). O DMG canônico da release passa a ser
o assinado/notarizado. Sem os `APPLE_*`, o workflow registra
`assinatura=codesign (nao notarizado...)`.

### iOS — certificado + provisioning (`build-ios.yml`)

| Secret | Finalidade | Origem | Formato | Como configurar | Como validar |
|---|---|---|---|---|---|
| `IOS_CERT_P12_BASE64` | Certificado Apple Distribution (ou Development) | Apple Developer → Certificates → exportar `.p12` | `.p12` em base64 | Criar secret | `security import` no keychain do runner |
| `IOS_CERT_PASSWORD` | Senha do `.p12` | Definida na exportação | texto | Criar secret | Import no keychain |
| `IOS_KEYCHAIN_PASSWORD` | Senha do keychain temporário do runner | Escolhida pelo proprietário | texto | Criar secret | `security create-keychain` |
| `IOS_TEAM_ID` | Team ID da conta Apple | Apple Developer → Membership | 10 caracteres | Criar secret | `DEVELOPMENT_TEAM` no archive/export |
| `IOS_PROVISIONING_PROFILE` | Perfil de provisionamento compatível com o certificado e o Bundle ID | Apple Developer → Profiles | `.mobileprovision` em base64 | Criar secret | `security cms -D` extrai UUID/Nome; `xcodebuild archive` + `-exportArchive` |

O passo de assinatura exige os 5 secrets quando o certificado está
presente (falha explicitamente com o nome do secret ausente). Ele instala o
perfil, faz `archive` com `CODE_SIGN_STYLE=Manual`, exporta o IPA assinado
(`korvetlia-suite-<v>-ios-signed.ipa`) com `ExportOptions.plist` (`method=app-store-connect`)
e verifica com `codesign --verify --deep --strict`. Nota: o Bundle ID real
é lido do app gerado pelo `toolchain create`; o perfil precisa corresponder
a esse Bundle ID.

Sem os secrets, o workflow gera apenas o IPA **não assinado** e o app de
simulador — que não são distribuição pública. Distribuição oficial:
App Store Connect/TestFlight (conta Apple Developer do proprietário).

### Android — keystore de produção (`build-android.yml`)

| Secret | Finalidade | Origem | Formato | Como configurar | Como validar |
|---|---|---|---|---|---|
| `ANDROID_KEYSTORE_BASE64` | Keystore de release (`.jks`) | Gerada pelo proprietário (`keytool -genkeypair`, guardar em cofre + backup) | `.jks` em base64 | Criar secret | `keytool -list` no keystore do runner; assinatura do AAB |
| `ANDROID_KEY_ALIAS` | Alias da chave | Definido na criação do keystore | texto | Criar secret | Usado no `buildozer.spec` |
| `ANDROID_KEYSTORE_PASSWORD` | Senha do keystore | Definida na criação | texto | Criar secret | Assinatura do release |
| `ANDROID_KEY_PASSWORD` | Senha da chave | Definida na criação | texto | Criar secret | Assinatura do release |

O AAB gerado em CI sem Secrets usa keystore **efêmera** (não serve para a
Play Store: a chave define a identidade do app). O dispatch de
`build-android.yml` aceita `require_production_signing=true`: sem os Secrets,
o job falha em vez de gerar keystore efêmera.

## Validação pós-configuração

1. Rodar `build-matrix.yml` em `main` (ou no workflow de cada plataforma) e
   confirmar que os relatórios de build registram `assinatura=...` assinado.
2. Rodar o workflow **Portão de produção (v1.0.0)**: os 4 requisitos
   `signing_*` devem ficar **APROVADO**.
3. Conferir em um download real:
   - Windows: `Get-AuthenticodeSignature setup.exe` → `Valid`.
   - macOS: `codesign --verify --deep --strict app` e `xcrun stapler validate dmg`.
   - iOS: `codesign --verify --deep --strict Payload/*.app` no IPA.
   - Android: `apksigner verify --print-certs` no APK / `jarsigner -verify` no AAB.

## Critérios para uma release de produção

1. Portão de produção APROVADO (tests, lint, versão 1.0.0, jurídico e comercial aprovados).
2. Modalidade de assinatura de cada plataforma registrada no relatório:
   - Windows/macOS/iOS/Linux: assinado **ou** não assinado (permitido);
   - Android: keystore de release própria configurada e AAB assinado.
3. Se assinado: artefatos verificados (signtool/codesign/stapler/notarytool/codesign iOS).
4. Keystore Android guardado em cofre com backup.
5. Revisão jurídica concluída antes de distribuição comercial.
