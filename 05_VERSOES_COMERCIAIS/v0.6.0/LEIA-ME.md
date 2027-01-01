# Korvetlia Suite 0.6.0 — pacote comercial publicado

- **Tag:** `v0.6.0` — **commit:** `8c1f617d79da77329bb47aeba7d9fd098aa5f787`
- **GitHub Release:** https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.6.0
- **Workflow:** run `53166059287` (environment protegido `release`, aprovação `JonaDeBritoLabs`)
- **Publicação:** 2027-01-01T17:07:46Z · **46 assets**
- **Licença:** PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. Licença vitalícia do titular mediante pagamento único, com atualizações gratuitas do mesmo produto e **limite finito e configurável de instalações** por licença (padrão 1; 1..100), cada instalação autorizada por uma **KVA individual** (fluxo offline KVS2 → KVR → KVA + KRL, Ed25519).

## Conteúdo (46 arquivos publicados)

- **Windows:** `windows-x86_64-setup.exe`, `windows-x86_64.msi`, `windows-aarch64-setup.exe` (sem Authenticode; aviso SmartScreen documentado).
- **Linux:** `linux-x86_64.{deb,rpm,AppImage}` e `linux-aarch64.{deb,rpm,AppImage}`.
- **macOS:** `macos-x86_64.dmg` e `macos-aarch64.dmg` (ad-hoc; aviso Gatekeeper documentado).
- **Android:** APK universal e por ABI (arm64/armv7/x86_64/x86) assinados + AAB universal (Google Play; não instalável diretamente).
- **iOS/iPadOS:** `korvetlia-suite-0.6.0-ios-arm64-unsigned.ipa` — **IPA ARM64 não assinado; não instala diretamente** em iPhone/iPad sem assinatura Apple Developer/credencial de assinatura/provisioning. App validado no simulador ARM64; ver `IOS-STATUS.txt`.
- `SHA256SUMS.txt`, `RELEASE-NOTES.md`, `SBOM-korvetlia-suite-0.6.0.cdx.json`, `THIRD_PARTY_NOTICES.md`, `update-manifest.json` (assinado em Ed25519, `key_ef907f5edf4ed630`) e `<arquivo>.sig` para cada arquivo.
- `MANIFESTO.json`: inventário dos 46 assets com tamanho, SHA-256, URL oficial, licenciamento (`key_995abcc12b90699f` ACTIVE; `key_e4b04fd4247805e9` REVOKED; `key_3214d5173b4664b9` e `key_0d4fd685edbeda4f` RETIRED históricas) e evidências.

## Verificação

```bash
cd 05_VERSOES_COMERCIAIS/v0.6.0
sha256sum -c SHA256SUMS.txt
# O verificador fail-closed roda sobre os 46 assets da release (antes dos metadados locais MANIFESTO.json/LEIA-ME.md):
TMP=$(mktemp -d)
cp * "$TMP"/
rm -f "$TMP"/MANIFESTO.json "$TMP"/LEIA-ME.md
python3 ../../apps/korvetlia-suite-dashboard/scripts/verify_release_artifacts.py \
  --dir "$TMP" --version 0.6.0 --scope independent
rm -rf "$TMP"
```

Resultado: **hashes OK** e verificador fail-closed **OK (46 arquivos)**. `MANIFESTO.json` e `LEIA-ME.md` são metadados locais desta pasta e não fazem parte dos 46 assets publicados. Nenhuma chave privada, senha ou keystore está nesta pasta.

## Principais mudanças da 0.6.0

- Keyring público sincronizado com o License Manager 1.2.0 (ACTIVE/REVOKED/RETIRED).
- Ativação guiada em etapas com conferência prévia (`POST /api/license/preview-kva`) e erros orientados em português simples.
- Minha Licença reorganizada e Ajuda integrada pesquisável com solução de problemas e glossário.
- License Manager 1.2.0 com reset operacional controlado, importação de chaves históricas públicas e guia rápido de primeiro uso.
