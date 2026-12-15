# CI de Licenciamento (sem segredos reais)

Todos os workflows executam `tests/licensing/` com **chaves efêmeras**
geradas em memória. Nenhuma chave real (desenvolvedor/produção) é
fornecida ao CI, e o teste de correspondência da chave de desenvolvedor
é **pulado** quando o arquivo externo não existe (caso do CI).

| Workflow | Runner | O que valida em licenciamento |
|---|---|---|
| `ci.yml` | Ubuntu | Suíte completa (80+ testes), ruff, drift de schema, SBOM no job Linux |
| `build-linux.yml` | Ubuntu | Idem + smoke do binário |
| `build-windows.yml` | Windows | Testes nativos no runner Windows |
| `build-macos.yml` | macOS 15 | Testes nativos no runner macOS |
| `build-android.yml` | Ubuntu + SDK/NDK/JDK | Testes no host + APK/AAB + smoke em emulador (inicialização) |
| `build-ios.yml` | macOS 15 + Xcode | Testes no host + build simulador/dispositivo não-assinado |

Armazenamento seguro em CI: adaptadores reais são exercitados apenas
onde o SO os oferece; a lógica móvel (envelope/Keychain) é testada com
backends falsos. Nenhum artefato de CI contém chaves privadas (a chave
de instalação só existe no dispositivo do usuário).
