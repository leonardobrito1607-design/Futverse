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
  # The Pixel Launcher ANR dialog can remain attached to system_server even
  # after choosing Wait. It is an emulator-home failure, not the app under test.
  # If it persists, stop only the launcher package and explicitly resume Futverse.
  adb shell uiautomator dump /sdcard/futverse-window-after-wait.xml >/dev/null 2>&1 || true
  adb pull /sdcard/futverse-window-after-wait.xml "$DIAG_DIR/" >/dev/null 2>&1 || true
  if grep -q "Pixel Launcher isn.t responding" "$DIAG_DIR/futverse-window-after-wait.xml" 2>/dev/null; then
    adb shell am force-stop com.google.android.apps.nexuslauncher || true
    adb shell am force-stop com.futverse.app || true
    # A prior FUTVERSE_WEB_READY marker belongs to the stopped process. Clear
    # logcat before relaunch and wait for a fresh marker from the resumed app;
    # otherwise the test can tap JOGAR while WebView/Compose is still loading.
    adb logcat -c
    adb shell am start -n com.futverse.app/.MainActivity
    RESTART_READY=0
    for attempt in $(seq 1 90); do
      if adb logcat -d -s FUTVERSE_BOOT:I | grep -q 'FUTVERSE_WEB_READY'; then
        RESTART_READY=1
        break
      fi
      sleep 1
    done
    if [ "$RESTART_READY" -ne 1 ]; then
      adb logcat -d -v time > "$DIAG_DIR/restart-not-ready-logcat.txt" || true
      echo "Futverse did not become ready after the emulator launcher recovery."
      exit 1
    fi
    sleep 12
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
adb logcat -d -v time -s FUTVERSE_BOOT:V FUTVERSE_NATIVE:E AndroidRuntime:E chromium:E WebViewFactory:E > "$DIAG_DIR/navigation-errors.txt" || true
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
  local label="$1" bounds
  bounds=$(python3 - "$DIAG_DIR/futverse-current-ui.xml" "$label" <<'PY'
import sys,re,xml.etree.ElementTree as ET
root=ET.parse(sys.argv[1]).getroot(); wanted=sys.argv[2]
def visit(node, ancestors):
    if node.attrib.get("text","").strip()==wanted or node.attrib.get("content-desc","").strip()==wanted:
        for parent in reversed(ancestors+[node]):
            if parent.attrib.get("clickable")=="true":
                m=re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",parent.attrib.get("bounds",""))
                if m:
                    x1,y1,x2,y2=map(int,m.groups()); print((x1+x2)//2,(y1+y2)//2); return True
        # Compose may expose the clickable surface and its text as separate semantics.
        # If no clickable ancestor is exported, tapping the exact text bounds is still
        # inside the visible control and is safer than relying on hard-coded coordinates.
        m=re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",node.attrib.get("bounds",""))
        if m:
            x1,y1,x2,y2=map(int,m.groups()); print((x1+x2)//2,(y1+y2)//2); return True
    return any(visit(child,ancestors+[node]) for child in list(node))
visit(root,[])
PY
)
  if [ -z "$bounds" ]; then echo "Native clickable text not found: $label"; exit 1; fi
  adb shell input tap $bounds
}

# Verify launcher settings/about destinations are actually reachable and return cleanly.
dump_native_ui
tap_native_text "CONFIGURAÇÕES"
sleep 3
dump_native_ui
if ! grep -qi "Configurações" "$DIAG_DIR/futverse-current-ui.xml"; then echo "Native settings screen did not open."; exit 1; fi
tap_native_text "VOLTAR AO MENU"
sleep 2
dump_native_ui
if ! grep -q "FUTVERSE" "$DIAG_DIR/futverse-current-ui.xml"; then echo "Settings back navigation failed."; exit 1; fi
tap_native_text "SOBRE"
sleep 3
dump_native_ui
if ! grep -q "VERSÃO 1.0 ALPHA" "$DIAG_DIR/futverse-current-ui.xml"; then echo "Native About screen did not identify Futverse 1.0 Alpha."; exit 1; fi
tap_native_text "VOLTAR AO MENU"
sleep 2
dump_native_ui
if ! grep -q "JOGAR" "$DIAG_DIR/futverse-current-ui.xml"; then echo "About back navigation failed."; exit 1; fi
echo "FUTVERSE_ANDROID_SETTINGS_ABOUT_NAV_VERIFIED"

adb shell input tap 570 636
sleep 5
dump_native_ui
if ! grep -q "SUAS CARREIRAS" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "JOGAR did not reopen the native save-selection screen."
  exit 1
fi
adb shell input tap 2080 960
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
adb shell input text 'Minha%sCarreira'
adb shell input keyevent 4
sleep 2
dump_native_ui
if ! grep -q "CRIAR CARREIRA" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Career confirmation button is not visible after entering the name."
  exit 1
fi
echo "FUTVERSE_ANDROID_CAREER_FORM_READY"
# Use the form's own accessible action rather than a fixed landscape coordinate.
tap_native_text "CRIAR CARREIRA  →"
sleep 2
dump_native_ui
cp "$DIAG_DIR/futverse-current-ui.xml" "$DIAG_DIR/futverse-after-create-career-tap.xml"
adb shell screencap -p /sdcard/futverse-after-create-career-tap.png || true
adb pull /sdcard/futverse-after-create-career-tap.png "$DIAG_DIR/" >/dev/null || true
echo "FUTVERSE_ANDROID_CAREER_CREATE_TAP_SENT"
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

# Exercise every dashboard destination through the native Compose host and return.
# Refresh accessibility semantics after the dashboard is visible; the previous dump belonged to the career form.
dump_native_ui
if ! grep -q "Central da carreira" "$DIAG_DIR/futverse-current-ui.xml"; then
  adb shell screencap -p /sdcard/futverse-dashboard-semantics-failed.png || true
  adb pull /sdcard/futverse-dashboard-semantics-failed.png "$DIAG_DIR/" || true
  echo "Career dashboard semantics were not refreshed after career creation."
  exit 1
fi
verify_native_section() {
  local label="$1" expected="$2" slug="$3"
  # Locate the real clickable Compose ancestor from accessibility bounds instead of fixed screen coordinates.
  tap_native_text "$label"
  sleep 4
  dump_native_ui
  if ! grep -q "$expected" "$DIAG_DIR/futverse-current-ui.xml"; then
    adb logcat -d -v time > "$DIAG_DIR/section-$slug-navigation-logcat.txt" || true
    adb shell screencap -p "/sdcard/futverse-section-$slug-failed.png" || true
    adb pull "/sdcard/futverse-section-$slug-failed.png" "$DIAG_DIR/" || true
    echo "Dashboard destination did not open its native section: $slug"
    exit 1
  fi
  adb shell input keyevent 4
  sleep 3
  dump_native_ui
  if ! grep -q "Central da carreira" "$DIAG_DIR/futverse-current-ui.xml"; then
    adb logcat -d -v time > "$DIAG_DIR/section-$slug-back-navigation-logcat.txt" || true
    echo "Native section back navigation did not return to the career dashboard: $slug"
    exit 1
  fi
}

verify_native_section "COMPETIÇÕES" "Central de competições" "competitions"
verify_native_section "CALENDÁRIO" "GESTÃO DE TEMPORADA" "calendar"
verify_native_section "CLUBES" "UNIVERSO DE CLUBES" "clubs"
verify_native_section "ESTATÍSTICAS" "ESTATÍSTICAS" "statistics"
verify_native_section "NOTÍCIAS" "CENTRAL DE NOTÍCIAS" "news"
verify_native_section "FORÇA / CLASSIFICAÇÃO" "RANKING GLOBAL" "strength"

# Open the competition hub through the same accessible card action used by the earlier navigation check.
# The dashboard card is a clickable Compose parent; tapping its text ancestor avoids stale screen coordinates.
tap_native_text "COMPETIÇÕES"
sleep 4
dump_native_ui
if ! grep -q "NACIONAIS" "$DIAG_DIR/futverse-current-ui.xml" || ! grep -q "INTERCONTINENTAIS" "$DIAG_DIR/futverse-current-ui.xml"; then
  cp "$DIAG_DIR/futverse-current-ui.xml" "$DIAG_DIR/futverse-competition-hub-failed.xml" || true
  adb shell screencap -p /sdcard/futverse-competition-hub-failed.png || true
  adb pull /sdcard/futverse-competition-hub-failed.png "$DIAG_DIR/" || true
  adb logcat -d -v time > "$DIAG_DIR/futverse-competition-hub-failed-logcat.txt" || true
  echo "Could not reopen the native competition hub with its category tabs."
  exit 1
fi
# The registered country directory is scrollable; Brazil is below the first alphabetic entries.
for attempt in 1 2 3 4; do
  dump_native_ui
  if grep -q 'text="Brasil"' "$DIAG_DIR/futverse-current-ui.xml"; then
    break
  fi
  adb shell input swipe 1200 920 1200 650 400
  sleep 1
done
dump_native_ui
if ! grep -q 'text="Brasil"' "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Brazil is missing from the registered country selector after scrolling."
  exit 1
fi
tap_native_text "Brasil"
sleep 3
dump_native_ui
if ! grep -q "LIGAS" "$DIAG_DIR/futverse-current-ui.xml" || ! grep -q "COPAS" "$DIAG_DIR/futverse-current-ui.xml" || ! grep -q "ESTADUAIS" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Brazil competition categories were not displayed."
  exit 1
fi
tap_native_text "LIGAS"
sleep 2
dump_native_ui
cp "$DIAG_DIR/futverse-current-ui.xml" "$DIAG_DIR/futverse-brazil-leagues-before-tap.xml"
adb shell screencap -p /sdcard/futverse-brazil-leagues-before-tap.png
adb pull /sdcard/futverse-brazil-leagues-before-tap.png "$DIAG_DIR/" >/dev/null
LEAGUE_BOUNDS=$(python3 - "$DIAG_DIR/futverse-current-ui.xml" <<'PY'
import sys, re, xml.etree.ElementTree as ET
root=ET.parse(sys.argv[1]).getroot()
def visit(node, ancestors):
    if "Brasileirão" in node.attrib.get("text","") or "Série A" in node.attrib.get("text",""):
        for parent in reversed(ancestors):
            if parent.attrib.get("clickable")=="true":
                match=re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",parent.attrib.get("bounds",""))
                if match:
                    x1,y1,x2,y2=map(int,match.groups())
                    print((x1+x2)//2,(y1+y2)//2)
                    return True
    return any(visit(child,ancestors+[node]) for child in list(node))
visit(root,[])
PY
)
if [ -z "$LEAGUE_BOUNDS" ]; then
  echo "No real Brazilian league row was found in the native competition hub."
  exit 1
fi
echo "Futverse league row tap bounds: $LEAGUE_BOUNDS"
adb shell screencap -p /sdcard/futverse-before-league-tap.png
adb pull /sdcard/futverse-before-league-tap.png "$DIAG_DIR/" >/dev/null
adb shell input tap $LEAGUE_BOUNDS
sleep 4
dump_native_ui
cp "$DIAG_DIR/futverse-current-ui.xml" "$DIAG_DIR/futverse-after-league-tap.xml"
adb shell screencap -p /sdcard/futverse-after-league-tap.png
adb pull /sdcard/futverse-after-league-tap.png "$DIAG_DIR/" >/dev/null
adb logcat -d -v time -s FUTVERSE_NATIVE:V FUTVERSE_BOOT:V AndroidRuntime:E > "$DIAG_DIR/competition-detail-bridge-logcat.txt" || true
if ! grep -q "Brasileirão" "$DIAG_DIR/futverse-current-ui.xml" || ! grep -q "CLASSIFICAÇÃO" "$DIAG_DIR/futverse-current-ui.xml" || ! grep -q "PJ" "$DIAG_DIR/futverse-current-ui.xml" || ! grep -q "PTS" "$DIAG_DIR/futverse-current-ui.xml"; then
  adb shell screencap -p /sdcard/futverse-competition-table-failed.png || true
  adb pull /sdcard/futverse-competition-table-failed.png "$DIAG_DIR/" || true
  echo "Real league standings table did not render all required columns."
  exit 1
fi
if grep -q "CLUBE / CLASSIFICAÇÃO" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Duplicate standings header is still visible."
  exit 1
fi
if ! grep -q "1ª DIVISÃO / 4" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Brazilian league division relationship was not rendered."
  exit 1
fi
# Keep a success screenshot so the actual table layout can be reviewed, not only its XML labels.
cp "$DIAG_DIR/futverse-current-ui.xml" "$DIAG_DIR/futverse-competition-table-passed.xml"
if ! grep -q "Athletico-PR" "$DIAG_DIR/futverse-competition-table-passed.xml"; then
  echo "Competition table headers rendered, but no club row was exposed to the Android UI."
  exit 1
fi
adb shell screencap -p /sdcard/futverse-competition-table-passed.png
adb pull /sdcard/futverse-competition-table-passed.png "$DIAG_DIR/"
test -s "$DIAG_DIR/futverse-competition-table-passed.png"
tap_division_arrow() {
  local symbol="$1" bounds
  bounds=$(python3 - "$DIAG_DIR/futverse-current-ui.xml" "$symbol" <<'PY'
import sys, re, xml.etree.ElementTree as ET
root=ET.parse(sys.argv[1]).getroot()
wanted=sys.argv[2]
def visit(node, ancestors):
    if node.attrib.get("text","").strip()==wanted:
        for parent in reversed(ancestors):
            if parent.attrib.get("clickable")=="true":
                match=re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",parent.attrib.get("bounds",""))
                if match:
                    x1,y1,x2,y2=map(int,match.groups())
                    print((x1+x2)//2,(y1+y2)//2)
                    return True
    return any(visit(child,ancestors+[node]) for child in list(node))
visit(root,[])
PY
)
  if [ -z "$bounds" ]; then
    echo "Competition division arrow is missing: $symbol"
    exit 1
  fi
  adb shell input tap $bounds
}
tap_division_arrow "PRÓXIMA ↓"
sleep 4
dump_native_ui
if ! grep -q "2ª DIVISÃO / 4" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Down arrow did not open the next registered Brazilian division."
  exit 1
fi
tap_division_arrow "↑ ANTERIOR"
sleep 4
dump_native_ui
if ! grep -q "1ª DIVISÃO / 4" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Up arrow did not return to the top Brazilian division."
  exit 1
fi
tap_native_text "COMPETIÇÃO  ▾"
sleep 3
dump_native_ui
if ! grep -q "TODOS OS PAÍSES" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Competition-table back navigation did not return to the selected country hub."
  exit 1
fi
adb shell input keyevent 4
sleep 3
dump_native_ui
if ! grep -q "Central da carreira" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Competition-hub back navigation did not return to the career dashboard."
  exit 1
fi

# Apply compact landscape metrics and enlarged system text before launching the
# activity. Android recreates activities for font-scale/configuration changes;
# launching after the change verifies the actual large-font layout without
# mistaking the expected recreation for loss of the career screen.
adb shell wm size 1600x720
adb shell wm density 320
adb shell settings put system font_scale 1.3
sleep 4

# Restart the Android process and prove that the newly created career survives
# a full close/reopen cycle and can be opened again from the native save list.
adb shell am force-stop com.futverse.app
adb logcat -c
adb shell am start -n com.futverse.app/.MainActivity
REOPEN_READY=0
for attempt in $(seq 1 90); do
  if adb logcat -d -s FUTVERSE_BOOT:I | grep -q 'FUTVERSE_WEB_READY'; then
    REOPEN_READY=1
    break
  fi
  sleep 1
done
if [ "$REOPEN_READY" -ne 1 ]; then
  adb logcat -d -v time > "$DIAG_DIR/save-reopen-not-ready-logcat.txt" || true
  echo "Futverse did not become ready after force-stop/relaunch."
  exit 1
fi
sleep 5
dump_native_ui
if ! grep -q "JOGAR" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Launcher did not return after force-stop/relaunch."
  exit 1
fi
tap_native_text "JOGAR"
sleep 5
dump_native_ui
if ! grep -qi "Minha Carreira" "$DIAG_DIR/futverse-current-ui.xml"; then
  adb shell screencap -p /sdcard/futverse-save-reopen-failed.png || true
  adb pull /sdcard/futverse-save-reopen-failed.png "$DIAG_DIR/" || true
  echo "Created career was not persisted in the save-selection screen."
  exit 1
fi
tap_native_text "ABRIR"
REOPEN_CAREER_READY=0
for attempt in $(seq 1 45); do
  if adb logcat -d -s FUTVERSE_BOOT:I | grep -q 'FUTVERSE_NATIVE_CAREER_DASHBOARD_READY'; then
    REOPEN_CAREER_READY=1
    break
  fi
  sleep 1
done
if [ "$REOPEN_CAREER_READY" -ne 1 ]; then
  adb logcat -d -v time > "$DIAG_DIR/save-open-failed-logcat.txt" || true
  echo "Persisted career did not reopen into the live dashboard."
  exit 1
fi
sleep 3
dump_native_ui
if ! grep -q "Central da carreira" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Reopened career dashboard did not render."
  exit 1
fi
echo "FUTVERSE_ANDROID_SAVE_REOPEN_VERIFIED"

echo "FUTVERSE_ANDROID_NATIVE_DASHBOARD_SECTIONS_VERIFIED"
echo "FUTVERSE_ANDROID_COMPETITION_TABLE_AND_DIVISION_NAV_VERIFIED"
adb logcat -d -b crash -v time > "$DIAG_DIR/crash-buffer-after-career.png.txt" || true
if grep -Eq "FATAL EXCEPTION|Fatal signal|ANR in com\\.futverse\\.app" "$DIAG_DIR/crash-buffer-after-career.png.txt"; then
  echo "Fatal Android error detected while creating a career."
  exit 1
fi

# Validate a compact landscape viewport with enlarged system text. This catches
# clipped controls and navigation regressions before the APK is considered releasable.
dump_native_ui
if ! grep -q "Central da carreira" "$DIAG_DIR/futverse-current-ui.xml"; then
  adb logcat -d -v time > "$DIAG_DIR/small-screen-font-scale-logcat.txt" || true
  echo "Career dashboard did not survive compact landscape mode with enlarged text."
  exit 1
fi
python3 - "$DIAG_DIR/futverse-current-ui.xml" <<'PY'
import sys,re,xml.etree.ElementTree as ET
hierarchy=ET.parse(sys.argv[1]).getroot()
root=hierarchy.find("node")
if root is None: raise SystemExit("Could not find compact viewport root node")
m=re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",root.attrib.get("bounds",""))
if not m: raise SystemExit("Could not read compact viewport bounds")
width,height=map(int,m.groups()[2:])
for node in root.iter("node"):
    if node.attrib.get("className") not in ("android.widget.TextView","android.widget.Button","android.widget.EditText"):
        continue
    bounds=node.attrib.get("bounds","")
    if not bounds: continue
    q=re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",bounds)
    if not q: continue
    x1,y1,x2,y2=map(int,q.groups())
    if x1<0 or y1<0 or x2>width or y2>height:
        raise SystemExit("Visible native control exceeds compact viewport: "+node.attrib.get("text",""))
PY
tap_native_text "COMPETIÇÕES"
sleep 3
dump_native_ui
if ! grep -q "Central de competições" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Competition navigation failed at compact landscape size and enlarged font."
  exit 1
fi
adb shell input keyevent 4
sleep 2
dump_native_ui
if ! grep -q "Central da carreira" "$DIAG_DIR/futverse-current-ui.xml"; then
  echo "Back navigation failed at compact landscape size and enlarged font."
  exit 1
fi
adb shell settings put system font_scale 1.0
adb shell wm density 420
adb shell wm size 2400x1080
sleep 2
echo "FUTVERSE_ANDROID_COMPACT_LANDSCAPE_LARGE_FONT_VERIFIED"

echo "FUTVERSE_ANDROID_NATIVE_CAREER_CREATION_VERIFIED"
echo "FUTVERSE_ANDROID_STARTUP_AND_SAVE_NAVIGATION_VERIFIED"
