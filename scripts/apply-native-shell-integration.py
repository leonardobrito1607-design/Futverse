#!/usr/bin/env python3
"""Integrate the native Compose launcher/save picker over the legacy WebView safely."""
from pathlib import Path
import sys
import re

project = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
activity = project / "android/app/src/main/java/com/futverse/app/MainActivity.java"
source = activity.read_text(encoding="utf-8")
if "extends ComponentActivity" not in source:
    source, activity_changes = re.subn(r"(class\s+MainActivity\s+extends\s+)Activity\b", r"\1ComponentActivity", source, count=1)
    if activity_changes != 1:
        source, activity_changes = re.subn(r"(class\s+MainActivity\s+extends\s+)android\.app\.Activity\b", r"\1ComponentActivity", source, count=1)
    if activity_changes != 1:
        raise SystemExit("MainActivity must be migrated to ComponentActivity to provide the Compose view-tree lifecycle")

for rel in ("pwa/index.html", "android/app/src/main/assets/index.html"):
    path = project / rel
    html = path.read_text(encoding="utf-8")
    old = "  const api={getActiveId:activeId,getStorageKey:()=>storageKey(activeId()),syncCurrentSave,allSlots,inspectStorageReadOnly,isCareerLaunched:()=>runtimeLaunched,storageAvailable:()=>storageUsable};"
    new = "  const openSave=id=>{const slot=allSlots().find(item=>item.id===id);if(!slot)return false;selectedSaveId=id;enterCareer(id);return true;};\n  const api={getActiveId:activeId,getStorageKey:()=>storageKey(activeId()),syncCurrentSave,allSlots,inspectStorageReadOnly,openSave,createCareer,isCareerLaunched:()=>runtimeLaunched,storageAvailable:()=>storageUsable};"
    if new not in html:
        if html.count(old) != 1: raise SystemExit(f"Unrecognized FutverseShell API in {rel}")
        path.write_text(html.replace(old, new), encoding="utf-8")

imports = """import android.widget.FrameLayout;
import androidx.activity.ComponentActivity;
import com.futverse.app.presentation.NativeShellHostView;
import com.futverse.app.presentation.NativeShellActions;
import com.futverse.app.presentation.NativeSaveInventoryMapperKt;
"""
if "NativeShellHostView" not in source:
    anchor = "import android.widget.Toast;\n"
    if source.count(anchor) != 1: raise SystemExit("Unrecognized MainActivity imports")
    source = source.replace(anchor, anchor + imports)

if "private FrameLayout appRoot;" not in source:
    anchor = "    private WebView webView;\n"
    if source.count(anchor) != 1: raise SystemExit("Unrecognized MainActivity fields")
    source = source.replace(anchor, anchor + "    private FrameLayout appRoot;\n    private NativeShellHostView nativeShell;\n")

old_content = "            setContentView(next);\n            applyImmersiveMode();"
new_content = """            appRoot = new FrameLayout(this);
            // Keep the legacy WebView alive only as a hidden engine/data bridge.
            // The native Compose shell is the sole visible presentation from the first frame.
            next.setAlpha(0f);
            next.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS);
            next.setFocusable(false);
            next.setClickable(false);
            appRoot.addView(next, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
            nativeShell = new NativeShellHostView(this, new NativeShellActions() {
                @Override public void onPlay() { inspectLegacySaves((inventory, error) -> {
                    if (error != null || inventory == null) {
                        Toast.makeText(MainActivity.this, error == null ? "Não foi possível ler as carreiras." : error.getMessage(), Toast.LENGTH_LONG).show();
                        return;
                    }
                    nativeShell.showSaves(NativeSaveInventoryMapperKt.toNativeSaveInventoryUiState(inventory));
                }); }
                @Override public void onSettings() { showLegacyMenuAction("settings"); }
                @Override public void onAbout() { showLegacyMenuAction("about"); }
                @Override public void onBackToLauncher() { nativeShell.showLauncher(); }
                @Override public void onOpenSave(String id) { runLegacyShellAction("openSave", id); }
                @Override public void onCreateCareer() { runLegacyShellAction("createCareer", null); }
            });
            nativeShell.setVisibility(View.VISIBLE);
            nativeShell.showLauncher();
            appRoot.addView(nativeShell, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
            setContentView(appRoot);
            applyImmersiveMode();"""
if "new NativeShellHostView(this" not in source:
    if source.count(old_content) != 1: raise SystemExit("Unrecognized WebView content root")
    source = source.replace(old_content, new_content)

if "view.setAlpha(0f); nativeShell.showLauncher();" not in source:
    anchor = '                        Log.i(TAG, "FUTVERSE_WEB_READY: launcher/simulator DOM rendered successfully.");'
    ready = anchor + """
                        if (nativeShell != null && appRoot != null) {
                            // Never reveal the legacy document during startup. It may still
                            // execute the simulation and publish snapshots to the native UI.
                            view.setAlpha(0f);
                            view.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS);
                            nativeShell.setVisibility(View.VISIBLE);
                            view.evaluateJavascript("document.body.classList.contains('launcher-active')", launcherStateResult -> {
                                if (nativeShell == null || appRoot == null || view != webView) return;
                                if ("true".equals(launcherStateResult)) nativeShell.showLauncher();
                            });
                        }"""
    if source.count(anchor) != 1: raise SystemExit("Unrecognized JavaScript-ready callback")
    source = source.replace(anchor, ready)

activation = '                                if ("true".equals(result)) { view.setAlpha(0f); nativeShell.showLauncher(); }'
while source.count(activation) > 1:
    first = source.find(activation)
    second = source.find(activation, first + len(activation))
    source = source[:second] + activation.replace('nativeShell.showLauncher(); ', '') + source[second + len(activation):]

if "private void runLegacyShellAction(" not in source:
    anchor = "    /** Exposes a strictly read-only legacy save inventory to the native migration flow. */\n"
    methods = r'''    private void runLegacyShellAction(String action, String id) {
        WebView current = webView;
        if (current == null) {
            Toast.makeText(this, "O motor da carreira ainda não está disponível.", Toast.LENGTH_LONG).show();
            return;
        }
        if (nativeShell != null) nativeShell.setVisibility(View.VISIBLE);
        current.setAlpha(0f);
        String argument = id == null ? "" : org.json.JSONObject.quote(id);
        runLegacyShellActionAttempt(current, action, argument, 0);
    }

    private void runLegacyShellActionAttempt(WebView current, String action, String argument, int attempt) {
        if (current != webView) return;
        String quotedAction = org.json.JSONObject.quote(action);
        String script = "(function(){var s=window.FutverseShell;if(!s||typeof s[" + quotedAction + "]!=='function')return null;var result=s[" + quotedAction + "](" + argument + ");return result===false?false:true;})()";
        current.evaluateJavascript(script, result -> {
            if ("null".equals(result) && attempt < 40) {
                current.postDelayed(() -> runLegacyShellActionAttempt(current, action, argument, attempt + 1), 250);
            } else if (!"true".equals(result)) {
                Toast.makeText(this, "Não foi possível concluir essa ação da carreira.", Toast.LENGTH_LONG).show();
            }
        });
    }

    private void showLegacyMenuAction(String action) {
        WebView current = webView;
        if (current == null || !pageReady) return;
        if (nativeShell != null) nativeShell.setVisibility(View.VISIBLE);
        current.setAlpha(0f);
        current.evaluateJavascript("(function(){var b=document.querySelector('[data-fv=\\\"" + action + "\\\"]');if(b)b.click();})()", null);
    }

'''
    if source.count(anchor) != 1: raise SystemExit("Unrecognized MainActivity method insertion point")
    source = source.replace(anchor, methods + anchor)

activity.write_text(source, encoding="utf-8")

host = project / "android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt"
host_source = r'''package com.futverse.app.presentation

import android.content.Context
import android.widget.FrameLayout
import androidx.compose.runtime.*
import androidx.compose.ui.platform.ComposeView

interface NativeShellActions {
    fun onPlay()
    fun onSettings()
    fun onAbout()
    fun onBackToLauncher()
    fun onOpenSave(id: String)
    fun onCreateCareer()
}

/** Compose host kept above the legacy engine until the full native screen migration is validated. */
class NativeShellHostView(context: Context, private val actions: NativeShellActions) : FrameLayout(context) {
    private val composeView = ComposeView(context)
    private var screen by mutableStateOf("launcher")
    private var inventory by mutableStateOf<NativeSaveInventoryUiState?>(null)

    init {
        // MainActivity extends ComponentActivity, which provides the view-tree lifecycle owner.
        addView(composeView, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
        composeView.setContent {
            FutverseNativeTheme {
                when (screen) {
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
                }
            }
        }
    }

    fun showLauncher() { screen = "launcher"; visibility = VISIBLE }
    fun showSaves(state: NativeSaveInventoryUiState) { inventory = state; screen = "saves"; visibility = VISIBLE }
}
'''
if host.exists() and host.read_text(encoding="utf-8") != host_source:
    raise SystemExit("Refusing to overwrite a different NativeShellHostView.kt")
host.write_text(host_source, encoding="utf-8")
print("Native Compose launcher and validated legacy save inventory integrated.")
