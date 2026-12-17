# Assinatura e notarização — o que falta e onde configurar

Nenhum certificado é fornecido pelo projeto. Os workflows já têm as etapas
condicionadas aos Secrets abaixo; sem eles, os artefatos saem **não
assinados** (e isso fica registrado no build-report de cada pacote).

## Onde configurar

GitHub → repositório `Korvetlia-Labs/korvetlia-suite` → **Settings →
Secrets and variables → Actions → New repository secret**. (Alternativa
organizacional: secrets da organização `Korvetlia-Labs`, com política de
acesso ao repositório.)

Nunca versione certificados, senhas ou keystores no Git.

## Windows (Authenticode)

| Secret | Conteúdo |
|---|---|
| `WINDOWS_PFX_BASE64` | arquivo `.pfx` do certificado de code signing em base64 |
| `WINDOWS_PFX_PASSWORD` | senha do `.pfx` |

O workflow assina o instalador Inno (`signtool sign /fd SHA256`). O
certificado precisa ser de uma CA reconhecida pela Microsoft (não é fornecido
pelo projeto; é uma aquisição do proprietário).

## macOS (Developer ID + notarização)

| Secret | Conteúdo |
|---|---|
| `MACOS_CERT_P12_BASE64` | certificado Developer ID Application (.p12) em base64 |
| `MACOS_CERT_PASSWORD` | senha do .p12 |
| `MACOS_KEYCHAIN_PASSWORD` | senha do keychain temporário criado no runner |
| `MACOS_IDENTITY` | identidade de assinatura (ex.: "Developer ID Application: ...") |
| `APPLE_ID` | Apple ID para notarização (a implementar) |
| `APPLE_APP_PASSWORD` | senha de app específica da Apple |
| `APPLE_TEAM_ID` | Team ID da Apple |

O workflow faz `codesign --force --deep --sign` e `codesign --verify`. A
notarização (`xcrun notarytool submit ... --wait` + `xcrun stapler
staple`) ainda **não** está implementada: requer os secrets acima e a conta
Apple Developer ativa.

## iOS (assinatura e provisionamento)

| Secret | Conteúdo |
|---|---|
| `IOS_CERT_P12_BASE64` | certificado de distribuição/desenvolvimento (.p12) em base64 |
| `IOS_CERT_PASSWORD` | senha do .p12 |
| `IOS_TEAM_ID` | Team ID da Apple |
| `IOS_PROVISIONING_PROFILE` | perfil de provisionamento (.mobileprovision) em base64 |

Sem certificado e perfil compatíveis, o workflow gera apenas o IPA
**não assinado** e o app de simulador - que não são distribuição pública.
A distribuição oficial é pela App Store Connect/TestFlight (conta Apple
Developer do proprietário).

## Android (keystore de produção)

| Secret | Conteúdo |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | keystore de release (.jks) em base64 |
| `ANDROID_KEY_ALIAS` | alias da chave |
| `ANDROID_KEYSTORE_PASSWORD` | senha do keystore |
| `ANDROID_KEY_PASSWORD` | senha da chave |

O AAB atual foi assinado com keystore **efêmera de CI** quando os Secrets
não existiam - impróprio para a Play Store (a chave define a identidade do
app e não pode ser perdida). O workflow `build-android.yml` aceita
`require_production_signing=true` no dispatch: sem os Secrets, ele falha
em vez de gerar keystore efêmera.

## Critérios para uma release de produção

1. Secrets configurados e validados em um run de cada workflow.
2. Artefatos assinados verificados (signtool/codesign/stapler/apksigner).
3. Notarização macOS concluída (quando aplicável).
4. Keystore Android guardado em cofre com backup - perdê-lo impede
   atualizações na Play Store.
5. Revisão jurídica concluída antes de distribuição comercial.
