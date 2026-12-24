#!/usr/bin/env bash
set -euo pipefail

: "${FUTVERSE_APK:?FUTVERSE_APK was not exported by the APK preparation step}"
: "${RUNNER_TEMP:?RUNNER_TEMP is not set}"

DIAG_DIR="$RUNNER_TEMP/futverse-android-diagnostics"
mkdir -p "$DIAG_DIR"

if ! timeout 120 adb wait-for-device; then
  adb devices -l > "$DIAG_DIR/adb-devices.txt" || true
  echo "Android emulator did not become available within 120 seconds."
  exit 1
fi

if ! timeout 180 adb shell 'while [ "$(getprop sys.boot_completed)" != "1" ]; do sleep 1; done'; then
  adb devices -l > "$DIAG_DIR/adb-devices.txt" || true
  adb logcat -d -v time > "$DIAG_DIR/emulator-boot-logcat.txt" || true
  echo "Android emulator did not finish booting within 180 seconds."
  exit 1
fi

adb install -r "$FUTVERSE_APK"
adb shell am force-stop com.futverse.app || true
adb logcat -c
adb shell monkey -p com.futverse.app 1

READY=0
for attempt in $(seq 1 75); do
  if ! adb shell pidof com.futverse.app >/dev/null 2>&1; then
    echo "Futverse process is not running after launch attempt $attempt."
    break
  fi
  if adb logcat -d -s FUTVERSE_BOOT:I | grep -q 'FUTVERSE_WEB_READY'; then
    READY=1
    break
  fi
  sleep 1
done

adb logcat -d -b crash -v time > "$DIAG_DIR/crash-buffer.txt" || true
adb logcat -d -v time -s FUTVERSE_BOOT:E AndroidRuntime:E chromium:E WebViewFactory:E > "$DIAG_DIR/startup-errors.txt" || true

if [ "$READY" -ne 1 ]; then
  adb logcat -d -v time > "$DIAG_DIR/full-logcat.txt" || true
  adb shell screencap -p /sdcard/futverse-startup.png || true
  adb pull /sdcard/futverse-startup.png "$DIAG_DIR/" || true
  echo "Futverse did not report FUTVERSE_WEB_READY."
  exit 1
fi

adb shell dumpsys activity activities > "$DIAG_DIR/activities.txt"
adb shell screencap -p /sdcard/futverse-startup.png
adb pull /sdcard/futverse-startup.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-startup.png"
echo "FUTVERSE_ANDROID_STARTUP_VERIFIED"
