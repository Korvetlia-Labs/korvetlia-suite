#!/usr/bin/env bash
# Smoke real do APK Android de RELEASE no emulador (executado pelo workflow).
# Valida: instalação limpa, assinatura, launch, health/version via loopback,
# reinicialização do app, atualização/reinstalação preservando instalação (adb
# install -r), ausência de crash e desinstalação completa.
# O android-emulator-runner executa cada linha em shell separado; por isso o
# smoke fica neste arquivo único.
set -euo pipefail
cd "${GITHUB_WORKSPACE:-.}"
EV="android-emulator-evidence"
mkdir -p "$EV"
EXPECTED_VERSION="${EXPECTED_VERSION:-0.4.0}"
APKSIGNER="${ANDROID_HOME:-/usr/local/lib/android/sdk}/build-tools/37.0.0/apksigner"
echo "Versão esperada: $EXPECTED_VERSION"
ls -lh android-artifacts | head -20

APK=$(find "$GITHUB_WORKSPACE/android-artifacts" -maxdepth 3 -name "*android-x86_64.apk" | head -1 || true)
if [ -z "$APK" ]; then
  APK=$(find "$GITHUB_WORKSPACE/android-artifacts" -maxdepth 3 -name "*x86_64*release*.apk" ! -name "*unsigned*" | head -1 || true)
fi
if [ -z "$APK" ]; then
  APK=$(find "$GITHUB_WORKSPACE/android-artifacts" -maxdepth 3 -name "*universal*.apk" ! -name "*unsigned*" | head -1 || true)
fi
if [ -z "$APK" ]; then
  APK=$(find "$GITHUB_WORKSPACE/android-artifacts" -maxdepth 3 -name "*x86_64*debug*.apk" | head -1 || true)
fi
echo "APK usado: $APK"
test -n "$APK"
if [ -x "$APKSIGNER" ]; then
  "$APKSIGNER" verify --print-certs "$APK" > "$EV/apksigner.txt"
  echo "assinatura APK: presente"
else
  echo "::warning::apksigner ausente no job do emulador; assinatura já verificada no build-android"
fi

# Instalação limpa
adb wait-for-device
adb uninstall com.korvetlia.suite >/dev/null 2>&1 || true
adb install "$APK" | tee "$EV/install.txt"

check_running_app() {
  local tag="$1"
  adb shell am force-stop com.korvetlia.suite || true
  adb shell am start -W -n com.korvetlia.suite/.MainActivity | tee "$EV/start-${tag}.txt"
  sleep 12
  local pid
  pid=$(adb shell pidof com.korvetlia.suite | tr -d '\r' || true)
  echo "PID(${tag})=$pid"
  echo "$pid" > "$EV/pid-${tag}.txt"
  test -n "$pid"
  adb shell dumpsys activity activities | grep -E "mResumedActivity|topResumedActivity" | head -3 | tee "$EV/activity-${tag}.txt" || true
  adb exec-out screencap -p > "$EV/screenshot-${tag}.png"
  adb logcat -d > "$EV/logcat-${tag}.txt"
  if grep -E "FATAL EXCEPTION|Process: com.korvetlia.suite.*crashed" "$EV/logcat-${tag}.txt"; then
    echo "CRASH DETECTADO em ${tag}"
    exit 1
  fi
  local socks sock port health
  socks=$(adb shell cat /proc/net/unix | tr -d '\r' | grep -o 'webview_devtools_remote_[0-9]*' | sort -u || true)
  echo "devtools sockets(${tag}): ${socks:-nenhum}"
  test -n "$socks"
  # Prefere o socket do processo atual; se não existir, tenta cada socket vivo
  # (processos WebView antigos podem deixar socket remanescente por alguns ms).
  port=""
  for sock in $(echo "$socks" | grep "_${pid}$" || true) $(echo "$socks" | grep -v "_${pid}$" || true); do
    adb forward --remove-all >/dev/null 2>&1 || true
    if ! adb forward tcp:9222 localabstract:"$sock" >/dev/null 2>&1; then
      continue
    fi
    sleep 1
    if ! curl -fsS --max-time 5 http://127.0.0.1:9222/json > "$EV/devtools-${tag}.json" 2>/dev/null; then
      continue
    fi
    port=$(python3 - "$EV/devtools-${tag}.json" <<'PY'
import json, re, sys
try:
    data = json.load(open(sys.argv[1]))
except Exception:
    data = []
for x in data:
    m = re.search(r"http://127[.]0[.]0[.]1:([0-9]+)", x.get("url", ""))
    if m:
        print(m.group(1)); break
PY
)
    if [ -n "$port" ]; then
      echo "devtools socket(${tag})=$sock"
      echo "$sock" > "$EV/devtools-socket-${tag}.txt"
      break
    fi
  done
  echo "porta local do backend(${tag}): ${port:-desconhecida}"
  test -n "$port"
  echo "$port" > "$EV/backend_port-${tag}.txt"
  timeout 15 adb shell "printf 'GET /api/health HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n' | toybox nc 127.0.0.1 $port" > "$EV/health-${tag}.txt" || true
  cat "$EV/health-${tag}.txt" | tail -5 || true
  health=$(tr -d '\r' < "$EV/health-${tag}.txt")
  grep -q '"status":"ok"' <<< "$health"
  grep -q "\"version\":\"${EXPECTED_VERSION}\"" <<< "$health"
  echo "health(${tag})=ok version=${EXPECTED_VERSION}"

  adb shell uiautomator dump /sdcard/window.xml >/dev/null 2>&1 || true
  adb shell cat /sdcard/window.xml > "$EV/window-${tag}.xml" 2>/dev/null || true
  grep -o 'Korvetlia[^<"]*' "$EV/window-${tag}.xml" | head -5 || true
}

# 1) Execução inicial
check_running_app initial

# 2) Atualização/reinstalação (adb install -r) — preserva firstInstallTime
adb shell dumpsys package com.korvetlia.suite > "$EV/package-before.txt"
adb install -r "$APK" | tee "$EV/reinstall.txt"
adb shell dumpsys package com.korvetlia.suite > "$EV/package-after.txt"
FIRST_BEFORE=$(grep -m1 'firstInstallTime=' "$EV/package-before.txt" | tr -d '\r' || true)
FIRST_AFTER=$(grep -m1 'firstInstallTime=' "$EV/package-after.txt" | tr -d '\r' || true)
echo "firstInstallTime antes: $FIRST_BEFORE"
echo "firstInstallTime depois: $FIRST_AFTER"
test -n "$FIRST_BEFORE"
test "$FIRST_BEFORE" = "$FIRST_AFTER"
check_running_app updated

# 3) Desinstalação completa
adb uninstall com.korvetlia.suite | tee "$EV/uninstall.txt"
PKGS=$(adb shell pm list packages com.korvetlia.suite | tr -d '\r' || true)
if grep -q "package:com.korvetlia.suite" <<< "$PKGS"; then
  echo "ERRO: pacote permanece instalado após uninstall"
  exit 1
fi
echo "ok: desinstalação completa confirmada"
(cd "$EV" && find . -type f ! -name SHA256SUMS.txt -exec sha256sum {} \; | LC_ALL=C sort -k2 > SHA256SUMS.txt)
ls -lh "$EV"
