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
# Suppress dialogs from background ANRs on the stock Pixel launcher. The
# launcher can stall during first-boot indexing on this hosted AVD; its dialog
# otherwise overlays Futverse and steals the scripted touch events.
adb shell settings put global anr_show_background 0
adb shell am force-stop com.google.android.apps.nexuslauncher || true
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
# A fresh Pixel 6 AVD can surface an Android system ANR dialog for the
# background Pixel Launcher while Futverse is already visible and responsive.
# That system dialog intercepts all taps, producing identical screenshots even
# though the Futverse process remains resumed. Dismiss it with "Wait" before
# testing the Futverse controls; never close Futverse.
for attempt in 1 2 3; do
  if adb shell dumpsys window windows | grep -q 'Application Not Responding: com.google.android.apps.nexuslauncher'; then
    adb shell input tap 860 670
    sleep 3
  else
    break
  fi
done
adb shell dumpsys window windows > "$DIAG_DIR/windows-before-navigation.txt" 2>&1 || true
if grep -q 'Application Not Responding: com.google.android.apps.nexuslauncher' "$DIAG_DIR/windows-before-navigation.txt"; then
  echo "Pixel Launcher ANR dialog remained visible and would intercept Futverse navigation taps."
  exit 1
fi

adb shell screencap -p /sdcard/futverse-launcher-clear.png
adb pull /sdcard/futverse-launcher-clear.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-launcher-clear.png"

# The captured Android surface is 2400x1080 in landscape. Pixel inspection
# of futverse-launcher-clear.png places the center of JOGAR at x=568,y=636.
# adb input tap uses the current rotated display coordinate space.
adb shell input tap 568 636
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

# The emulator is clean and contains no user saves. Create one disposable test career
# to verify the actual migrated six-panel Compose dashboard.
# The real 2400x1080 save-selection capture places NOVA CARREIRA near x=2080,y=960.
adb shell input tap 2080 960
DASHBOARD_READY=0
for attempt in $(seq 1 90); do
  if adb logcat -d -s FUTVERSE_NAV:I | grep -q 'FUTVERSE_CAREER_DASHBOARD_READY'; then
    DASHBOARD_READY=1
    break
  fi
  sleep 1
done
sleep 3
adb logcat -d -v time > "$DIAG_DIR/after-create-career-logcat.txt" || true
adb shell screencap -p /sdcard/futverse-career-dashboard.png
adb pull /sdcard/futverse-career-dashboard.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-career-dashboard.png"
if adb logcat -d -s FUTVERSE_NAV:I | grep -q 'FUTVERSE_DASHBOARD_PARSE_FAILED'; then
  echo "Career dashboard JSON was rejected by the native host."
  exit 1
fi
if ! adb logcat -d -s FUTVERSE_NAV:I | grep -q 'FUTVERSE_DASHBOARD_COMPOSED'; then
  echo "Career dashboard Compose content did not report a measured layout."
  exit 1
fi
if [ "$DASHBOARD_READY" -ne 1 ]; then
  echo "Creating a disposable career did not display the native career dashboard."
  adb logcat -d -v time > "$DIAG_DIR/full-logcat-after-create-career-failure.txt" || true
  adb shell dumpsys activity activities > "$DIAG_DIR/activities-after-create-career-failure.txt" 2>&1 || true
  exit 1
fi
if cmp -s "$DIAG_DIR/futverse-save-selection.png" "$DIAG_DIR/futverse-career-dashboard.png"; then
  echo "Career dashboard capture is identical to the save selection screen."
  exit 1
fi

# System Back from the career dashboard must return to the native launcher.
if ! adb logcat -d -s FUTVERSE_NAV:I | grep -q 'FUTVERSE_ON_BACK_DISPATCHER_REGISTERED'; then
  echo "The AndroidX back dispatcher was not registered."
  exit 1
fi

adb shell input keyevent 4
BACK_RETURNED=0
for attempt in $(seq 1 10); do
  if adb logcat -d -s FUTVERSE_NAV:I | grep -q 'FUTVERSE_CAREER_MENU_RETURNED_TO_LAUNCHER'; then
    BACK_RETURNED=1
    break
  fi
  sleep 1
done
if [ "$BACK_RETURNED" -ne 1 ]; then
  adb logcat -d -v time > "$DIAG_DIR/back-navigation-logcat.txt" || true
  echo "System Back did not reach the native career menu handler."
  exit 1
fi
sleep 2
adb shell screencap -p /sdcard/futverse-launcher-after-navigation.png
adb pull /sdcard/futverse-launcher-after-navigation.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-launcher-after-navigation.png"
if cmp -s "$DIAG_DIR/futverse-career-dashboard.png" "$DIAG_DIR/futverse-launcher-after-navigation.png"; then
  echo "Back navigation did not visibly leave the career dashboard."
  exit 1
fi

adb shell dumpsys activity activities > "$DIAG_DIR/activities-after-navigation.txt"
if ! grep -q 'topResumedActivity=.*com.futverse.app/.MainActivity' "$DIAG_DIR/activities-after-navigation.txt"; then
  adb logcat -d -v time > "$DIAG_DIR/navigation-logcat.txt" || true
  echo "Futverse MainActivity did not remain resumed after career navigation."
  exit 1
fi
adb logcat -d -b crash -v time > "$DIAG_DIR/crash-buffer-after-navigation.txt" || true
adb logcat -d -v time -s FUTVERSE_BOOT:E AndroidRuntime:E chromium:E WebViewFactory:E > "$DIAG_DIR/navigation-errors.txt" || true
if grep -Eq "FATAL EXCEPTION|Fatal signal|ANR in com\\.futverse\\.app" "$DIAG_DIR/crash-buffer-after-navigation.txt" "$DIAG_DIR/navigation-errors.txt"; then
  echo "Fatal Android error detected during career dashboard navigation."
  exit 1
fi
echo "FUTVERSE_ANDROID_STARTUP_SAVE_AND_CAREER_DASHBOARD_VERIFIED"
