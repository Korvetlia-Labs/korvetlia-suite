# Korvetlia Suite 0.5.0 — pacote comercial publicado

- **Tag:** `v0.5.0` — **commit:** `b8b05c2a18f959e1d3af06add5b19f256e5d96c3`
- **GitHub Release:** https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.5.0
- **Workflow:** run `53152896605` (environment protegido `release`, aprovação `JonaDeBritoLabs`)
- **Publicação:** 2027-01-01T15:08:19Z · **46 assets**
- **Licença:** PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. Licença vitalícia do titular mediante pagamento único, com atualizações gratuitas do mesmo produto e **limite finito e configurável de instalações** por licença (padrão 1; 1..100), cada instalação autorizada por uma **KVA individual** (fluxo offline KVS2 → KVR → KVA + KRL, Ed25519).

## Conteúdo (46 arquivos publicados)

- **Windows:** `windows-x86_64-setup.exe`, `windows-x86_64.msi`, `windows-aarch64-setup.exe` (sem Authenticode; aviso SmartScreen documentado).
- **Linux:** `linux-x86_64.{deb,rpm,AppImage}` e `linux-aarch64.{deb,rpm,AppImage}`.
- **macOS:** `macos-x86_64.dmg` e `macos-aarch64.dmg` (ad-hoc; aviso Gatekeeper documentado).
- **Android:** APK universal e por ABI (arm64/armv7/x86_64/x86) assinados + AAB universal (Google Play; não instalável diretamente).
- **iOS/iPadOS:** `korvetlia-suite-0.5.0-ios-arm64-unsigned.ipa` — **IPA ARM64 não assinado; não instala diretamente** em iPhone/iPad sem assinatura Apple Developer/credencial de assinatura/provisioning. App validado no simulador ARM64; ver `IOS-STATUS.txt`.
- `SHA256SUMS.txt`, `RELEASE-NOTES.md`, `SBOM-korvetlia-suite-0.5.0.cdx.json`, `THIRD_PARTY_NOTICES.md`, `update-manifest.json` (assinado em Ed25519, `key_ef907f5edf4ed630`) e `<arquivo>.sig` para cada arquivo.
- `MANIFESTO.json`: inventário dos 46 assets com tamanho, SHA-256, URL oficial, licenciamento (`key_0d4fd685edbeda4f`) e evidências.

## Verificação

```bash
cd 05_VERSOES_COMERCIAIS/v0.5.0
sha256sum -c SHA256SUMS.txt
python3 ../../apps/korvetlia-suite-dashboard/scripts/verify_release_artifacts.py \
  --dir . --version 0.5.0 --scope independent
```

Resultado: **hashes OK** e verificador fail-closed **OK (46 arquivos)**. Nenhuma chave privada, senha ou keystore está nesta pasta.
