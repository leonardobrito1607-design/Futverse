#!/usr/bin/env python3
"""Move launcher Settings/About content to native Compose screens."""
from pathlib import Path
import sys
project = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
host = project / "android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt"
s = host.read_text(encoding="utf-8")
old = '''                when (screen) {
                    "saves" -> {
                        val state = inventory
                        NativeSaveSelectionScreen(
                            saves = state?.saves.orEmpty(),
                            onOpenSave = actions::onOpenSave,
                            onCreateCareer = actions::onCreateCareer,
                            onBack = { showLauncher(); actions.onBackToLauncher() },
                            recoveryWarning = state?.recoveryWarning
                        )
                    }
                    else -> NativeLauncherScreen(
                        onPlay = actions::onPlay,
                        onSettings = actions::onSettings,
                        onAbout = actions::onAbout
                    )
                }'''
new = '''                when (screen) {
                    "saves" -> {
                        val state = inventory
                        NativeSaveSelectionScreen(
                            saves = state?.saves.orEmpty(),
                            onOpenSave = actions::onOpenSave,
                            onCreateCareer = actions::onCreateCareer,
                            onBack = { showLauncher(); actions.onBackToLauncher() },
                            recoveryWarning = state?.recoveryWarning
                        )
                    }
                    "settings" -> NativeSettingsScreen(onBack = ::showLauncher)
                    "about" -> NativeAboutScreen(onBack = ::showLauncher)
                    else -> NativeLauncherScreen(
                        onPlay = actions::onPlay,
                        onSettings = { screen = "settings" },
                        onAbout = { screen = "about" }
                    )
                }'''
if '"settings" -> NativeSettingsScreen' not in s:
    if s.count(old) != 1: raise SystemExit("Unrecognized native shell screen switch")
    s = s.replace(old, new)
host.write_text(s, encoding="utf-8")
if "fun handleSystemBack(): Boolean" not in s:
    s = s.rstrip()
    if not s.endswith("}"): raise SystemExit("Unexpected NativeShellHostView ending")
    s = s[:-1] + """
    fun handleSystemBack(): Boolean {
        if (visibility != VISIBLE || screen == "launcher") return false
        showLauncher()
        actions.onBackToLauncher()
        return true
    }
}"""
    host.write_text(s, encoding="utf-8")
activity = project / "android/app/src/main/java/com/futverse/app/MainActivity.java"
a = activity.read_text(encoding="utf-8")
a = a.replace('@Override public void onSettings() { showLegacyMenuAction("settings"); }', '@Override public void onSettings() { }')
a = a.replace('@Override public void onAbout() { showLegacyMenuAction("about"); }', '@Override public void onAbout() { }')
old_back = """    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) webView.goBack();
        else super.onBackPressed();
    }"""
new_back = """    public void onBackPressed() {
        if (nativeShell != null && nativeShell.handleSystemBack()) return;
        if (webView != null && webView.canGoBack()) webView.goBack();
        else super.onBackPressed();
    }"""
a = a.replace(old_back, new_back)
activity.write_text(a, encoding="utf-8")
# Wire Integridade to the existing simulator diagnostics view.
host = project / "android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt"
h = host.read_text(encoding="utf-8")
h = h.replace(
    '"settings" -> NativeSettingsScreen(onBack = ::showLauncher)',
    '"settings" -> NativeSettingsScreen(onBack = ::showLauncher, onIntegrity = { actions.onCareerDashboardAction("navigate", "integrity") })'
)
host.write_text(h, encoding="utf-8")

activity = project / "android/app/src/main/java/com/futverse/app/MainActivity.java"
a = activity.read_text(encoding="utf-8")
a = a.replace('if ("save".equals(value)) {', 'if ("save".equals(value) || "integrity".equals(value)) {')
activity.write_text(a, encoding="utf-8")

html = project / "pwa/index.html"
h = html.read_text(encoding="utf-8")
old_route = "if(action==='navigate'&&value==='home'){navigate('home');return true;}"
new_route = "if(action==='navigate'&&['home','integrity'].includes(value)){navigate(value);return true;}"
if old_route not in h:
    raise SystemExit("Native integrity route anchor not found in PWA bridge")
h = h.replace(old_route, new_route, 1)
html.write_text(h, encoding="utf-8")

print("Native Settings and About screens connected to Compose navigation.")
