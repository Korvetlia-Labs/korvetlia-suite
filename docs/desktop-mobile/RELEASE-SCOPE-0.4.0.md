# Decisão de escopo da release 0.4.0 — auditoria para aprovação (31/12/2026)

> **Estado:** nenhuma tag `v0.4.0`, nenhuma GitHub Release e nenhuma pasta
> `05_VERSOES_COMERCIAIS/v0.4.0/` foram criadas. Este documento apresenta a
> decisão técnica para aprovação do proprietário antes de qualquer publicação.

## 1. Estado real auditado

- `korvetlia-suite`: `main` = `e16ba7c00d107538c5cd89956066d63d37e084dd` (limpo).
- `korvetlia-suite-website`: `main` = `725a0be24ad6fa7be0a43fd1fee6e4417112b18f` (limpo).
- `korvetlia-suite-license-manager`: `main` = `41592b6c2eafb864b3bb75cf41db388ecfc17cac` (limpo).
- Não existe tag remota `v0.4.0` nem GitHub Release em nenhum dos três repositórios.
- `05_VERSOES_COMERCIAIS/v1.0.0/` íntegra (`sha256sum -c` OK).
- Environment `release` existe, com revisor obrigatório `JonaDeBritoLabs`,
  `prevent_self_review=false` e deployment policy somente para tags `v*`.
- Secrets presentes no repositório (nomes; valores nunca expostos):
  `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`,
  `ANDROID_KEY_PASSWORD`, `UPDATER_PRIVATE_KEY_PEM` (cadastrado em 31/12/2026;
  chave pública confere com `key_ef907f5edf4ed630` no keyring do atualizador).

### Resultado do `check_release_readiness.py`

| Área | Estado em 31/12/2026 | Observação |
|---|---|---|
| Android build | **PRONTO** | 4 secrets presentes; keystore de release válido nos builds CI |
| Atualizador (assinatura) | **PRONTO** | `UPDATER_PRIVATE_KEY_PEM` cadastrado; chave privada independente da UOL (não exibida) |
| Windows build | **BLOQUEADO** | faltam `WINDOWS_CERT_PFX_BASE64`, `WINDOWS_CERT_PASSWORD` |
| Apple build / iOS | **BLOQUEADO** | faltam certificado P12/senha, identidade, Team ID e provisioning profile |
| Notarização macOS | **BLOQUEADO** | faltam `APPLE_ID`, `APPLE_APP_SPECIFIC_PASSWORD`, `APPLE_TEAM_ID` |
| Google Play | **BLOQUEADO** | falta `GOOGLE_PLAY_SERVICE_ACCOUNT_JSON` (e conta Play) |
| App Store Connect | **BLOQUEADO** | faltam chave API P8, Key ID e Issuer ID (e conta Apple) |

O preflight oficial continua retornando **exit 1**; o workflow completo
`dashboard-release.yml` permanece fail-closed para o escopo multiplataforma.

## 2. Bloqueios obrigatórios × específicos de plataforma

### 2.1 Obrigatórios para a release completa (Caminho 1)

- Todos os secrets acima (Windows, Apple/notarização, Play, App Store Connect).
- Build macOS Apple Silicon (job cancelado repetidamente na fila do runner macOS)
  e build iOS assinado (sem conta Apple/provisioning).
- Homologação real de instalação/execução/atualização/desinstalação em Windows
  10/11 x64/ARM64, macOS Intel/Apple Silicon, distros Linux suportadas e
  dispositivos físicos Android/iOS/tablets.
- Feed HTTPS oficial do atualizador e teste de atualização/rollback com
  instaladores empacotados.

### 2.2 Específicos por plataforma

| Plataforma | Evidência atual | Bloqueio próprio |
|---|---|---|
| **Android** | APK universal/por ABI e AAB de release **assinados** com keystore de release (secrets); `apksigner`/`jarsigner` aprovados; emulador x86_64 API 35 com health 0.4.0, migrações 1–6 e sem crash; artifact baixado e `SHA256SUMS.txt` conferido localmente (`10/10 OK`) | Sem Google Play/service account; sem homologação em dispositivo físico/tablet/rotação/acessibilidade; AAB não é instalável diretamente pelo usuário; sem atualização automática fora de loja |
| **Linux x86_64/ARM64** | Builds `.deb`/`.rpm`/`.AppImage` compilados em CI; smoke `.deb` headless OK; testes nativos ARM64 OK | **Builds de validação não assinados** (sem chave de assinatura de pacote); sem homologação GUI nas distros; `.rpm`/`.AppImage` não executados; não podem ser promovidos a release comercial sem assinatura/homologação |
| **Windows x64/ARM64** | Builds NSIS/MSI compilados; testes nativos Rust x64 OK | Sem Authenticode; sem homologação GUI/instalação |
| **macOS Intel** | `.dmg` compilado; testes nativos Rust OK | Sem codesign/notarização/stapler; sem Gatekeeper/instalação |
| **macOS Apple Silicon** | Builds anteriores de validação; job 0.4.0 cancelado na fila macOS | Sem codesign/notarização; sem build final 0.4.0 validado |
| **iOS/iPadOS** | Simulador ARM64 executado (run histórico `52791724341`) | Sem certificado/provisioning/IPA/TestFlight/App Store; sem dispositivo físico |
| **Atualizador** | Código/fluxo local testados; secret de assinatura agora presente | Sem feed HTTPS oficial; sem pacotes desktop assinados; sem homologação de instaladores empacotados |

## 3. Caminho 1 — release multiplataforma completa

**Viabilidade:** **bloqueada**. Publicar apenas com todos os segredos, builds
assinados, homologação real e lojas; não há como cumprir os critérios atuais sem
providências externas. O workflow `dashboard-release.yml` já está preparado e
falha fechado no preflight.

## 4. Caminho 2 — primeira release com escopo limitado

### 4.1 Escopo tecnicamente possível

**Somente Android — distribuição direta de APK assinado via GitHub Release.**
É a única plataforma com artefatos **de release assinados** (não debug/validação)
e verificação de assinatura em CI. O AAB pode ser gerado e verificado no CI, mas
**não deve ser oferecido como download instalável ao usuário**; se incluído, deve
ser identificado como bundle para futura publicação na Google Play, não como app
instalável.

**Fora do escopo (bloqueados):** Linux, Windows, macOS Intel/Apple Silicon, iOS/
iPadOS, Google Play, App Store, atualizador desktop e feed de atualizações.

### 4.2 Verificações fail-closed exigidas para o escopo Android

1. Tag/versão: tag de escopo (`v0.4.0` ou `v0.4.0-android.1` — ver 4.3) deve
   corresponder a `0.4.0`; `v1.0.0` revalidada por SHA-256.
2. Secrets obrigatórios do escopo: apenas `ANDROID_KEYSTORE_*`; falhar se
   ausentes; nunca imprimir valores.
3. Build limpo no runner com `tauri android build` release assinado: APK
   universal, APK ARM64, ARMv7, x86_64, x86 e AAB; material de keystore `0600`
   removido em `always()`.
4. Verificação obrigatória de assinatura `apksigner verify` em cada APK release e
   `jarsigner -verify` no AAB; rejeitar `debug`, `unsigned` ou ausência de
   assinatura.
5. Verificar `package=com.korvetlia.suite`, `versionName=0.4.0`,
   `versionCode=4000`, ABIs e `allowBackup=false`/cleartext loopback.
6. Smoke no emulador x86_64 API 35 com `MainActivity`, `/api/health`
   (`version=0.4.0`, migrações 1–6), sem `FATAL EXCEPTION` e screenshot.
7. Empacotar **somente** APKs assinados + `RELEASE-NOTES.md` + `SHA256SUMS.txt` +
   `THIRD_PARTY_NOTICES.md` + SBOM CycloneDX; não incluir builds de validação,
   certificados, keystore, AAB como instalável ou artefatos de outras plataformas.
8. `verify_release_artifacts.py` em modo Android (ou verificador equivalente
   específico) deve falhar se faltar APK/assinatura/hash ou se houver arquivo de
   validação/não assinado.
9. Publicação da GitHub Release somente via environment protegido `release`
   (revisor obrigatório) e tag policy `v*`, sem upload ao Google Play.
10. Website atualizado **somente após** a publicação real, com links/hashes reais
    dos APKs Android e avisos explícitos de limitação; nenhum link fictício.

### 4.3 Consequência de versionamento/tag

- Se a tag **`v0.4.0`** for usada para a release Android limitada, uma futura
  release completa com Windows/macOS/iOS/Linux deverá usar outra versão/tag
  (ex.: `v0.4.1` ou `v0.5.0`), pois a tag não pode ser reutilizada.
- Alternativa que preserva `v0.4.0` para a release completa futura: usar uma tag
  de prévia limitada, por exemplo **`v0.4.0-android.1`**, e publicar como
  pré-release Android; isso não atende literalmente ao pedido de “primeira
  release oficial `v0.4.0`”, mas evita consumir a tag principal.

### 4.4 Riscos e limitações que precisam de aceite explícito

- **Homologação física:** o Android foi executado apenas em emulador x86_64 API
  35; ARMv7/ARM64/x86 físicos, tablet, rotação, teclado virtual, acessibilidade e
  baixa memória não foram testados. A política anterior não considera simulador
  substituto de homologação física. Publicar como “release oficial estável” exige
  aceite explícito desse risco ou homologação física prévia.
- **Canal:** sem Google Play, o usuário instala APK manualmente (“fontes
  desconhecidas”); não há atualização automática no app (o atualizador interno
  recusa mobile por design) nem revisão da Play.
- **Suporte:** clientes Windows/macOS/iOS/Linux não terão binários nesta release;
  o website e o comercial precisam declarar isso sem ambiguidade.
- **AAB:** não é instalável diretamente; não deve ser anunciado como download de
  usuário.
- **Licença:** a licença única do titular continua válida para todos os
  dispositivos/plataformas quando os demais apps forem publicados; nenhuma
  alteração de licença/EULA é necessária.

## 5. Recomendação técnica

1. **Caminho 1 (completo):** não publicar agora; permanece bloqueado por
   credenciais/contas externas, runner macOS e homologação física/GUI.
2. **Caminho 2 (limitado):** tecnicamente viável **somente como distribuição
   direta de APKs Android assinados via GitHub Release**, sem Google Play e sem
   AAB instalável. Entretanto, **recomendo não criar a tag nem publicar** até que
   o proprietário aprove explicitamente:
   - o escopo Android-only;
   - o uso da tag `v0.4.0` (consumindo a versão para Android apenas) ou de uma tag
     de prévia `v0.4.0-android.1`;
   - o aceite do risco de homologação física Android pendente e da ausência de
     Google Play/atualização automática; e
   - a atualização do website apenas com links/hashes reais do escopo aprovado.
3. Se a política comercial exigir homologação física antes de qualquer release
   oficial, a decisão correta é **manter bloqueado** até teste em dispositivo
   físico Android e/ou conclusão das credenciais multiplataforma.

**Nenhuma tag, release, upload ou alteração de website foi executada nesta
auditoria.** A aprovação do proprietário é o próximo passo obrigatório.

## 6. Decisão do proprietário (31/12/2026)

O proprietário **não aprovou o escopo limitado Android-only**. A decisão registrada é
continuar até a **primeira release oficial completa**, funcionando em todos os
sistemas operacionais e mobile, com o mecanismo de licença exato e validado. O
Caminho 2 (Android direto) **não deve ser executado**. Permanecem como pré-requisitos
obrigatórios antes da tag `v0.4.0`:

- credenciais Windows (Authenticode), Apple/notarização/provisioning iOS, Google Play
  e App Store Connect;
- builds assinados e verificados de todas as plataformas/arquiteturas;
- homologação real em Windows, macOS, distribuições Linux, Android e iOS/iPadOS
  (dispositivos físicos e GUIs);
- feed HTTPS oficial do atualizador e homologação de atualização/rollback.

Nenhuma tag, GitHub Release, pasta `05_VERSOES_COMERCIAIS/v0.4.0/` ou atualização de
downloads do website deve ser criada enquanto esses requisitos não forem cumpridos.
Licença única do titular (`KVS1`/Ed25519 offline) revalidada nesta data:
License Manager **127 testes OK**, Dashboard `serial_activation`/`mobile_identity`/`license`
**9 testes OK** (mesmo serial aceito em todos os dispositivos/plataformas; escopo
`*`/`uol-any-device-v1` e legado `uol-hw-v1` sem bloqueio por Computer ID).

## 7. Revisão de política de release — distribuição independente (31/12/2026)

A premissa da seção 6 foi revista por decisão do proprietário: **certificados
comerciais pagos não são pré-requisitos universais** para compilar, assinar com
chave própria, testar ou distribuir o software. A release completa agora abrange,
com verificação fail-closed:

- **Windows x64 e ARM64:** instaladores NSIS/MSI funcionais sem certificado
  comercial; Integridade por SHA-256 + assinatura Ed25519 própria além dos hashes;
  Authenticode opcional quando o certificado existir; aviso de SmartScreen
  documentado quando ausente.
- **Linux x86_64 e ARM64:** `.deb`, `.rpm` e `.AppImage`; validação de formato,
  instalação/execução/remoção `.deb` e execução `.AppImage` em CI nativo.
- **macOS Intel e Apple Silicon:** `.dmg` com assinatura ad-hoc e aviso de
  Gatekeeper documentado quando não houver Developer ID/notarização; Developer ID +
  notarização + stapler automaticamente quando as credenciais existirem.
- **Android:** APK universal/por ABI e AAB assinados com release keystore
  (obrigatório); validação em emulador API 35 de instalação limpa, health/versão,
  reinstalação `-r` preservando instalação e desinstalação completa.
- **iOS/iPadOS:** código, build e execução no simulador ARM64 validados em CI;
  configuração de IPA assinado preparada e executada quando houver conta Apple
  Developer/certificado/provisioning. Sem essa dependência externa, a release
  publica `IOS-STATUS.txt` e não oferece IPA não assinado como instalável.
- **Atualizador:** feed HTTPS oficial apontando para o manifesto assinado da
  release; verificação Ed25519/SHA-256; aplicação por AppImage (Linux), instalador
  NSIS silencioso (Windows, com backup/rollback do executável) e DMG (macOS, com
  backup/rollback do bundle `.app`); rollback do banco incluído.
- **Website:** atualizado com links/hashes reais somente após a publicação efetiva
  da GitHub Release.

Permanecem **obrigatórios** para qualquer release: keystore Android de release,
`UPDATER_PRIVATE_KEY_PEM`, assinaturas Ed25519 destacadas, `SHA256SUMS.txt`,
verificação fail-closed de artefatos e aprovação do environment protegido
`release`. Permanecem **opcionais/externos**: Authenticode, Developer
ID/notarização, conta Apple Developer/provisioning/App Store Connect, conta Google
Play, homologação em dispositivos físicos e revisão jurídica profissional.
