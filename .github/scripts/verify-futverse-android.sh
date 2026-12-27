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
adb shell settings put secure immersive_mode_confirmations confirmed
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

# FUTVERSE_WEB_READY can precede the first visible frame. Allow the launcher
# and its entrance animation to finish before capturing or interacting.
sleep 10

# Capture the real launcher. WebView accessibility dumps are unstable on this
# low-memory emulator, so navigation is verified with screenshots and process state.
adb shell screencap -p /sdcard/futverse-launcher-clear.png
adb pull /sdcard/futverse-launcher-clear.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-launcher-clear.png"

# wm size reports the emulator's natural portrait dimensions (1080x2400),
# while MainActivity is locked to landscape ROTATION_90 (2400x1080).
# Convert the visible landscape JOGAR center (570,510) to the input's natural
# portrait coordinates: x=510, y=2400-570=1830.
adb shell input tap 510 1830
sleep 5
adb logcat -d -v time > "$DIAG_DIR/after-play-logcat.txt" || true
adb shell wm size > "$DIAG_DIR/display-size.txt" 2>&1 || true
adb shell wm density > "$DIAG_DIR/display-density.txt" 2>&1 || true
adb shell dumpsys window windows > "$DIAG_DIR/windows-after-play.txt" 2>&1 || true
adb shell screencap -p /sdcard/futverse-save-selection.png
adb pull /sdcard/futverse-save-selection.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-save-selection.png"
if cmp -s "$DIAG_DIR/futverse-launcher-clear.png" "$DIAG_DIR/futverse-save-selection.png"; then
  echo "JOGAR tap did not produce a visibly different screen."
  adb logcat -d -v time > "$DIAG_DIR/full-logcat-after-play-failure.txt" || true
  adb shell dumpsys activity activities > "$DIAG_DIR/activities-after-play-failure.txt" 2>&1 || true
  exit 1
fi

# Back navigation is tested by returning to the launcher and comparing captures.
adb shell input keyevent 4
sleep 3
adb shell screencap -p /sdcard/futverse-launcher-after-navigation.png
adb pull /sdcard/futverse-launcher-after-navigation.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-launcher-after-navigation.png"
if cmp -s "$DIAG_DIR/futverse-save-selection.png" "$DIAG_DIR/futverse-launcher-after-navigation.png"; then
  echo "Back navigation did not visibly leave the save selection screen."
  exit 1
fi

adb shell dumpsys activity activities > "$DIAG_DIR/activities-after-navigation.txt"
if ! grep -q 'topResumedActivity=.*com.futverse.app/.MainActivity' "$DIAG_DIR/activities-after-navigation.txt"; then
  adb logcat -d -v time > "$DIAG_DIR/navigation-logcat.txt" || true
  echo "Futverse MainActivity did not remain resumed after navigation taps."
  exit 1
fi
adb logcat -d -b crash -v time > "$DIAG_DIR/crash-buffer-after-navigation.txt" || true
adb logcat -d -v time -s FUTVERSE_BOOT:E AndroidRuntime:E chromium:E WebViewFactory:E > "$DIAG_DIR/navigation-errors.txt" || true
if grep -Eq "FATAL EXCEPTION|Fatal signal|ANR in com\\.futverse\\.app" "$DIAG_DIR/crash-buffer-after-navigation.txt" "$DIAG_DIR/navigation-errors.txt"; then
  echo "Fatal Android error detected during launcher/save navigation."
  exit 1
fi
echo "FUTVERSE_ANDROID_STARTUP_AND_SAVE_NAVIGATION_VERIFIED"
