# Korvetlia Suite 0.4.1 — pacote comercial publicado

- **Tag:** `v0.4.1` — **commit:** `9866f6f35fa1634eee17468e585bb49e5e146771`
- **GitHub Release:** https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.4.1
- **Workflow:** run `53027907912` (environment protegido `release`, aprovação do revisor `JonaDeBritoLabs`)
- **Publicação:** 2026-12-31T20:07:32Z
- **Licença:** PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. Licença única vitalícia do titular (KVS1/Ed25519 offline), pagamento único, atualizações vitalícias gratuitas do mesmo produto, uso individual não compartilhável/revendável/sublicenciável.

## Conteúdo (46 arquivos publicados)

- **Windows:** `korvetlia-suite-0.4.1-windows-x86_64-setup.exe`, `...windows-x86_64.msi`, `...windows-aarch64-setup.exe` (sem Authenticode; aviso SmartScreen documentado).
- **Linux:** `...linux-x86_64.{deb,rpm,AppImage}` e `...linux-aarch64.{deb,rpm,AppImage}`.
- **macOS:** `...macos-x86_64.dmg` e `...macos-aarch64.dmg` (assinatura ad-hoc; aviso Gatekeeper documentado).
- **Android:** APK universal e por ABI (ARM64, ARMv7, x86_64, x86) assinados com release keystore + AAB universal (Google Play; não instalável diretamente).
- **iOS/iPadOS:** `korvetlia-suite-0.4.1-ios-arm64-unsigned.ipa` — **IPA ARM64 não assinado** incluído explicitamente; **não instala diretamente** em iPhone/iPad sem assinatura Apple/Developer/certificado/provisioning (Xcode ou ferramenta de sideload). App Store/TestFlight dependem de conta Apple Developer e App Store Connect. App validado no simulador ARM64; ver `IOS-STATUS.txt`.
- `SHA256SUMS.txt`, `RELEASE-NOTES.md`, `SBOM-korvetlia-suite-0.4.1.cdx.json`, `THIRD_PARTY_NOTICES.md`, `update-manifest.json` (assinado em Ed25519, `key_ef907f5edf4ed630`) e `<arquivo>.sig` para cada arquivo.
- `MANIFESTO.json`: inventário dos 46 assets com tamanho, SHA-256 e URL oficial, escopo, chaves de ativação (`key_3b2af21d4909fc85` e `key_d5e54f40a3eafc6c`) e evidências.

## Verificação

```bash
cd 05_VERSOES_COMERCIAIS/v0.4.1
sha256sum -c SHA256SUMS.txt
python3 ../../apps/korvetlia-suite-dashboard/scripts/verify_release_artifacts.py \
  --dir . --version 0.4.1 --scope independent
```

Resultado registrado na publicação: **hashes OK** e verificador fail-closed **OK (46 arquivos)**. Os binários são hospedados oficialmente na GitHub Release; nesta pasta local ficam como cópia de arquivo (ignorados pelo Git para respeitar o limite de arquivo do GitHub).

## Segurança e limites

- Nenhuma chave privada, senha ou keystore está nesta pasta.
- O IPA iOS incluído é **não assinado**; não é instalável diretamente sem assinatura Apple válida.
- Windows/macOS sem assinatura comercial reconhecida pelo SO: SmartScreen/Gatekeeper podem alertar; confira SHA-256 e `.sig`.
- Homologação em máquinas físicas Windows/macOS e dispositivos físicos Android/iOS permanece pendente; o executado em CI/emulador/simulador está em `docs/desktop-mobile/HOMOLOGATION.md`.
