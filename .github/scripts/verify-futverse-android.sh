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

sleep 10

# Android's emulator image can show a system ANR dialog for Pixel Launcher
# during first boot. Dismiss only that external dialog; never tap blindly.
adb shell uiautomator dump /sdcard/futverse-window-before-tap.xml >/dev/null 2>&1 || true
adb pull /sdcard/futverse-window-before-tap.xml "$DIAG_DIR/" >/dev/null 2>&1 || true
if grep -q "Pixel Launcher isn.t responding" "$DIAG_DIR/futverse-window-before-tap.xml" 2>/dev/null; then
  WAIT_BOUNDS=$(python3 - "$DIAG_DIR/futverse-window-before-tap.xml" <<'PY'
import sys, xml.etree.ElementTree as ET
root=ET.parse(sys.argv[1]).getroot()
for node in root.iter("node"):
    if node.attrib.get("text","").strip().lower() in ("wait","aguardar"):
        import re
        m=re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",node.attrib.get("bounds",""))
        if m:
            x1,y1,x2,y2=map(int,m.groups())
            print((x1+x2)//2,(y1+y2)//2)
            break
PY
)
  if [ -n "$WAIT_BOUNDS" ]; then
    adb shell input tap $WAIT_BOUNDS
    sleep 6
  fi
fi

adb shell screencap -p /sdcard/futverse-launcher-clear.png
adb pull /sdcard/futverse-launcher-clear.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-launcher-clear.png"

# The emulator reports a 2400x1080 logical landscape surface. The captured
# 1848x832 frame places the JOGAR center at approximately (438,490), which
# maps to logical coordinates (569,636). Keep the tap inside the button.
adb shell input tap 570 636
sleep 5
adb shell uiautomator dump /sdcard/futverse-save-selection.xml >/dev/null 2>&1 || true
adb pull /sdcard/futverse-save-selection.xml "$DIAG_DIR/" >/dev/null 2>&1 || true
if ! grep -q "SUAS CARREIRAS" "$DIAG_DIR/futverse-save-selection.xml" 2>/dev/null; then
  adb logcat -d -v time > "$DIAG_DIR/navigation-logcat.txt" || true
  echo "JOGAR did not open the native save-selection screen."
  exit 1
fi
adb shell screencap -p /sdcard/futverse-save-selection.png
adb pull /sdcard/futverse-save-selection.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-save-selection.png"
if cmp -s "$DIAG_DIR/futverse-launcher-clear.png" "$DIAG_DIR/futverse-save-selection.png"; then
  echo "JOGAR tap did not produce a visibly different screen."
  adb logcat -d -v time > "$DIAG_DIR/navigation-logcat.txt" || true
  exit 1
fi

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
if grep -Eq "FATAL EXCEPTION|Fatal signal|ANR in com\.futverse\.app" "$DIAG_DIR/crash-buffer-after-navigation.txt" "$DIAG_DIR/navigation-errors.txt"; then
  echo "Fatal Android error detected during launcher/save navigation."
  exit 1
fi
# Verify the native career-creation form, text input and live-engine handoff.
dump_native_ui() {
  local remote="/sdcard/futverse-current-ui.xml"
  adb shell uiautomator dump "$remote" >/dev/null 2>&1 || true
  adb pull "$remote" "$DIAG_DIR/futverse-current-ui.xml" >/dev/null 2>&1 || true
  test -s "$DIAG_DIR/futverse-current-ui.xml"
}

tap_native_text() {
  local wanted="$1"
  local bounds
  bounds=$(python3 - "$DIAG_DIR/futverse-current-ui.xml" "$wanted" <<'PY'
import sys, re, xml.etree.ElementTree as ET
root=ET.parse(sys.argv[1]).getroot()
wanted=sys.argv[2].casefold()
for node in root.iter("node"):
    text=(node.attrib.get("text","")+" "+node.attrib.get("content-desc","")).casefold()
    if wanted in text:
        match=re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",node.attrib.get("bounds",""))
        if match:
            x1,y1,x2,y2=map(int,match.groups())
            print((x1+x2)//2,(y1+y2)//2)
            break
PY
)
  if [ -z "$bounds" ]; then
    echo "Native UI element not found: $wanted"
    return 1
  fi
  adb shell input tap $bounds
}

adb shell input tap 570 636
sleep 5
dump_native_ui
if ! grep -q "SUAS CARREIRAS" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "JOGAR did not reopen the native save-selection screen."
  exit 1
fi
tap_native_text "NOVA CARREIRA"
sleep 3
dump_native_ui
if ! grep -q "NOVA CARREIRA" "$DIAG_DIR/futverse-current-ui.xml" || ! grep -q "CRIAR CARREIRA" "$DIAG_DIR/futverse-current-ui.xml"; then
  adb shell screencap -p /sdcard/futverse-career-form-failed.png || true
  adb pull /sdcard/futverse-career-form-failed.png "$DIAG_DIR/" || true
  echo "Native career-name form heading or confirmation button is missing."
  exit 1
fi
# The native form uses a full-width field centered in the landscape layout.
adb shell input tap 1200 550
adb shell input text 'Minha%20Carreira'
sleep 1
dump_native_ui
tap_native_text "CRIAR CARREIRA"
for attempt in $(seq 1 45); do
  if adb logcat -d -s FUTVERSE_BOOT:I | grep -q 'FUTVERSE_NATIVE_CAREER_DASHBOARD_READY'; then
    break
  fi
  sleep 1
done
if ! adb logcat -d -s FUTVERSE_BOOT:I | grep -q 'FUTVERSE_NATIVE_CAREER_DASHBOARD_READY'; then
  adb logcat -d -v time > "$DIAG_DIR/career-creation-logcat.txt" || true
  adb shell screencap -p /sdcard/futverse-career-creation-failed.png || true
  adb pull /sdcard/futverse-career-creation-failed.png "$DIAG_DIR/" || true
  echo "Native career form did not hand off to the live career dashboard."
  exit 1
fi
sleep 3
adb shell screencap -p /sdcard/futverse-native-career-dashboard.png
adb pull /sdcard/futverse-native-career-dashboard.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-native-career-dashboard.png"
if cmp -s "$DIAG_DIR/futverse-save-selection.png" "$DIAG_DIR/futverse-native-career-dashboard.png"; then
  echo "Career creation did not visibly leave the save selection screen."
  exit 1
fi
adb logcat -d -b crash -v time > "$DIAG_DIR/crash-buffer-after-career.png.txt" || true
if grep -Eq "FATAL EXCEPTION|Fatal signal|ANR in com\\.futverse\\.app" "$DIAG_DIR/crash-buffer-after-career.png.txt"; then
  echo "Fatal Android error detected while creating a career."
  exit 1
fi
echo "FUTVERSE_ANDROID_NATIVE_CAREER_CREATION_VERIFIED"
echo "FUTVERSE_ANDROID_STARTUP_AND_SAVE_NAVIGATION_VERIFIED"
