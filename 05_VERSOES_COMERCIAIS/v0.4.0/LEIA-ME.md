# Korvetlia Suite 0.4.0 — pacote comercial publicado

- **Tag:** `v0.4.0` — **commit:** `53bf3279065cd0249c1e29368ec053cc24c64b61`
- **GitHub Release:** https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.4.0
- **Workflow de release:** run `53003811649` (environment protegido `release`, aprovação do revisor `JonaDeBritoLabs`)
- **Data de publicação:** 2026-12-31T17:38:50Z
- **Licença:** PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. Licença única vitalícia do titular (KVS1/Ed25519 offline), pagamento único, atualizações vitalícias gratuitas do mesmo produto, uso individual não compartilhável/revendável/sublicenciável.

## Conteúdo

- 44 arquivos publicados na GitHub Release e baixados para esta pasta:
  - **Windows:** `korvetlia-suite-0.4.0-windows-x86_64-setup.exe`, `...windows-x86_64.msi`, `...windows-aarch64-setup.exe` (sem Authenticode; aviso SmartScreen documentado)
  - **Linux:** `...linux-x86_64.{deb,rpm,AppImage}` e `...linux-aarch64.{deb,rpm,AppImage}`
  - **macOS:** `...macos-x86_64.dmg` e `...macos-aarch64.dmg` (assinatura ad-hoc; aviso Gatekeeper documentado)
  - **Android:** APK universal e por ABI (ARM64, ARMv7, x86_64, x86) assinados com release keystore + AAB universal (para Google Play; não instalável diretamente)
  - **iOS/iPadOS:** `IOS-STATUS.txt` (app validado em simulador ARM64; IPA/App Store dependem de conta Apple Developer/provisioning)
  - `SHA256SUMS.txt`, `RELEASE-NOTES.md`, `SBOM-korvetlia-suite-0.4.0.cdx.json`, `THIRD_PARTY_NOTICES.md`, `update-manifest.json` (assinado em Ed25519, `key_ef907f5edf4ed630`) e `<arquivo>.sig` para cada arquivo.
- `MANIFESTO.json`: inventário com tamanho, SHA-256 e URL oficial de cada arquivo, escopo, assinaturas e evidências de verificação.

## Verificação

```bash
cd 05_VERSOES_COMERCIAIS/v0.4.0
sha256sum -c SHA256SUMS.txt
python3 ../../apps/korvetlia-suite-dashboard/scripts/verify_release_artifacts.py \
  --dir . --version 0.4.0 --scope independent
```

Resultado registrado na publicação: **44/44 hashes OK** e verificador fail-closed **OK**. Os binários são hospedados oficialmente na GitHub Release; nesta pasta local ficam como cópia de arquivo (ignorados pelo Git para não exceder o limite de arquivo do GitHub).

## Segurança e limites

- Nenhuma chave privada, senha ou keystore está nesta pasta.
- Windows/macOS sem assinatura comercial reconhecida pelo SO: SmartScreen/Gatekeeper podem alertar; confira SHA-256 e `.sig` antes de instalar.
- Homologação em máquinas físicas Windows/macOS e dispositivos físicos Android/iOS permanece pendente; o que foi efetivamente executado em CI/emulador/simulador está em `docs/desktop-mobile/HOMOLOGATION.md` §8.
