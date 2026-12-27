#!/usr/bin/env python3
"""Install a compile-checked native Compose presentation foundation without replacing MainActivity."""
from pathlib import Path
import sys

project = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
root_gradle = project / "android/build.gradle.kts"
app_gradle = project / "android/app/build.gradle.kts"
root = root_gradle.read_text(encoding="utf-8")
app = app_gradle.read_text(encoding="utf-8")

old_root = '''plugins {
    id("com.android.application") version "9.5.3" apply false
}
'''
new_root = '''plugins {
    id("com.android.application") version "9.5.3" apply false
    id("org.jetbrains.kotlin.plugin.compose") version "2.4.21" apply false
}
'''
if new_root not in root:
    if old_root not in root:
        raise SystemExit("Unrecognized root Android Gradle plugin block.")
    root = root.replace(old_root, new_root)
    root_gradle.write_text(root, encoding="utf-8")

old_plugins = '''plugins {
    id("com.android.application")
}
'''
new_plugins = '''plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.plugin.compose")
}
'''
if new_plugins not in app:
    if old_plugins not in app:
        raise SystemExit("Unrecognized app Gradle plugin block.")
    app = app.replace(old_plugins, new_plugins)

if "compose = true" not in app:
    old_features = '''    buildFeatures {
        buildConfig = true
    }'''
    new_features = '''    buildFeatures {
        buildConfig = true
        compose = true
    }'''
    if old_features not in app:
        raise SystemExit("Unrecognized buildFeatures block.")
    app = app.replace(old_features, new_features)
if "compileSdk = 36" not in app:
    raise SystemExit("Expected the verified compileSdk 36 baseline.")
legacy_kotlin_options = '''    kotlinOptions {
        jvmTarget = "17"
    }
'''
app = app.replace(legacy_kotlin_options, "")
if "androidx.compose:compose-bom:2026.04.01" not in app:
    old_dependencies = '''dependencies {
    implementation("androidx.webkit:webkit:1.15.0")
}'''
    new_dependencies = '''dependencies {
    implementation("androidx.webkit:webkit:1.15.0")
    val composeBom = platform("androidx.compose:compose-bom:2026.04.01")
    implementation(composeBom)
    implementation("androidx.activity:activity-compose:1.13.0")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.animation:animation")
    implementation("androidx.compose.ui:ui-tooling-preview")
    debugImplementation("androidx.compose.ui:ui-tooling")
}'''
    if old_dependencies not in app:
        raise SystemExit("Unrecognized app dependencies block.")
    app = app.replace(old_dependencies, new_dependencies)
lifecycle_dependency = '    implementation("androidx.lifecycle:lifecycle-runtime-android:2.9.4")'
if lifecycle_dependency not in app:
    anchor_dependency = '    implementation("androidx.activity:activity-compose:1.13.0")'
    if app.count(anchor_dependency) != 1:
        raise SystemExit("Unrecognized Compose activity dependency insertion point.")
    app = app.replace(anchor_dependency, anchor_dependency + "\n" + lifecycle_dependency)

app_gradle.write_text(app, encoding="utf-8")

src = project / "android/app/src/main/java/com/futverse/app/presentation"
src.mkdir(parents=True, exist_ok=True)
(src / "NativeLauncherScreen.kt").write_text(r'''package com.futverse.app.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val FutverseBlack = Color(0xFF06110D)
private val FutverseLime = Color(0xFFC8F36A)
private val FutverseGreen = Color(0xFF63D58A)
private val FutverseText = Color(0xFFF1F8F1)
private val FutverseMuted = Color(0xFF9BB1A1)

@Composable
fun FutverseNativeTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = darkColorScheme(
            background = FutverseBlack,
            surface = Color(0xFF10251B),
            primary = FutverseLime,
            secondary = FutverseGreen,
            onBackground = FutverseText,
            onSurface = FutverseText,
            onPrimary = FutverseBlack
        ),
        content = content
    )
}

/** Landscape launcher foundation. MainActivity stays on the legacy path until saves and navigation are integrated. */
@Composable
fun NativeLauncherScreen(
    onPlay: () -> Unit,
    onSettings: () -> Unit,
    onAbout: () -> Unit,
    versionLabel: String = "RECONSTRUÇÃO NATIVA"
) {
    Box(
        Modifier.fillMaxSize().background(
            Brush.linearGradient(listOf(Color(0xFF102D20), FutverseBlack, Color(0xFF071A12)))
        )
    ) {
        Row(
            Modifier.fillMaxSize().padding(horizontal = 42.dp, vertical = 28.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1.05f).fillMaxHeight(), verticalArrangement = Arrangement.SpaceBetween) {
                Column {
                    Text("FUTVERSE", color = FutverseText, fontSize = 34.sp, fontWeight = FontWeight.Black, letterSpacing = 3.sp)
                    Text("O MUNDO DO FUTEBOL NAS SUAS MÃOS", color = FutverseLime, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 2.sp)
                }
                Column(Modifier.fillMaxWidth(0.82f)) {
                    Text("Sua carreira. Suas decisões. Sua história.", color = FutverseText, fontSize = 25.sp, fontWeight = FontWeight.Bold, lineHeight = 31.sp)
                    Spacer(Modifier.height(22.dp))
                    LauncherAction("JOGAR", true, onPlay)
                    Spacer(Modifier.height(10.dp))
                    LauncherAction("CONFIGURAÇÕES", false, onSettings)
                    Spacer(Modifier.height(10.dp))
                    LauncherAction("SOBRE", false, onAbout)
                }
                Text("FUTVERSE  •  " + versionLabel, color = FutverseMuted, fontSize = 10.sp, letterSpacing = 1.2.sp)
            }
            Spacer(Modifier.width(20.dp))
            Box(Modifier.weight(0.95f).fillMaxHeight(), contentAlignment = Alignment.Center) {
                Box(
                    Modifier.size(260.dp).background(
                        Brush.radialGradient(listOf(Color(0x5539D875), Color.Transparent)),
                        CircleShape
                    ),
                    contentAlignment = Alignment.Center
                ) {
                    Text("⚽", fontSize = 154.sp, textAlign = TextAlign.Center)
                }
                Text(
                    "A PRÓXIMA TEMPORADA COMEÇA AQUI",
                    Modifier.align(Alignment.BottomCenter).padding(bottom = 10.dp),
                    color = FutverseMuted, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.5.sp
                )
            }
        }
    }
}

@Composable
private fun LauncherAction(label: String, primary: Boolean, onClick: () -> Unit) {
    Button(
        onClick = onClick,
        modifier = Modifier.fillMaxWidth().height(54.dp).then(
            if (primary) Modifier else Modifier.border(1.dp, Color(0xFF34513D), RoundedCornerShape(12.dp))
        ),
        shape = RoundedCornerShape(12.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = if (primary) FutverseLime else Color(0xCC10251B),
            contentColor = if (primary) FutverseBlack else FutverseText
        )
    ) {
        Text(label, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.1.sp)
    }
}
''', encoding="utf-8")

(src / "NativeSaveSelectionScreen.kt").write_text(r'''package com.futverse.app.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

data class NativeSaveSlotUiModel(
    val id: String,
    val name: String,
    val season: Int,
    val matches: Int,
    val updatedLabel: String,
    val isPrincipal: Boolean
)

/** Pure UI only: storage discovery and mutations are injected through callbacks. */
@Composable
fun NativeSaveSelectionScreen(
    saves: List<NativeSaveSlotUiModel>,
    onOpenSave: (String) -> Unit,
    onCreateCareer: () -> Unit,
    onBack: () -> Unit
) {
    Column(
        Modifier.fillMaxSize().background(Color(0xFF06110D)).padding(horizontal = 34.dp, vertical = 24.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Button(onClick = onBack) { Text("VOLTAR") }
            Column(Modifier.padding(start = 18.dp)) {
                Text("SELECIONAR CARREIRA", color = Color(0xFFF1F8F1), fontSize = 22.sp, fontWeight = FontWeight.Black)
                Text("Seus saves permanecem separados e identificáveis.", color = Color(0xFF9BB1A1), fontSize = 11.sp)
            }
        }
        Spacer(Modifier.height(18.dp))
        LazyColumn(
            Modifier.weight(1f).fillMaxWidth(),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            items(saves, key = { it.id }) { save ->
                Card(
                    Modifier.fillMaxWidth().border(1.dp, Color(0xFF294735), RoundedCornerShape(15.dp)),
                    shape = RoundedCornerShape(15.dp),
                    colors = CardDefaults.cardColors(containerColor = Color(0xFF10251B))
                ) {
                    Row(
                        Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 14.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column(Modifier.weight(1f)) {
                            Text(save.name, color = Color(0xFFF1F8F1), fontSize = 16.sp, fontWeight = FontWeight.Bold)
                            val kind = if (save.isPrincipal) "SAVE PRINCIPAL" else "CARREIRA"
                            Text(
                                kind + "  •  TEMPORADA " + save.season + "  •  " + save.matches + " PARTIDAS",
                                color = Color(0xFFC8F36A), fontSize = 10.sp, fontWeight = FontWeight.Bold
                            )
                            Text(save.updatedLabel, color = Color(0xFF9BB1A1), fontSize = 10.sp)
                        }
                        Button(onClick = { onOpenSave(save.id) }) { Text("ABRIR", fontWeight = FontWeight.ExtraBold) }
                    }
                }
            }
            if (saves.isEmpty()) {
                item {
                    Text(
                        "Nenhuma carreira encontrada. A lista será conectada ao repositório de saves.",
                        color = Color(0xFF9BB1A1), modifier = Modifier.padding(16.dp)
                    )
                }
            }
        }
        Spacer(Modifier.height(12.dp))
        Button(onClick = onCreateCareer, modifier = Modifier.align(Alignment.End)) {
            Text("＋  NOVA CARREIRA", fontWeight = FontWeight.ExtraBold)
        }
    }
}
''', encoding="utf-8")

print("Native Compose presentation foundation installed; launcher remains intentionally unwired.")
