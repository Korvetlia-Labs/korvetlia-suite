# Assinaturas, credenciais e distribuição segura — Korvetlia Suite 0.4.0

> **Política vigente (31/12/2026):** certificados comerciais pagos **não são
> pré-requisitos universais** para compilar, testar, assinar com chave própria ou
> distribuir o software. Toda release inclui obrigatoriamente:
> (1) **SHA-256** de cada arquivo em `SHA256SUMS.txt`; (2) **assinatura Ed25519
> própria** destacada `<arquivo>.sig` para cada artefato/documento; (3) manifesto
> do atualizador assinado com a chave própria `key_ef907f5edf4ed630`; (4) APK/AAB
> Android assinados com o keystore de release. Certificados Authenticode,
> Developer ID/notarização Apple, provisioning iOS e credenciais Google Play/App
> Store Connect são **opcionais comerciais**: quando presentes habilitam
> assinatura reconhecida pelo SO e publicação em lojas; quando ausentes a
> distribuição independente continua válida com os avisos de SmartScreen/Gatekeeper
> documentados. Nada disso é simulado ou falsificado.

## 1. Chaves independentes (nunca misturar)

| Uso | Chave pública | Onde fica a privada | Observação |
|---|---|---|---|
| Licenciamento (`KVS2`/`KVA`/`KRL`) | `shared/dashboard/kva-keyring.json` 0.6.0 = exportado pelo LM operacional reinicializado: `key_995abcc12b90699f` ACTIVE, `key_e4b04fd4247805e9` REVOKED, `key_3214d5173b4664b9` RETIRED (histórica), `key_0d4fd685edbeda4f` RETIRED (histórica) | chave privada ACTIVE apenas em `~/.local/share/korvetlia/license-manager/license-manager.db` (cifrada, `0600`) | **Não modificar, não copiar, não reutilizar para updates; não expor sementes** |
| Assinatura própria de release + manifesto do atualizador | `key_ef907f5edf4ed630` em `shared/updater-keyring.json` | `.korvetlia-private/updater/updater-private.pem` (fora dos repositórios, `0600`) + secret CI `UPDATER_PRIVATE_KEY_PEM` | Independente da UOL; usada no manifesto e nas assinaturas destacadas `.sig`; **nunca embarcada no cliente** |
| Assinatura Android de release | Certificado da release keystore | GitHub Actions secrets `ANDROID_KEYSTORE_*` | **Obrigatória** para APK/AAB de produção; materializada em `$RUNNER_TEMP` `0600` e removida em `always()` |
| Assinatura Windows (Authenticode) | Certificado PFX | Secrets `WINDOWS_CERT_PFX_BASE64`, `WINDOWS_CERT_PASSWORD` | **Opcional comercial**; quando presente o workflow assina e exige `Get-AuthenticodeSignature = Valid` |
| Assinatura Apple (macOS/iOS) | Certificados/identidades Apple | Secrets `APPLE_CERTIFICATE_P12_BASE64`, `APPLE_CERTIFICATE_PASSWORD`, `APPLE_SIGNING_IDENTITY`, `APPLE_TEAM_ID`, `IOS_PROVISIONING_PROFILE_BASE64`, `IOS_PROVISIONING_PROFILE_SPECIFIER`, `APPLE_ID`, `APPLE_APP_SPECIFIC_PASSWORD` | **Opcional comercial**; sem isso macOS usa assinatura ad-hoc + aviso Gatekeeper e não há IPA público |
| Lojas | Service account Play / chave API App Store Connect | `GOOGLE_PLAY_SERVICE_ACCOUNT_JSON`, `APP_STORE_CONNECT_API_KEY_P8`, `APP_STORE_CONNECT_KEY_ID`, `APP_STORE_CONNECT_ISSUER_ID` | **Opcional**; jobs de loja só executam quando os segredos existem |

Regras:

- Nenhuma chave privada, senha, `.p12`, `.pfx`, `.pem`, keystore ou provisioning
  profile é versionado. `keystore.properties` está no `.gitignore` do projeto
  Android e é removido pelo workflow.
- O keyring público do atualizador contém apenas a chave pública; o cliente nunca
  recebe a privada.
- A chave do atualizador/release **não** é igual/derivada da chave UOL nem serve
  para assinar licenças; o par de chaves UOL permanece exclusivo do License
  Manager.
- `KORVETLIA_UPDATER_FEED_URL` deve apontar para `https://` em produção; o código
  rejeita `http://` fora de loopback (`127.0.0.1`/`localhost`/`::1`, apenas
  testes/homologação local).

## 2. Prontidão verificável (sem expor valores)

```bash
python3 apps/korvetlia-suite-dashboard/scripts/check_release_readiness.py
```

- **Obrigatório (distribuição independente):** `android_build` (4 secrets do
  keystore) e `updater_signing` (`UPDATER_PRIVATE_KEY_PEM`). Ambos **PRONTOS**.
  Exit code 0.
- **Opcional comercial:** `windows_build`, `apple_build_ios`,
  `macos_notarization`, `store_publishing`. Hoje **NÃO CONFIGURADOS** — não
  bloqueiam o build independente; `--require-commercial` restaura o modo estrito
  para quem exigir todos os canais comerciais.
- O workflow `dashboard-release.yml` faz a mesma separação no job `preflight`:
  falha fechado se faltar keystore Android ou chave do atualizador; registra os
  opcionais como disponíveis/ausentes e decide assinatura/lojas por execução.

## 3. Assinatura própria dos artefatos (Ed25519)

Formato de `<arquivo>.sig` (JSON):

```json
{
  "alg": "Ed25519",
  "key_id": "key_ef907f5edf4ed630",
  "value": "<base64 da assinatura de 64 bytes sobre o arquivo bruto>"
}
```

- Gerado por `apps/korvetlia-suite-dashboard/scripts/sign_release_artifacts.py`
  no `assemble-release`, com a chave privada materializada temporariamente do
  secret `UPDATER_PRIVATE_KEY_PEM` (`0600`, removida ao final do passo).
- O script confere que o `key_id` derivado da chave privada corresponde à chave
  `ACTIVE` do keyring público (`shared/updater-keyring.json`) antes de assinar.
- O verificador `verify_release_artifacts.py` falha fechado se algum arquivo não
  tiver `.sig`, se o `key_id` não estiver `ACTIVE` ou se a assinatura não validar.
  Também confere magic bytes, assinatura Android embutida, `SHA256SUMS.txt`,
  `update-manifest.json` (Ed25519 + URLs HTTPS oficiais) e ausência de nomes de
  validação/debug.
- Verificação manual (exemplo Linux/macOS, com Python + `cryptography`):

```python
import base64, hashlib, json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

path = Path("korvetlia-suite-0.4.0-linux-x86_64.AppImage")
sig = json.loads(Path(str(path) + ".sig").read_text())
keyring = json.loads(Path("shared/updater-keyring.json").read_text())
key = {k["key_id"]: k for k in keyring["keys"]}[sig["key_id"]]
assert key["status"] == "ACTIVE"
pub = base64.b64decode(key["public_key"])
assert sig["key_id"] == "key_" + hashlib.sha256(pub).hexdigest()[:16]
Ed25519PublicKey.from_public_bytes(pub).verify(
    base64.b64decode(sig["value"]), path.read_bytes()
)
print("assinatura Ed25519 válida")
```

## 4. Manifesto do atualizador

Formato: `korvetlia-update-manifest` v1 (ver `UPDATER.md`).
`build_update_manifest_payload.py` monta o payload com os artefatos desktop
(AppImage Linux x64/ARM64, NSIS Windows x64/ARM64, DMG macOS Intel/Apple Silicon)
e URLs `https://github.com/Korvetlia-Labs/korvetlia-suite/releases/download/<tag>/<arquivo>`;
`sign_update_manifest.py` assina com a chave privada do atualizador. O verificador
confirma `payload_sha256`, assinatura Ed25519, `key_id` ACTIVE e existência dos
arquivos referenciados.

## 5. Pipeline de release (`dashboard-release.yml`)

Disparado por **tag `v*`**; `workflow_dispatch` executa apenas dry-run/validação
sem publicar. Ambiente protegido `release` (revisor obrigatório
`JonaDeBritoLabs`, `prevent_self_review=false`, tag policy `v*`) controla a
publicação da GitHub Release.

1. **preflight:** valida versão (`Cargo.toml`) × tag (em tag push), proíbe
   `v1.0.0`/`1.0.0`, revalida `05_VERSOES_COMERCIAIS/v1.0.0/` por SHA-256, exige
   keystore Android + `UPDATER_PRIVATE_KEY_PEM`, detecta opcionais e publica
   resumo de escopo.
2. **build-linux (x86_64 e aarch64):** `tauri build --bundles deb,rpm,appimage`;
   valida `.deb`/`.rpm`/AppImage; smoke real de instalação/execução headless/
   remoção do `.deb` e execução do AppImage (criação do banco SQLite) em ambos os
   runners nativos.
3. **build-windows (x86_64 e ARM64):** NSIS (+MSI x64); assinatura Authenticode
   somente se os secrets estiverem presentes; sempre valida PE/OLE e hashes;
   registra explicitamente modo `authenticode` ou `none` (SmartScreen).
4. **build-macos (Intel e Apple Silicon):** compila `.app`; com certificado Apple
   assina Developer ID + hardened runtime, cria DMG, assina/notariza/grampeia
   quando há credenciais; sem certificado assina **ad-hoc**, valida
   `codesign --verify`, cria DMG e verifica montagem/bundle. Gatekeeper exibirá
   aviso no caso sem notarização (documentado nas notas).
5. **build-android:** APK universal + APKs por ABI (ARM64/ARMv7/x86_64/x86) + AAB
   assinados com release keystore; `apksigner verify` e `jarsigner -verify`
   obrigatórios; valida `package/versionName/versionCode` via `aapt`.
6. **android-emulator:** instala o APK de release em emulador x86_64 API 35
   (instalação limpa), valida launch/health/versão via loopback, executa
   reinstalação `adb install -r` preservando `firstInstallTime`, valida novamente
   e desinstala confirmando remoção completa; coleta screenshot/logcat.
7. **build-ios:** sempre compila e executa o app no simulador ARM64 e coleta
   evidências; com segredos Apple (certificado + provisioning) gera IPA assinado;
   sem segredos gera `IOS-STATUS.txt` explicando a dependência externa e **não**
   publica IPA não assinado.
8. **assemble-release:** baixa artefatos, gera SBOM CycloneDX, copia
   `THIRD_PARTY_NOTICES.md` e notas oficiais, assina manifesto do atualizador,
   assina cada artefato com Ed25519 próprio, gera `SHA256SUMS.txt`, anexa hashes
   às notas e executa `verify_release_artifacts.py` no escopo `independent`
   (Windows/Linux/macOS/Android + documentos) ou `full` (também exige IPA quando
   `ios_signing=true`).
9. **publish-github-release:** somente em push de tag; revalida artefatos com
   `verify_release_artifacts.py` e `sha256sum -c` antes de criar a GitHub Release
   (nunca reutiliza tag/release existente).
10. **publish-google-play / publish-app-store:** opcionais; só executam se
    `play_ready`/`appstore_ready` e IPA assinado estiverem presentes.

## 6. Distribuição independente e avisos por plataforma

- **Windows:** instaladores NSIS/MSI funcionam sem certificado comercial; o
  SmartScreen pode alertar "editor desconhecido" até reputação/certificado
  Authenticode. O usuário deve conferir SHA-256/Ed25519 antes de executar. Não
  declaramos aprovação do SmartScreen sem certificado.
- **Linux:** `.deb`, `.rpm` e `.AppImage` com dependências WebKitGTK 4.1; sem
  serviço proprietário. Integridade por SHA-256 + Ed25519 destacado.
- **macOS:** DMG independente com assinatura ad-hoc (sem credenciais) exige
  liberação do Gatekeeper (clique direito → Abrir, ou
  `xattr -d com.apple.quarantine`); com Developer ID + notarização o Gatekeeper
  aprova normalmente.
- **Android:** APKs assinados com keystore de release podem ser instalados
  manualmente (fontes desconhecidas) ou, com conta Play Console, enviados como
  AAB. O AAB não é instalável diretamente.
- **iOS/iPadOS:** a instalação em dispositivo físico e a App Store exigem conta
  Apple Developer, certificado de distribuição e provisioning profile. Sem essa
  dependência externa, a release valida o app no simulador e documenta a ausência
  de IPA em `IOS-STATUS.txt`; nenhum IPA não assinado é ofertado.

## 7. Habilitar assinatura comercial/lojas depois (sem alterar código)

Cadastrar os secrets no repositório (valores nunca em logs/commits) e reexecutar
o pipeline por nova tag (tags não são reutilizadas):

- Windows Authenticode: `WINDOWS_CERT_PFX_BASE64`, `WINDOWS_CERT_PASSWORD`.
- Apple/macOS/iOS: `APPLE_CERTIFICATE_P12_BASE64`, `APPLE_CERTIFICATE_PASSWORD`,
  `APPLE_SIGNING_IDENTITY`, `APPLE_TEAM_ID`, `APPLE_ID`,
  `APPLE_APP_SPECIFIC_PASSWORD`, `IOS_PROVISIONING_PROFILE_BASE64`,
  `IOS_PROVISIONING_PROFILE_SPECIFIER`.
- Google Play: `GOOGLE_PLAY_SERVICE_ACCOUNT_JSON`.
- App Store Connect: `APP_STORE_CONNECT_API_KEY_P8`,
  `APP_STORE_CONNECT_KEY_ID`, `APP_STORE_CONNECT_ISSUER_ID`.

O `check_release_readiness.py --require-commercial` passa a retornar 0 quando
todos estiverem presentes.

## 8. Lista completa de secrets

Obrigatórios (sempre): `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`,
`ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`, `UPDATER_PRIVATE_KEY_PEM`.

Opcionais comerciais: `WINDOWS_CERT_PFX_BASE64`, `WINDOWS_CERT_PASSWORD`,
`APPLE_CERTIFICATE_P12_BASE64`, `APPLE_CERTIFICATE_PASSWORD`,
`APPLE_SIGNING_IDENTITY`, `APPLE_TEAM_ID`, `APPLE_ID`,
`APPLE_APP_SPECIFIC_PASSWORD`, `IOS_PROVISIONING_PROFILE_BASE64`,
`IOS_PROVISIONING_PROFILE_SPECIFIER`, `GOOGLE_PLAY_SERVICE_ACCOUNT_JSON`,
`APP_STORE_CONNECT_API_KEY_P8`, `APP_STORE_CONNECT_KEY_ID`,
`APP_STORE_CONNECT_ISSUER_ID`.

Nunca cadastrar a chave privada UOL no repositório do Dashboard; o License
Manager permanece privado.
