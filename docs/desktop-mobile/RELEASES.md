# Processo de releases — Korvetlia Suite 0.6.0

> **Direito às atualizações:** a licença comercial vigente inclui **direito
> vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo
> Korvetlia Suite efetivamente desenvolvidas e oficialmente disponibilizadas, sem
> pagamento adicional**. O atualizador 0.4.0 está implementado (feed assinado,
> staging, confirmação, backup, rollback e histórico); o feed oficial aponta para
> a GitHub Release publicada.

## 1. Política de assinatura e distribuição

- **Obrigatório em toda release:** APK/AAB Android assinados com keystore de
  release; manifesto do atualizador assinado em Ed25519; assinatura Ed25519
  destacada (`<arquivo>.sig`) e SHA-256 (`SHA256SUMS.txt`) de cada artefato/documento.
- **Opcional comercial:** Authenticode Windows, Developer ID/notarização Apple,
  provisioning/IPA iOS e publicação Google Play/App Store Connect. A ausência
  desses certificados **não bloqueia** compilação, teste, assinatura própria ou
  distribuição independente; os avisos de SmartScreen/Gatekeeper e a ausência de
  loja são documentados nas notas e no site.
- **iOS/iPadOS:** o app é sempre compilado e validado no simulador ARM64; IPA para
  dispositivo físico/App Store só é gerado quando conta Apple Developer,
  certificado e provisioning profile estiverem configurados. Sem eles, a release
  inclui `IOS-STATUS.txt` e não oferece IPA não assinado.

## 2. Versionamento e preservação

- SemVer atual do app: `0.6.0` (keyring sincronizado com o License Manager 1.2.0, ativação guiada com preview sem gravar, ajuda integrada e melhorias de licenciamento offline). Release anterior `v0.5.0` preservada.
- Tag comercial atual: **`v0.6.0`**. Tags existentes (`v0.1.0`, `v0.1.0-stable`, `v0.2.0`, `v0.5.0`, `v1.0.0`) não são reutilizadas nem movidas.
- `05_VERSOES_COMERCIAIS/v1.0.0/` permanece intacta (verificada por
  `sha256sum -c SHA256SUMS.txt`).
- Chaves: UOL de produção em `.korvetlia-private/lm-prod/` (não modificar);
  atualizador/release em `.korvetlia-private/updater/` (independente, `0600`);
  públicas em `shared/dashboard/kva-keyring.json` e `shared/updater-keyring.json`.

## 3. Pipeline de release (`dashboard-release.yml`)

Disparado por tag `v*` (publica) ou `workflow_dispatch` (apenas build/assemble
dry-run, sem publicar). Fail-closed para integridade, versão e artefatos:

1. **preflight:** versão do `Cargo.toml` = tag; bloqueia `v1.0.0`/`1.0.0`;
   revalida `v1.0.0` por SHA-256; exige keystore Android e
   `UPDATER_PRIVATE_KEY_PEM`; detecta segredos comerciais opcionais (sem imprimir
   valores).
2. **build-linux (x86_64/ARM64):** `.deb`/`.rpm`/`.AppImage`; valida formatos e
   executa smoke de instalação/execução headless/remoção do `.deb` e execução do
   AppImage com criação de banco em ambos os runners.
3. **build-windows (x86_64/ARM64):** NSIS (e MSI x64); assina com Authenticode se
   o certificado existir; valida PE/OLE; registra modo de assinatura.
4. **build-macos (Intel/Apple Silicon):** `.app` + DMG; Developer ID +
   hardened runtime + notarização/stapler se as credenciais existirem; senão
   assinatura ad-hoc e validação de montagem/bundle (aviso Gatekeeper documentado).
5. **build-android:** APK universal/por ABI + AAB assinados; `apksigner`/
   `jarsigner` obrigatórios; valida `versionName=0.6.0`/`versionCode=6000`.
6. **android-emulator:** instalação limpa do APK de release no emulador x86_64 API
   35, health/versão via loopback, reinstalação `-r` preservando `firstInstallTime`,
   nova execução e desinstalação completa; evidências (screenshot/logcat).
7. **build-ios:** simulador ARM64 sempre validado com evidências; IPA assinado
   somente com segredos Apple; caso contrário `IOS-STATUS.txt`.
8. **assemble-release:** SBOM CycloneDX, `THIRD_PARTY_NOTICES.md`, notas oficiais
   com hashes, manifesto do atualizador assinado, `.sig` Ed25519 por arquivo,
   `SHA256SUMS.txt` e `verify_release_artifacts.py` (escopo `independent` ou
   `full` quando há IPA assinado).
9. **publish-github-release:** somente em tag, no environment protegido `release`
   (revisor obrigatório `JonaDeBritoLabs`, `prevent_self_review=false`, tag policy
   `v*`); revalida artefatos antes de publicar; nunca reutiliza tag/release.
10. **publish-google-play / publish-app-store:** opcionais, somente com os
    respectivos segredos e (App Store) IPA assinado.

Scripts de apoio em `apps/korvetlia-suite-dashboard/scripts/`:
`check_release_readiness.py`, `sign_release_artifacts.py`,
`verify_release_artifacts.py`, `build_update_manifest_payload.py`,
`sign_update_manifest.py`.

## 4. Checklist antes de criar a tag `v0.6.0`

1. `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings`,
   `cargo test --locked`, `pnpm build`, `pnpm audit --prod`, `cargo audit`,
   `scripts/smoke.sh` e testes nativos de host aprovados.
2. `check_release_readiness.py` retorna 0 (Android + updater prontos).
3. Dry-run do workflow de release aprovado em todos os jobs de build, smoke e
   assemble, com `verify_release_artifacts.py` OK.
4. Homologação documentada com evidências reais (o que foi executado em CI/emulador/
   simulador/headless e o que permanece pendente em dispositivo físico/GUI).
5. Tag anotada `v0.6.0` no commit validado, push sem force; aprovar o deployment do
   environment `release` e acompanhar todos os jobs.
6. Verificar links/hashes/assinaturas dos assets publicados.
7. Criar `05_VERSOES_COMERCIAIS/v0.6.0/` com os artefatos publicados,
   `MANIFESTO.json` e `SHA256SUMS.txt`; nunca alterar `v1.0.0`.
8. Atualizar o website somente com links/hashes reais da release publicada,
   executar `check_site.py`, push na `main` do site e confirmar deploy/HTTP 200.

## 5. Matriz de suporte (evidência real × expectativa)

| Plataforma | Artefatos | Evidência de homologação |
|---|---|---|
| Linux x86_64 / ARM64 | `.deb`, `.rpm`, `.AppImage` | build + smoke `.deb` (instalar/executar/remover) e `.AppImage` (executar) em runners nativos; `.rpm` validado por listagem; GUI completa em outras distros pendente |
| Windows x86_64 / ARM64 | NSIS (x64/ARM64), MSI (x64) | compilado/validado PE/OLE; Authenticode somente se certificado presente; instalação GUI/desinstalação em dispositivo Windows pendente |
| macOS Intel / Apple Silicon | `.dmg` | build, arquitetura (lipo), assinatura (Developer ID ou ad-hoc), montagem/bundle; Gatekeeper/notarização conforme credenciais; execução GUI em dispositivo pendente |
| Android ARM64/ARMv7/x86_64/x86 | APK universal/por ABI + AAB | release keystore obrigatório; emulador x86_64 API 35 com instalação/execução/atualização/desinstalação; dispositivo físico/tablet/Play pendente |
| iOS/iPadOS ARM64 | IPA somente com conta Apple | simulador ARM64 validado em CI; dispositivo físico/IPA/App Store dependem de conta/provisioning Apple |
| Planilha XLSX/ODS/PDF | exportação nativa | XLSX/ODS homologados em LibreOffice Calc 26.2 + `calamine`; Excel Desktop/OnlyOffice/WPS/mobile pendentes |
| Atualizador | AppImage/NSIS/DMG + manifesto assinado | testes de fluxo local (check/download/apply/rollback); homologação em instaladores empacotados reais e feed oficial na release pendente |
