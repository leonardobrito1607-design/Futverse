#!/usr/bin/env python3
"""Integrate the native Compose launcher/save picker over the legacy WebView safely."""
from pathlib import Path
import sys

project = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
activity = project / "android/app/src/main/java/com/futverse/app/MainActivity.java"
source = activity.read_text(encoding="utf-8")

for rel in ("pwa/index.html", "android/app/src/main/assets/index.html"):
    path = project / rel
    html = path.read_text(encoding="utf-8")
    old = "  const api={getActiveId:activeId,getStorageKey:()=>storageKey(activeId()),syncCurrentSave,allSlots,inspectStorageReadOnly,isCareerLaunched:()=>runtimeLaunched,storageAvailable:()=>storageUsable};"
    new = "  const openSave=id=>{const slot=allSlots().find(item=>item.id===id);if(!slot)return false;selectedSaveId=id;enterCareer(id);return true;};\n  const api={getActiveId:activeId,getStorageKey:()=>storageKey(activeId()),syncCurrentSave,allSlots,inspectStorageReadOnly,openSave,createCareer,isCareerLaunched:()=>runtimeLaunched,storageAvailable:()=>storageUsable};"
    if new not in html:
        if html.count(old) != 1: raise SystemExit(f"Unrecognized FutverseShell API in {rel}")
        path.write_text(html.replace(old, new), encoding="utf-8")

imports = """import android.widget.FrameLayout;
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
            nativeShell.setVisibility(View.GONE);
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
                            view.evaluateJavascript("document.body.classList.contains('launcher-active')", launcherStateResult -> {
                                if (nativeShell == null || appRoot == null || view != webView) return;
                                if ("true".equals(launcherStateResult)) { view.setAlpha(0f); nativeShell.showLauncher(); }
                                else { nativeShell.setVisibility(View.GONE); view.setAlpha(1f); }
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
        if (current == null || !pageReady) return;
        if (nativeShell != null) nativeShell.setVisibility(View.GONE);
        current.setAlpha(1f);
        String argument = id == null ? "" : org.json.JSONObject.quote(id);
        current.evaluateJavascript("(function(){var s=window.FutverseShell;if(!s||typeof s[" + org.json.JSONObject.quote(action) + "]!=='function')return false;return s[" + org.json.JSONObject.quote(action) + "](" + argument + ");})()", result -> {
            if ("false".equals(result)) Toast.makeText(this, "Não foi possível abrir essa carreira.", Toast.LENGTH_LONG).show();
        });
    }

    private void showLegacyMenuAction(String action) {
        WebView current = webView;
        if (current == null || !pageReady) return;
        if (nativeShell != null) nativeShell.setVisibility(View.GONE);
        current.setAlpha(1f);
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
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleOwner
import androidx.lifecycle.LifecycleRegistry
import androidx.lifecycle.ViewTreeLifecycleOwner

interface NativeShellActions {
    fun onPlay()
    fun onSettings()
    fun onAbout()
    fun onBackToLauncher()
    fun onOpenSave(id: String)
    fun onCreateCareer()
}

/** Compose host kept above the legacy engine until the full native screen migration is validated. */
class NativeShellHostView(context: Context, private val actions: NativeShellActions) : FrameLayout(context), LifecycleOwner {
    private val hostLifecycle = LifecycleRegistry(this)
    override val lifecycle: Lifecycle get() = hostLifecycle
    private val composeView = ComposeView(context)
    private var screen by mutableStateOf("launcher")
    private var inventory by mutableStateOf<NativeSaveInventoryUiState?>(null)

    init {
        // MainActivity is not guaranteed to be a LifecycleOwner. Give this host an
        // explicit lifecycle before ComposeView attaches and asks the view tree for it.
        ViewTreeLifecycleOwner.set(this, this)
        hostLifecycle.handleLifecycleEvent(Lifecycle.Event.ON_CREATE)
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

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        hostLifecycle.handleLifecycleEvent(Lifecycle.Event.ON_START)
        hostLifecycle.handleLifecycleEvent(Lifecycle.Event.ON_RESUME)
    }

    override fun onDetachedFromWindow() {
        hostLifecycle.handleLifecycleEvent(Lifecycle.Event.ON_PAUSE)
        hostLifecycle.handleLifecycleEvent(Lifecycle.Event.ON_STOP)
        super.onDetachedFromWindow()
    }

    fun showLauncher() { screen = "launcher"; visibility = VISIBLE }
    fun showSaves(state: NativeSaveInventoryUiState) { inventory = state; screen = "saves"; visibility = VISIBLE }
}
'''
if host.exists() and host.read_text(encoding="utf-8") != host_source:
    raise SystemExit("Refusing to overwrite a different NativeShellHostView.kt")
host.write_text(host_source, encoding="utf-8")
print("Native Compose launcher and validated legacy save inventory integrated.")
