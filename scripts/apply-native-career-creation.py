#!/usr/bin/env python3
"""Move career naming into a real native Compose form and pass it to the live save engine."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")

for rel in ("pwa/index.html", "android/app/src/main/assets/index.html"):
    path = root / rel
    source = path.read_text(encoding="utf-8")
    old = """  function createCareer(){
    const id='c'+Date.now().toString(36)+Math.random().toString(36).slice(2,6);
    const name=($('fvNewSaveName')?.value||'').trim();
    makeSlotName(id,name);
    launchOrReload(id);
  }"""
    new = """  function createCareer(nameOverride){
    const id='c'+Date.now().toString(36)+Math.random().toString(36).slice(2,6);
    const name=(typeof nameOverride==='string'?nameOverride:($('fvNewSaveName')?.value||'')).trim().slice(0,28);
    makeSlotName(id,name);
    // Activate the newly created save in memory; reloading the hidden WebView
    // races the native dashboard snapshot handshake during the first career entry.
    enterCareer(id);
    // Push the first native dashboard snapshot explicitly. The regular render
    // callback remains a subsequent refresh, not the only handoff mechanism.
    try {
      const nativeBridge=global.FutverseAndroid;
      const dashboardApi=global.FutverseNativeCareer;
      if(nativeBridge?.onCareerDashboardSnapshot && dashboardApi?.snapshot) {
        nativeBridge.onCareerDashboardSnapshot(JSON.stringify(dashboardApi.snapshot()));
      }
    } catch(error) {
      console.error('Native career dashboard handoff failed.',error);
    }
    return true;
  }"""
    if new not in source:
        if source.count(old) != 1:
            raise SystemExit(f"Unrecognized createCareer contract in {rel}")
        source = source.replace(old, new)
        path.write_text(source, encoding="utf-8")

host = root / "android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt"
source = host.read_text(encoding="utf-8")
source = source.replace("    fun onCreateCareer()\n", "    fun onCreateCareer(name: String)\n")
source = source.replace("                            onCreateCareer = actions::onCreateCareer,", "                            onCreateCareer = { screen = \"new-career\" },")
if '"new-career" -> NativeCareerCreationScreen(' not in source:
    anchor = '                    "settings" -> NativeSettingsScreen(onBack = ::showLauncher)'
    branch = '''                    "new-career" -> NativeCareerCreationScreen(
                        onCreate = { name -> actions.onCreateCareer(name) },
                        onBack = { screen = "saves" }
                    )
'''
    if source.count(anchor) != 1:
        raise SystemExit("Unknown native host insertion point for career creation")
    source = source.replace(anchor, branch + anchor)
if 'if (screen == "new-career")' not in source:
    anchor = '        if (screen == "career-dashboard") {'
    branch = '''        if (screen == "new-career") {
            screen = "saves"
            return true
        }
'''
    if source.count(anchor) != 1:
        raise SystemExit("Unknown native host back-handler insertion point")
    source = source.replace(anchor, branch + anchor)
# Keep launcher settings/about actions inside the native Compose host. The MainActivity
# callbacks are reserved for actions that genuinely need the legacy engine.
source = source.replace(
    "onSettings = actions::onSettings,",
    'onSettings = { screen = "settings" },'
).replace(
    "onAbout = actions::onAbout",
    'onAbout = { screen = "about" }'
)
if 'onSettings = { screen = "settings" }' not in source or 'onAbout = { screen = "about" }' not in source:
    raise SystemExit("Native launcher settings/about actions are not wired to Compose destinations")
host.write_text(source, encoding="utf-8")

activity = root / "android/app/src/main/java/com/futverse/app/MainActivity.java"
source = activity.read_text(encoding="utf-8")
old = '@Override public void onCreateCareer() { runLegacyShellAction("createCareer", null); }'
new = '@Override public void onCreateCareer(String name) { runLegacyShellAction("createCareer", name); }'
if new not in source:
    if source.count(old) != 1:
        raise SystemExit("Unknown MainActivity native career-creation callback")
    source = source.replace(old, new)
activity.write_text(source, encoding="utf-8")

screen = root / "android/app/src/main/java/com/futverse/app/presentation/NativeCareerCreationScreen.kt"
screen_source = r'''package com.futverse.app.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun NativeCareerCreationScreen(onCreate: (String) -> Unit, onBack: () -> Unit) {
    var careerName by remember { mutableStateOf("") }
    Column(
        Modifier.fillMaxSize()
            .background(FutverseDesign.background)
            .padding(horizontal = 34.dp, vertical = 24.dp),
        verticalArrangement = Arrangement.spacedBy(18.dp)
    ) {
        OutlinedButton(onClick = onBack, shape = RoundedCornerShape(50)) {
            Text("←  VOLTAR", fontWeight = FontWeight.Bold)
        }
        Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text("NOVA CARREIRA", color = FutverseDesign.accent, fontSize = 11.sp, fontWeight = FontWeight.Black, letterSpacing = 2.sp)
            Text("Dê um nome à sua história.", color = Color.White, fontSize = 27.sp, fontWeight = FontWeight.Black)
            Text("O nome poderá ser reconhecido e alterado na lista de carreiras.", color = FutverseDesign.textSecondary, fontSize = 12.sp)
        }
        OutlinedTextField(
            value = careerName,
            onValueChange = { careerName = it.take(28) },
            modifier = Modifier.fillMaxWidth(),
            singleLine = true,
            label = { Text("Nome da carreira") },
            placeholder = { Text("Ex.: Minha jornada") },
            supportingText = { Text("${careerName.length}/28 caracteres") }
        )
        Spacer(Modifier.weight(1f))
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
            Button(
                onClick = { onCreate(careerName.trim()) },
                enabled = careerName.isNotBlank(),
                colors = ButtonDefaults.buttonColors(containerColor = FutverseDesign.accent, contentColor = FutverseDesign.background),
                shape = RoundedCornerShape(12.dp),
                contentPadding = PaddingValues(horizontal = 24.dp, vertical = 14.dp)
            ) {
                Text("CRIAR CARREIRA  →", fontWeight = FontWeight.Black)
            }
        }
    }
}
'''
if screen.exists() and screen.read_text(encoding="utf-8") != screen_source:
    raise SystemExit("Refusing to overwrite a different NativeCareerCreationScreen.kt")
screen.write_text(screen_source, encoding="utf-8")
print("Native career-name form and validated name-to-save-engine bridge installed.")
