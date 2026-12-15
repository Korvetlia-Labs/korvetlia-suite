# Korvetlia Suite — spec do Buildozer (Android)
# Gerado/copiado pelo workflow build-android.yml para a raiz do staging.
# Versoes fixadas: ver docs/developer/CI_MULTIPLATFORM.md.
# NOTA: o CI acrescenta as chaves android.keystore/keyalias NO FIM deste
# arquivo — por isso existe SOMENTE a secao [app] (sem [buildozer] depois).
[app]
title = Korvetlia Suite
package.name = suite
package.domain = org.korvetlia
source.dir = .
version = 0.1.0
requirements = python3==3.11.9,kivy==2.3.2,cryptography,openpyxl==3.1.5
orientation = portrait,landscape
android.permissions =
android.api = 34
android.minapi = 24
# Padrao do buildozer 1.6 (38.0.0rc1) nao existe no canal estavel do SDK.
android.build_tools_version = 34.0.0
android.archs = arm64-v8a,x86_64
android.allow_backup = true
# Icone (copiado para o staging pelo CI a partir de packaging/icon.png)
icon.filename = icon.png
# Preset do Kivy (usa a Activity padrao do python-for-android)
android.intent_filters =
# Sem p4a.branch: o buildozer clona o branch padrao do python-for-android.
# (p4a.branch vazio quebra o clone: "Remote branch not found".)
# Assinatura de release: o CI injeta um keystore efemero de teste OU o
# keystore de producao a partir de Secrets (android.keystore etc.).
# Sem essas chaves, `buildozer android release` usa o keystore de debug
# apenas para o APK de teste — nunca para distribuicao publica.
