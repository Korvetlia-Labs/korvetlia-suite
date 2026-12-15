# Validação de Build Android — Estado e Próximos Passos

Runner: Ubuntu + JDK 17 + Android SDK 34/build-tools 34 (setup-android)
+ Buildozer 1.6.0 (Python do sistema) + python-for-android. Spec:
`packaging/android/buildozer.spec` (staging `.build/app-src`).

## Cadeia de fixes já aplicados (cada um destravou a próxima etapa)

| # | Erro observado | Correção |
|---|---|---|
| 1 | `ndk;26.3.11579265` inexistente | NDK removido do setup; buildozer baixa o seu (r28c, recomendado pelo p4a) |
| 2 | Spec sem seção `[app]` | `[app]` adicionada |
| 3 | `p4a.branch` vazio → clone quebra | Linha removida |
| 4 | Buildozer `pip -q --user` falha em venv | Buildozer no Python do sistema + deps pré-instaladas visíveis |
| 5 | `cython` não encontrado | Cython do buildozer (`<3.0`) no PATH |
| 6 | build-tools latest = `38.0.0rc1` inexistente | `android.sdk_path` (setup-android) + `android.skip_update=true` |
| 7 | `tools/bin/sdkmanager` layout antigo | Symlink `tools → cmdline-tools/latest` (diretório inteiro) |
| 8 | libffi: `LT_SYS_SYMBOL_USCORE` undefined | `libltdl-dev` + `ACLOCAL_PATH=/usr/share/aclocal` (documentado na própria receita p4a) |
| 9 | python3 3.14 sem wheels Android (cryptography/charset) | Pin casado `python3==3.11.9,hostpython3==3.11.9` |

Progresso real: receitas Android compilando (python3.11 stdlib, SDL2
arm64-v8a em diante) nos últimos runs executados.

## Pendente (bloqueado por billing, não por código conhecido)

1. Regularizar o GitHub Actions (ver `GITHUB_ACTIONS_BILLING.md`).
2. Redisparar `build-android` (cache de NDK/receitas já configurado).
3. Validar: APK com ABIs `arm64-v8a` + `x86_64` (step automático),
   AAB release (keystore efêmera de CI), instalação/inicialização no
   emulador (x86_64 = emulação) e, quando possível, exercício da tela
   de licenciamento/Keystore no emulador.
4. `armeabi-v7a` somente se houver demanda (hoje: arm64-v8a + x86_64).
