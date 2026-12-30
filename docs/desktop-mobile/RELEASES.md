# Processo de releases — Dashboard 0.3.0 (em desenvolvimento, não publicado)

> **Direito às atualizações:** a licença comercial vigente inclui **direito
> vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo
> Korvetlia Suite efetivamente desenvolvidas e oficialmente disponibilizadas, sem
> pagamento adicional**. O atualizador 0.3.0 está implementado (feed assinado,
> staging, confirmação, backup, rollback e histórico), mas **nenhum feed/release
> oficial foi publicado** e não há modalidade de atualização paga.

## 1. O que existe hoje (artefatos de validação, NÃO comercial)

| Artefato | Estado | Observação |
|---|---|---|
| Núcleo Rust + UI local Linux x86_64 | Compilado, testado e empacotado | Testes, smoke API/UI, exportação XLSX/ODS/PDF, ativação |
| Runtime local `korvetlia-suite-dashboard` | Compilado/testado | CLI standalone (`--port`, `--data-dir`, `demo-data`) |
| Linux `.deb`/`.rpm`/`.AppImage` x86_64 e ARM64 | Compilado/empacotado em CI; **não assinado** | `.deb` x64 instalado/executado 25 s sob Xvfb e removido em CI; outras distros não homologadas |
| Windows x86_64 NSIS `.exe` + `.msi`; ARM64 NSIS `.exe` | Compilado/empacotado em CI; **sem Authenticode** | Testes Rust nativos Windows x64 OK; instalação/execução GUI não homologada |
| macOS Intel e Apple Silicon `.app`/`.dmg` | Compilado/empacotado em CI; **sem codesign/notarização** | Testes Rust nativos macOS em CI; Gatekeeper/instalação não homologados |
| Android ARM64/ARMv7/x86_64/x86 debug APKs | Compilado/empacotado em CI; **debug keystore do runner** | Apenas validação/instalação de teste; execução em emulador x86_64 documentada |
| Android APK universal release + AAB universal release | Compilado/empacotado em CI; **NÃO ASSINADOS** | Não instaláveis como release; AAB não enviado ao Google Play |
| iOS/iPadOS ARM64 simulador/dispositivo | Compilado em CI macOS/Xcode; **sem assinatura/provisioning** | Sem IPA assinado, TestFlight ou App Store |
| Atualizador (feed/staging/rollback) | Implementado/testado localmente | Sem feed HTTPS de produção, sem artefatos assinados publicados |
| Tags/GitHub Releases/pasta comercial nova/deploy do site | **Nenhum** | Publicação depende de assinaturas, homologação e autorização expressa |

Os artefatos acima são **artifacts de workflow** (retenção curta), não releases.
Hashes, run IDs e evidências ficam em `validation-builds-0.3.0.md` e
`HOMOLOGATION.md`.

## 2. Versionamento e preservação

- App: `0.3.0` em `Cargo.toml`/`package.json`/`tauri.conf.json`.
- `05_VERSOES_COMERCIAIS/v1.0.0/` permanece **congelada e intocada** (verificada
  por `sha256sum -c SHA256SUMS.txt`).
- Nenhuma tag nova; tags existentes (`v0.1.0`, `v0.1.0-stable`, `v0.2.0`,
  `v1.0.0`) não são reutilizadas.
- Chaves: UOL de produção em `.korvetlia-private/lm-prod/` (não modificar);
  atualizador em `.korvetlia-private/updater/` (independente, `0600`); públicas em
  `shared/dashboard/uol-keyring.json` e `shared/updater-keyring.json`.
- `v1.0.0` e o website público não são alterados por rotinas de build.

## 3. Checklist de release comercial (somente após condições)

1. **Código:** `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`,
   `cargo test --locked`, `pnpm build`, smoke API/UI e testes nativos de host
   aprovados; SBOM/THIRD_PARTY_NOTICES regenerados.
2. **Assinaturas (bloqueadas externamente):** Authenticode Windows, codesign +
   hardened runtime + notarização/stapling macOS, Android release keystore/Play,
   iOS certificados/provisioning/App Store Connect, chave do atualizador no CI
   (secrets separados; nunca misturar com UOL) — ver `SIGNING.md`.
3. **Homologação real:** instalação limpa, primeira abertura, ativação por serial,
   CRUD, financeiro/estoque/produção, relatórios/DRE, importação/exportação,
   planilhas/PDF, backup/restauração, fechamento/reinício, atualização/migração,
   rollback, desinstalação/reinstalação em cada SO/arquitetura da matriz,
   incluindo mobile em emulador/simulador/dispositivo e testes offline.
4. **Artefatos:** gerar pacotes assinados, hashes SHA-256, tamanho, SBOM e notas.
5. **Manifesto do atualizador:** montar payload com URLs HTTPS, hashes e tamanhos;
   assinar com `scripts/sign_update_manifest.py` usando a chave do atualizador;
   validar `/api/updates/verify` e teste de atualização/rollback em instalação limpa.
6. **Nova versão comercial:** criar pasta nova em `05_VERSOES_COMERCIAIS/` (sem
   tocar `v1.0.0`), manifesto/hashes, tag nova e GitHub Release **somente com
   autorização expressa**; nunca publicar artefatos não assinados como estáveis.
7. **Website/documentação:** atualizar Downloads somente com links/hashes reais
   assinados e homologados; rodar `scripts/check_site.py`; deploy apenas com
   autorização expressa.

## 4. Matriz de suporte (estado real × expectativa)

| Plataforma | Estado real (30/12/2026) |
|---|---|
| Linux x86_64 | Runtime testado; `.deb` instalado/executado headless em CI; `.rpm`/`.AppImage` gerados (não executados); não assinado |
| Linux ARM64 | Testes Rust nativos OK; pacotes gerados; execução em dispositivo/VM não homologada |
| Windows x86_64 / 11 ARM64 | Compilados/empacotados (NSIS/MSI x64, NSIS ARM64) sem Authenticode; testes Rust x64 OK; instalação/execução GUI não homologada |
| macOS Intel / Apple Silicon | `.app`/`.dmg` compilados sem assinatura/notarização; testes Rust macOS em CI; Gatekeeper/instalação não homologados |
| Android ARM64/ARMv7/x86_64/x86 | APKs debug + APK/AAB release **não assinados**; emulador x86_64 executado (ver `HOMOLOGATION.md`); dispositivo físico/Play bloqueados |
| iOS/iPadOS ARM64 | Build sem assinatura em CI; dispositivo físico/App Store bloqueados |
| Planilha XLSX/ODS | Homologada em LibreOffice Calc 26.2 (Linux) + `calamine`; Excel Desktop/OnlyOffice/WPS/mobile não homologados |
| Atualizador | Implementado/testado localmente; sem release/feed oficial assinado |
