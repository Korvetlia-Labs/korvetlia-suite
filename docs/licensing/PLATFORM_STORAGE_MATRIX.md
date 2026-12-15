# Matriz de Armazenamento Seguro por Plataforma

Ordem de resolução em `get_default_storage()`: plataforma móvel primeiro
(Android/iOS), depois `keyring`, depois CLI do SO. **Sem backend seguro,
erro explícito — nunca texto puro silencioso.**

| Plataforma | Adaptador | Mecanismo | Estado de validação |
|---|---|---|---|
| Linux | `SecretToolStorage` (secret-tool/libsecret) ou `keyring` | Secret Service/KWallet | Código + testes de recusa sem backend; host dev sem secret-tool ⇒ `SecureStorageUnavailable` correto |
| Windows | `KeyringStorage` (se `keyring` instalado) | Credential Locker via keyring | Código pronto; validado quando a lib está presente (CI roda sem ela ⇒ recusa limpa) |
| macOS | `MacOSKeychainStorage` (`security` CLI) ou `keyring` | Keychain do macOS | Código pronto (CLI `security`); não exercitado em Mac real nesta etapa |
| Android | `AndroidKeystoreStorage` | Envelope AES-GCM, chave no Android Keystore, ciphertext no filesDir | Lógica testada com provedor fake; emulador sobe o app (Keystore real não exercitado automaticamente) |
| iOS | `IosKeychainStorage` | Item SecItem `genp`, `WhenUnlockedThisDeviceOnly`, via ctypes | Lógica testada com backend falso; ctypes→SecItem pendente de aparelho/simulador exercitado |
| Dev (opt-in) | `FileSecureStorage` | Arquivo `0600` | Somente com `KORVETLIA_ALLOW_INSECURE_DEV_STORAGE=1`; documentado como inseguro |

## Notas

- `keyring` é dependência **opcional** (import tardio): não infla o app
  onde não há backend.
- Builds de distribuição nunca ativam o modo dev-file automaticamente.
- Recuperação/transferência: ver `TRANSFER_AND_RECOVERY.md`.
