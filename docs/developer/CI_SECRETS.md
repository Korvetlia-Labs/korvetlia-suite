# Secrets de Assinatura (opcionais) e Procedimento

Os builds funcionam **sem** estes segredos (artefatos não-assinados,
rotulados como tal). Configure em Settings → Secrets and variables →
Actions do repositório privado. Valores nunca vão ao código/logs/artefatos.

| Secret | Plataforma | Uso |
|---|---|---|
| `WINDOWS_PFX_BASE64` + `WINDOWS_PFX_PASSWORD` | Windows | Authenticode do instalador (signtool) |
| `MACOS_CERT_P12_BASE64`, `MACOS_CERT_PASSWORD`, `MACOS_KEYCHAIN_PASSWORD`, `MACOS_IDENTITY` | macOS | codesign do `.app`/DMG (notarização requer ainda Apple ID + app-specific password, configuráveis depois) |
| `IOS_CERT_P12_BASE64`, `IOS_CERT_PASSWORD`, `IOS_KEYCHAIN_PASSWORD`, `IOS_TEAM_ID` (+ provisioning profile compatível) | iOS | Archive assinado; sem provisioning completo o passo gated não produz IPA de distribuição |
| `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEY_ALIAS`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_PASSWORD` | Android | AAB de produção; sem eles, o CI usa keystore **efêmera de teste** (rotulada, não distribuir) |

## Procedimento por plataforma

- **Windows**: exporte o PFX → base64 em `WINDOWS_PFX_BASE64`; o job
  importa temporariamente, assina o setup, remove o PFX.
- **macOS**: crie keychain temporário no job, importe o P12, `codesign`
  + verify; notarização/notarytool fica como etapa seguinte com Apple ID.
- **Android**: decodifique o keystore para o workspace do job e passe
  alias/senhas ao buildozer (spec montado só no runner).
- **iOS**: importe identidade, instale o provisioning profile, archive
  com `DEVELOPMENT_TEAM`; exportação IPA conforme o perfil.

Sem o secret correspondente, a etapa é **pulada com registro no
relatório** (`assinatura=nao-assinado (secret ... ausente)`) — nunca
fingimos assinatura.
