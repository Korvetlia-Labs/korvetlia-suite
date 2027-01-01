# PROJECT_STATUS — Korvetlia Suite 0.5.0

**Atualizado em:** 2027-01-01 · **Release oficial atual:** `v0.5.0`

## Estado por componente

| Componente | Estado | Evidência |
|---|---|---|
| Dashboard 0.5.0 (Rust + React/Vite + Tauri 2) | Implementado, testado e publicado | `cargo test`, clippy/fmt, `pnpm build`, smoke 69/69 API + 25/25 telas reais, E2E 18/18 com keyring embutido |
| Licenciamento offline KVS2 → KVR → KVA + KRL | Implementado e testado | Testes `kva_activation`, unitários `kva.rs`, LM `cargo test`, E2E produção, cota/atomicidade/rollback/KRL |
| Correção ACL do seletor nativo | Implementada e validada estaticamente + exportações de API | `capabilities/default.json`, `scripts/verify_acl.py`, smoke de formatos; execução GUI Tauri real depende de runtime gráfico/CI |
| License Manager 1.1.0 | Implementado e testado | `cargo test --workspace`, clippy/fmt, UI Autorizações KVA, SQLite v2, backup/restauração |
| Planilha completa XLSX/ODS/PDF (139 abas) | Implementada e testada | Exportação nativa com/sem dados, roundtrip de importação, ODS mimetype, PDF |
| Release `v0.5.0` | Publicada | GitHub Release com artefatos Windows/Linux/macOS/Android + IPA iOS não assinado, hashes, `.sig`, SBOM, manifesto assinado |
| Website | Atualizado e publicado (GitHub Pages) | Links v0.5.0, licenciamento KVA, capturas reais, `check_site.py` OK |
| `05_VERSOES_COMERCIAIS/v1.0.0/` | Preservada intacta | `sha256sum -c SHA256SUMS.txt` OK |

## Pendências externas (não bloqueiam a distribuição independente)

- IPA iOS assinado / TestFlight / App Store: conta Apple Developer, credencial de assinatura e provisioning (o IPA não assinado está na release, rotulado).
- Google Play: conta Play Console + service account (AAB assinado já incluído).
- Authenticode Windows e Developer ID/notarização macOS: opcionais; avisos SmartScreen/Gatekeeper documentados.
- Homologação GUI/física em Windows/macOS/dispositivos Android/iOS reais e execução do diálogo nativo Tauri em ambiente gráfico.
- Revisão jurídica profissional das minutas.
- Limites offline do licenciamento: revogação não instantânea; administrador local/clonagem de disco não são impedidos de forma absoluta.

## Segurança e limites honestos

- Apenas chaves públicas no Dashboard; chave privada administrativa cifrada no License Manager.
- O licenciamento impede forjar autorizações KVS2/KVA/KRL, alterar cota ou reutilizar KVA entre instalações sem a chave privada administrativa; não é DRM inviolável contra administrador local ou clonagem integral do disco.
- Backups locais de releases antigas e do banco/chaves permanecem em `.korvetlia-backups/` (fora do Git); releases/tags comerciais antigas do GitHub foram removidas após a publicação validada da 0.5.0.
