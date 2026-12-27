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

dump_ui() {
  local name="$1"
  adb shell uiautomator dump "/sdcard/$name" >/dev/null
  adb pull "/sdcard/$name" "$DIAG_DIR/$name" >/dev/null
}

adb shell dumpsys activity activities > "$DIAG_DIR/activities.txt"
adb shell screencap -p /sdcard/futverse-startup.png
adb pull /sdcard/futverse-startup.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-startup.png"

# Resolve a system-level Pixel Launcher ANR dialog before measuring app navigation.
# The old smoke test compared the first frame (which contained this dialog) with
# the post-tap frame, so dismissing the dialog falsely looked like JOGAR worked.
dump_ui "ui-before-navigation.xml"
if grep -Eqi "isn't responding|not responding" "$DIAG_DIR/ui-before-navigation.xml"; then
  # The emulator is physically portrait while the app content is landscape.
  # This point selects the dialog's Wait action in the current emulator profile.
  adb shell input tap 650 570
  for attempt in $(seq 1 30); do
    sleep 2
    dump_ui "ui-system-dialog-check.xml"
    if ! grep -Eqi "isn't responding|not responding" "$DIAG_DIR/ui-system-dialog-check.xml"; then
      break
    fi
  done
  if grep -Eqi "isn't responding|not responding" "$DIAG_DIR/ui-system-dialog-check.xml"; then
    adb shell screencap -p /sdcard/futverse-system-dialog.png || true
    adb pull /sdcard/futverse-system-dialog.png "$DIAG_DIR/" || true
    echo "Android system ANR dialog did not clear before navigation testing."
    exit 1
  fi
fi

# Record the actual clean launcher state only after system dialogs have cleared.
dump_ui "ui-launcher.xml"
if ! grep -q "O MUNDO DO FUTEBOL NAS SUAS MÃOS" "$DIAG_DIR/ui-launcher.xml"; then
  adb shell screencap -p /sdcard/futverse-launcher-clear.png
  adb pull /sdcard/futverse-launcher-clear.png "$DIAG_DIR/"
  echo "Native launcher accessibility content was not found before pressing JOGAR."
  exit 1
fi
adb shell screencap -p /sdcard/futverse-launcher-clear.png
adb pull /sdcard/futverse-launcher-clear.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-launcher-clear.png"

# The emulator panel is physically portrait but the app is rotated to landscape.
# Convert the JOGAR center (570,430) in landscape to the input panel's portrait axes.
adb shell input tap 650 570
sleep 5
dump_ui "ui-save-selection.xml"
adb shell screencap -p /sdcard/futverse-save-selection.png
adb pull /sdcard/futverse-save-selection.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-save-selection.png"
if ! grep -q "SELECIONAR CARREIRA" "$DIAG_DIR/ui-save-selection.xml"; then
  echo "JOGAR did not open the native save selection screen."
  exit 1
fi
if cmp -s "$DIAG_DIR/futverse-launcher-clear.png" "$DIAG_DIR/futverse-save-selection.png"; then
  echo "Save selection screenshot unexpectedly matches the launcher screenshot."
  exit 1
fi

# Verify the save screen's back control returns to the native launcher.
adb shell input tap 190 126
sleep 3
dump_ui "ui-launcher-after-navigation.xml"
adb shell screencap -p /sdcard/futverse-launcher-after-navigation.png
adb pull /sdcard/futverse-launcher-after-navigation.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-launcher-after-navigation.png"
if ! grep -q "O MUNDO DO FUTEBOL NAS SUAS MÃOS" "$DIAG_DIR/ui-launcher-after-navigation.xml"; then
  echo "Back navigation did not return to the native launcher."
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
