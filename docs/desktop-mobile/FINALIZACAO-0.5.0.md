# Finalização técnica — Korvetlia Suite 0.5.0

## Escopo entregue

- Licenciamento offline v2 **KVS2 → KVR → KVA + KRL** no License Manager e no Dashboard, com cota finita configurável, emissão atômica, revogação/transferência, backup/restauração e rejeição de KVS1/chaves antigas.
- Nova chave de produção `key_0d4fd685edbeda4f` embutida sozinha no keyring do Dashboard; E2E real com keyring embutido 18/18.
- Correção da ACL do seletor nativo Tauri (origem remota local + permissões explícitas de diálogo/fs) e validações de exportação em todos os formatos.
- Release `v0.5.0` multiplataforma, documentação, website, screenshots reais e limpeza das releases/tags comerciais anteriores (backups preservados).

## Evidências

- Detalhes de testes, E2E, exportações e limites em `HOMOLOGATION.md`.
- **Publicação validada:** tag `v0.5.0` (commit `b8b05c2`), workflow `53152896605` `success` (environment `release` aprovado por `JonaDeBritoLabs`), release publicada em `2027-01-01T15:08:19Z` com 46 assets; pacote `05_VERSOES_COMERCIAIS/v0.5.0/` com `sha256sum -c` OK e `verify_release_artifacts.py --scope independent` OK (46 arquivos); website publicado (run `53156745797`). Releases/tags antigas `v0.4.0`/`v0.4.1` removidas do GitHub após a validação; backups em `.korvetlia-backups/pre-v0.5.0-20270101T140043Z/`. Detalhes em `HOMOLOGATION.md`.

## Pendências externas mantidas

- IPA iOS assinado/TestFlight/App Store (conta Apple Developer, credencial de assinatura, provisioning e App Store Connect).
- Google Play (conta Play Console + service account).
- Authenticode Windows e Developer ID/notarização macOS (opcionais; avisos SmartScreen/Gatekeeper documentados).
- Homologação GUI/física em Windows/macOS e dispositivos Android/iOS reais (inclui execução do diálogo nativo Tauri em ambiente gráfico).
- Revisão jurídica profissional das minutas.
- Limites offline do licenciamento: revogação não instantânea; administrador local/clonagem de disco não são impedidos de forma absoluta.
