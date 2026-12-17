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
version = 0.2.0
# Python 3.11.9 casado (python3 + hostpython3): o default atual do p4a
# (3.14) nao tem wheels Android de cryptography/charset_normalizer;
# 3.11 tem ecossistema completo. Kivy segue o default da receita p4a.
requirements = python3==3.11.9,hostpython3==3.11.9,kivy,cryptography,openpyxl==3.1.5,pyjnius
orientation = portrait,landscape
android.permissions =
android.api = 34
android.minapi = 24
# android.skip_update/sdk_path sao acrescentados pelo CI (apontam para o
# SDK do setup-android, que ja traz platform-34 + build-tools 34.0.0).
# Sem isso o buildozer tenta instalar o build-tools mais recente da lista
# (38.0.0rc1, inexistente no canal estavel) e falha.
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
