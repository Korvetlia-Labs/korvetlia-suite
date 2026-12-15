# iOS Keychain — Proteção da Identidade da Instalação

Adaptador: `IosKeychainStorage` em `app/infrastructure/secure_storage.py`.

## Estratégia

O Secure Enclave não expõe chaves Ed25519 genéricas ao Python; o material
privado da identidade fica como **item genérico do Keychain**:

- Classe: `kSecClassGenericPassword` (`genp`), serviço `korvetlia-suite`,
  conta = nome do segredo.
- Acessibilidade: `kSecAttrAccessibleWhenUnlockedThisDeviceOnly`
  (valor `ckau`) — só acessível com o aparelho desbloqueado e **não**
  sincroniza via iCloud (ThisDeviceOnly).
- Valor: material Ed25519 (PEM) em bytes. Nunca em arquivos do app.
- Chamadas via ctypes para `libSecurity` (SecItemAdd/CopyMatching/Delete)
  com CoreFoundation — sem dependência nova (libffi já vem no toolchain).

Erros mapeados: item não encontrado ⇒ `None`; duplicado ⇒ update
(delete+add); demais status ⇒ `SecureStorageUnavailable` (falha fechada).

## Limitações honestas

- A lógica (add/copy/delete, mapeamento de erros, classe de
  acessibilidade) é testada com backend falso em CI.
- A ponte ctypes→SecItem só é exercitável em runtime iOS real; o build de
  simulador do CI valida compilação/inicialização, não o uso do Keychain
  (a tela de licenciamento não é automatizada no simulador).
- Valores das constantes CFString seguem o header público `SecItem.h`;
  confirmar em aparelho antes de declarar validação completa.
