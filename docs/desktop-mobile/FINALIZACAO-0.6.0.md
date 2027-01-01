# Finalização técnica — Korvetlia Suite 0.6.0

**Data:** 2027-01-01 · **Escopo:** Dashboard 0.6.0 + License Manager 1.2.0 · release `v0.6.0` (46 assets) · website 0.6.0.

## 1. O que foi entregue

- **Keyring público sincronizado:** `shared/dashboard/kva-keyring.json` idêntico ao exportado pelo License Manager 1.2.0 operacional: `key_995abcc12b90699f` ACTIVE, `key_e4b04fd4247805e9` REVOKED, `key_3214d5173b4664b9` RETIRED histórica e `key_0d4fd685edbeda4f` RETIRED histórica. Nenhuma chave privada no Dashboard.
- **Ativação guiada no Dashboard 0.6.0:** boas-vindas → obter licença → identificação/KVR → importar KVA → conferir e ativar (via `POST /api/license/preview-kva`, sem gravar) → concluído; navegação Voltar/Avançar, opção “já tenho a KVA”, erros explicados em português simples com causa/orientação/código técnico.
- **Minha Licença e Ajuda:** tela de licença reorganizada com “Como usar sua licença” e detalhes técnicos recolhíveis; Ajuda com pesquisa, solução de problemas de ativação e glossário (KVS2, KVR, KVA, KRL, cota).
- **License Manager 1.2.0:** reset operacional controlado (`reset --confirm RESET-OPERATIONAL-DATA` / `POST /api/maintenance/reset`), transacional/idempotente, valida a chave ACTIVE antes de excluir, preserva administrador/Chave Mestra/chaves/configurações/produto padrão; importação de âncoras públicas históricas (`key import-historical` / `POST /api/keys/import-historical`); schema SQLite v3; guia rápido de 7 passos e ajuda contextual.
- **Reinicialização operacional autorizada:** sem a senha do administrador antigo, o banco operacional anterior e backups foram arquivados em `.korvetlia-backups/pre-reinit-*/operational-old` (e `.korvetlia-backups/pre-reset-*`); novo administrador com senha aleatória forte em `.korvetlia-private/operational/credentials.json` (0600, fora do Git); nova chave ACTIVE `key_995abcc12b90699f`; chaves antigas importadas como públicas `RETIRED`/`REVOKED`; reset oficial e idempotência validados; backup pós-reinicialização criado e restaurado em diretório isolado com integridade OK, autenticação/reset OK e keyring restaurado idêntico ao embutido.

## 2. Testes e evidências reais

| Verificação | Resultado |
|---|---|
| License Manager `cargo test --workspace` | **148 passed, 0 failed** |
| License Manager clippy/fmt | **OK** |
| Dashboard `cargo test --locked` | **85 passed, 0 failed** |
| Dashboard clippy/fmt e frontend `pnpm build` | **OK** |
| Smoke real (`scripts/smoke.sh`) | **69/69 API + 25/25 telas reais** em Chrome headless |
| E2E real LM↔Dashboard com keyring embutido (sem env) e banco operacional copiado | **20/20 OK** (KVS2→KVR→KVA, preview sem gravar, ativação, XLSX/ODS, persistência após reinício real, reuso/cota, KRL/revogação, bloqueio de exportação) |
| Restauração do backup pós-reinicialização | **OK** (`integrity_check=ok`, 4 chaves, chave ativa correta, keyring idêntico) |
| `sha256sum -c SHA256SUMS.txt` (release) | **OK (46 arquivos)** |
| `verify_release_artifacts.py --version 0.6.0 --scope independent` | **OK (46 arquivos)** |
| Website `python3 scripts/check_site.py` | **OK — 19 páginas, 17.603 verificações, 0 falhas** |

## 3. Publicação

- Tag anotada `v0.6.0` → commit `8c1f617d79da77329bb47aeba7d9fd098aa5f787`; workflow `53166059287` `success`; environment `release` aprovado; GitHub Release `2027-01-01T17:07:46Z` com 46 assets (não draft, não prerelease).
- `05_VERSOES_COMERCIAIS/v0.6.0/` com 46 assets baixados, `MANIFESTO.json`, `LEIA-ME.md` e `SHA256SUMS.txt`; `v0.5.0` e `v1.0.0` preservadas sem alteração.
- Website commit `d41ca6d` publicado no GitHub Pages (run `53171346945` success; HTTP 200); capturas reais do Dashboard 0.6.0 (`dashboard-minha-licenca.png`, `dashboard-exportar-planilha.png`, nova `dashboard-ajuda.png`).
- **Preservação de releases:** a `v0.5.0` estava ausente no remoto no momento da verificação; foi restaurada a partir do pacote local preservado (`05_VERSOES_COMERCIAIS/v0.5.0`, 46 assets, `sha256sum -c` OK) e confirmada HTTP 200; `v0.6.0` permanece Latest.
- AppImage 0.6.0 copiado para `~/Downloads/korvetlia-suite-0.6.0-linux-x86_64.AppImage` (SHA-256 `a78400dab83138fd5dcc02b1ac05238516c086f66b7b51051fb8de373e05d37c`); License Manager 1.2.0 em `~/Downloads/korvetlia-license-manager`.

## 4. Limitações e pendências externas

- IPA iOS é **não assinado** e não instalável diretamente; TestFlight/App Store exigem conta Apple Developer/provisioning.
- Windows sem Authenticode; macOS com assinatura ad-hoc sem notarização (avisos SmartScreen/Gatekeeper documentados).
- Google Play/App Store Connect e assinaturas comerciais pagas dependem de credenciais/contas externas.
- Homologação física/GUI em Windows/macOS e dispositivos móveis reais permanece pendente; builds Tauri são exercitados no CI. Execução GUI nativa local continua limitada pela ausência de WebKitGTK/GTK no ambiente.
- A senha do administrador antigo não foi recuperada (por design); a credencial nova está no arquivo local 0600 indicado. A chave `key_3214d5173b4664b9` ficou `RETIRED` (somente pública), não sendo mais usada para assinar.
