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
for attempt in $(seq 1 90); do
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

dump_ui() {
  adb shell uiautomator dump /sdcard/futverse-window.xml >/dev/null 2>&1
  adb pull /sdcard/futverse-window.xml "$DIAG_DIR/window.xml" >/dev/null 2>&1
  test -s "$DIAG_DIR/window.xml"
}

find_text_center() {
  python3 - "$DIAG_DIR/window.xml" "$1" <<'PY'
import re, sys, xml.etree.ElementTree as ET
root = ET.parse(sys.argv[1]).getroot()
needle = sys.argv[2].casefold()
for node in root.iter("node"):
    text = (node.attrib.get("text", "") + " " + node.attrib.get("content-desc", "")).strip()
    if needle in text.casefold():
        match = re.search(r"\\[(\\d+),(\\d+)\\]\\[(\\d+),(\\d+)\\]", node.attrib.get("bounds", ""))
        if match:
            x1, y1, x2, y2 = map(int, match.groups())
            print((x1+x2)//2, (y1+y2)//2)
            raise SystemExit(0)
raise SystemExit(1)
PY
}

tap_text() {
  local point
  point="$(find_text_center "$1")" || return 1
  read -r x y <<< "$point"
  adb shell input tap "$x" "$y"
}

# Dismiss Android's one-time immersive-mode confirmation if it is shown.
if dump_ui && find_text_center "Got it" >/dev/null 2>&1; then
  tap_text "Got it"
  sleep 2
fi

# Verify the native launcher can open the real save-selection screen.
if ! dump_ui || ! find_text_center "JOGAR" >/dev/null 2>&1; then
  adb shell screencap -p /sdcard/futverse-launcher-navigation-error.png || true
  adb pull /sdcard/futverse-launcher-navigation-error.png "$DIAG_DIR/" || true
  adb logcat -d -v time > "$DIAG_DIR/navigation-logcat.txt" || true
  echo "Native launcher button JOGAR was not exposed to Android accessibility."
  exit 1
fi

tap_text "JOGAR"
SAVE_SCREEN=0
for attempt in $(seq 1 20); do
  sleep 1
  if dump_ui && find_text_center "SELECIONAR CARREIRA" >/dev/null 2>&1; then
    SAVE_SCREEN=1
    break
  fi
done
if [ "$SAVE_SCREEN" -ne 1 ]; then
  adb shell screencap -p /sdcard/futverse-save-navigation-error.png || true
  adb pull /sdcard/futverse-save-navigation-error.png "$DIAG_DIR/" || true
  adb logcat -d -v time > "$DIAG_DIR/navigation-logcat.txt" || true
  echo "JOGAR did not open the native save-selection screen."
  exit 1
fi
adb shell screencap -p /sdcard/futverse-save-selection.png
adb pull /sdcard/futverse-save-selection.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-save-selection.png"

# Verify the save-selection back action returns to the launcher.
if ! tap_text "VOLTAR"; then
  echo "Save-selection screen did not expose the VOLTAR action."
  exit 1
fi
sleep 2
if ! dump_ui || ! find_text_center "JOGAR" >/dev/null 2>&1; then
  adb shell screencap -p /sdcard/futverse-back-navigation-error.png || true
  adb pull /sdcard/futverse-back-navigation-error.png "$DIAG_DIR/" || true
  echo "VOLTAR did not return to the native launcher."
  exit 1
fi
adb shell screencap -p /sdcard/futverse-launcher-after-navigation.png
adb pull /sdcard/futverse-launcher-after-navigation.png "$DIAG_DIR/"
adb logcat -d -b crash -v time > "$DIAG_DIR/crash-buffer-after-navigation.txt" || true
adb logcat -d -v time -s FUTVERSE_BOOT:E AndroidRuntime:E chromium:E WebViewFactory:E > "$DIAG_DIR/navigation-errors.txt" || true
if grep -Eq "FATAL EXCEPTION|Fatal signal|ANR in com\\.futverse\\.app" "$DIAG_DIR/crash-buffer-after-navigation.txt" "$DIAG_DIR/navigation-errors.txt"; then
  echo "Fatal Android error detected during launcher/save navigation."
  exit 1
fi
echo "FUTVERSE_ANDROID_STARTUP_AND_NAVIGATION_VERIFIED"
