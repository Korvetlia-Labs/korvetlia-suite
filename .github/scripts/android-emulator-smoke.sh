#!/usr/bin/env bash
# Smoke real do APK Android no emulador (executado pelo workflow mobile).
# O android-emulator-runner executa cada linha do script em um shell separado;
# por isso o smoke fica neste arquivo único.
set -euo pipefail
cd "${GITHUB_WORKSPACE:-.}"
EV="android-emulator-evidence"
mkdir -p "$EV"
ls -lh android-artifacts | head -20

APK=$(find "$GITHUB_WORKSPACE/android-artifacts" -maxdepth 3 -name "*x86_64*debug*.apk" | head -1 || true)
if [ -z "$APK" ]; then
  APK=$(find "$GITHUB_WORKSPACE/android-artifacts" -maxdepth 3 -name "*universal*debug*.apk" | head -1 || true)
fi
echo "APK usado: $APK"
test -n "$APK"

adb install -r "$APK"
adb shell am start -W -n com.korvetlia.suite/.MainActivity | tee "$EV/start.txt"
sleep 15
PID=$(adb shell pidof com.korvetlia.suite | tr -d '\r' || true)
echo "PID=$PID"
echo "$PID" > "$EV/pid.txt"
test -n "$PID"

adb shell dumpsys activity activities | grep -E "mResumedActivity|topResumedActivity" | head -3 | tee "$EV/activity.txt" || true
adb exec-out screencap -p > "$EV/screenshot.png"
adb logcat -d > "$EV/logcat.txt"
if grep -E "FATAL EXCEPTION|Process: com.korvetlia.suite.*crashed" "$EV/logcat.txt"; then
  echo "CRASH DETECTADO"
  exit 1
fi

SOCK=$(adb shell cat /proc/net/unix | tr -d '\r' | grep -o 'webview_devtools_remote_[0-9]*' | head -1 || true)
echo "devtools socket: ${SOCK:-nenhum}"
if [ -n "$SOCK" ]; then
  adb forward tcp:9222 localabstract:"$SOCK" || true
  sleep 1
  curl -fsS http://127.0.0.1:9222/json > "$EV/devtools.json" || true
  head -c 1200 "$EV/devtools.json" || true
  PORT=$(python3 -c "import json,re; d=json.load(open('$EV/devtools.json')); print(next((m.group(1) for x in d for m in [re.search('http://127[.]0[.]0[.]1:([0-9]+)', x.get('url',''))] if m), ''))" 2>/dev/null || true)
  echo "porta local do backend: ${PORT:-desconhecida}"
  echo "${PORT:-}" > "$EV/backend_port.txt"
  if [ -n "$PORT" ]; then
    timeout 15 adb shell "printf 'GET /api/health HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n' | toybox nc 127.0.0.1 $PORT" > "$EV/health.txt" || true
    cat "$EV/health.txt" | tail -5 || true
    grep -q '"status":"ok"' "$EV/health.txt" && echo "health=ok" || echo "health=nao_confirmado"
  fi
fi

adb shell uiautomator dump /sdcard/window.xml >/dev/null 2>&1 || true
adb shell cat /sdcard/window.xml > "$EV/window.xml" 2>/dev/null || true
grep -o 'Korvetlia[^<"]*' "$EV/window.xml" | head -5 || true
ls -lh "$EV"
