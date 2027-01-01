# Finalização técnica — Korvetlia Suite 0.5.0

## Escopo entregue

- Licenciamento offline v2 **KVS2 → KVR → KVA + KRL** no License Manager e no Dashboard, com cota finita configurável, emissão atômica, revogação/transferência, backup/restauração e rejeição de KVS1/chaves antigas.
- Nova chave de produção `key_0d4fd685edbeda4f` embutida sozinha no keyring do Dashboard; E2E real com keyring embutido 18/18.
- Correção da ACL do seletor nativo Tauri (origem remota local + permissões explícitas de diálogo/fs) e validações de exportação em todos os formatos.
- Release `v0.5.0` multiplataforma, documentação, website, screenshots reais e limpeza das releases/tags comerciais anteriores (backups preservados).

## Evidências

- Detalhes de testes, E2E, exportações e limites em `HOMOLOGATION.md`.
- Pós-publicação: ver `05_VERSOES_COMERCIAIS/v0.5.0/MANIFESTO.json`, `SHA256SUMS.txt`, `LEIA-ME.md` e logs de workflow registrados no commit de documentação final.

## Pendências externas mantidas

- IPA iOS assinado/TestFlight/App Store (conta Apple Developer, credencial de assinatura, provisioning e App Store Connect).
- Google Play (conta Play Console + service account).
- Authenticode Windows e Developer ID/notarização macOS (opcionais; avisos SmartScreen/Gatekeeper documentados).
- Homologação GUI/física em Windows/macOS e dispositivos Android/iOS reais (inclui execução do diálogo nativo Tauri em ambiente gráfico).
- Revisão jurídica profissional das minutas.
- Limites offline do licenciamento: revogação não instantânea; administrador local/clonagem de disco não são impedidos de forma absoluta.
