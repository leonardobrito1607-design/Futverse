#!/usr/bin/env python3
"""Polish native Compose career screens with a consistent sports-game visual language."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
presentation = root / "android/app/src/main/java/com/futverse/app/presentation"

dashboard = presentation / "NativeCareerDashboardScreen.kt"
d = dashboard.read_text(encoding="utf-8")
d = d.replace(
    "import androidx.compose.foundation.background\n",
    "import androidx.compose.foundation.background\nimport androidx.compose.foundation.BorderStroke\n"
)
d = d.replace(
    "import androidx.compose.ui.graphics.Color\n",
    "import androidx.compose.ui.graphics.Color\nimport androidx.compose.ui.graphics.Brush\n"
)
d = d.replace(
    "Column(Modifier.fillMaxSize().background(bg).padding(horizontal=26.dp,vertical=16.dp)) {",
    "Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116), bg, Color(0xFF030906)))).padding(horizontal=26.dp,vertical=16.dp)) {"
)
d = d.replace(
    "Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116), bg, Color(0xFF030906)))).padding(horizontal=26.dp,vertical=16.dp)) {",
    "Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116), bg, Color(0xFF030906)))).padding(horizontal = 26.dp, vertical = 16.dp)) {"
)
d = d.replace(
    "Row(Modifier.fillMaxWidth().background(panel,RoundedCornerShape(14.dp)).padding(14.dp),verticalAlignment=Alignment.CenterVertically) {",
    "Row(Modifier.fillMaxWidth().background(Brush.linearGradient(listOf(Color(0xFF1C4930), Color(0xFF10251B), Color(0xFF0A1911))),RoundedCornerShape(16.dp)).border(1.dp,Color(0xFF47734A),RoundedCornerShape(16.dp)).padding(16.dp),verticalAlignment=Alignment.CenterVertically) {"
)
d = d.replace(
    "Column(modifier.background(Color(0xFF10251B),RoundedCornerShape(10.dp)).padding(10.dp)){",
    "Column(modifier.background(Brush.linearGradient(listOf(Color(0xFF183B28),Color(0xFF0D1D14))),RoundedCornerShape(12.dp)).border(1.dp,Color(0xFF294B34),RoundedCornerShape(12.dp)).padding(10.dp)){"
)
d = d.replace(
    "Column(modifier.fillMaxWidth().background(Color(0xFF10251B),RoundedCornerShape(12.dp)).border(1.dp,Color(0xFF294735),RoundedCornerShape(12.dp)).padding(11.dp)){",
    "Column(modifier.fillMaxWidth().background(Brush.linearGradient(listOf(Color(0xFF142F20),Color(0xFF0B1A12))),RoundedCornerShape(14.dp)).border(1.dp,Color(0xFF31563A),RoundedCornerShape(14.dp)).padding(12.dp)){"
)
d = d.replace(
    "Column(Modifier.fillMaxWidth().background(Color(0xFF0A1A12),RoundedCornerShape(7.dp)).padding(7.dp)){",
    "Column(Modifier.fillMaxWidth().background(Brush.horizontalGradient(listOf(Color(0xFF14291C),Color(0xFF0A170F))),RoundedCornerShape(8.dp)).border(1.dp,Color(0xFF203D2A),RoundedCornerShape(8.dp)).padding(8.dp)){"
)
if "Brush.verticalGradient" not in d or "Color(0xFF47734A)" not in d:
    raise SystemExit("Dashboard visual polish did not apply")
dashboard.write_text(d, encoding="utf-8")

sections = presentation / "NativeCareerSectionScreen.kt"
s = sections.read_text(encoding="utf-8")
s = s.replace(
    "import androidx.compose.foundation.background\n",
    "import androidx.compose.foundation.background\nimport androidx.compose.animation.animateContentSize\n"
)
s = s.replace(
    "import androidx.compose.ui.graphics.Color\n",
    "import androidx.compose.ui.graphics.Color\nimport androidx.compose.ui.graphics.Brush\n"
)
s = s.replace(
    "Column(Modifier.fillMaxSize().background(bg).padding(horizontal=24.dp,vertical=14.dp)) {",
    "Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116),bg,Color(0xFF030906)))).padding(horizontal = 24.dp, vertical = 14.dp)) {"
)
s = s.replace(
    "Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116),bg,Color(0xFF030906)))).padding(horizontal=24.dp,vertical=14.dp)) {",
    "Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116),bg,Color(0xFF030906)))).padding(horizontal = 24.dp, vertical = 14.dp)) {"
)
s = s.replace(
    "Row(Modifier.fillMaxWidth().background(panel,RoundedCornerShape(10.dp)).padding(10.dp),verticalAlignment=Alignment.CenterVertically) {",
    "Row(Modifier.fillMaxWidth().background(Brush.linearGradient(listOf(Color(0xFF1B432C),Color(0xFF10251B))),RoundedCornerShape(12.dp)).border(1.dp,Color(0xFF31563A),RoundedCornerShape(12.dp)).padding(11.dp),verticalAlignment=Alignment.CenterVertically) {"
)
s = s.replace(
    "val rowModifier = Modifier.fillMaxWidth().then(",
    "val rowModifier = Modifier.fillMaxWidth().animateContentSize().then("
)
s = s.replace(
    ").background(panel,RoundedCornerShape(9.dp)).border(1.dp,Color(0xFF294735),RoundedCornerShape(9.dp)).padding(horizontal=12.dp,vertical=9.dp)",
    ").background(Brush.linearGradient(listOf(Color(0xFF153522),Color(0xFF0B1A12))),RoundedCornerShape(11.dp)).border(1.dp,Color(0xFF31563A),RoundedCornerShape(11.dp)).padding(horizontal=13.dp,vertical=10.dp)"
)
if "animateContentSize()" not in s or "Brush.verticalGradient" not in s or "Brush.linearGradient" not in s:
    raise SystemExit("Career section visual polish did not apply")
sections.write_text(s, encoding="utf-8")

# Give native route changes a restrained, game-like crossfade instead of an abrupt screen swap.
host = presentation / "NativeShellHostView.kt"
h = host.read_text(encoding="utf-8")
if "import androidx.compose.animation.Crossfade" not in h:
    h = h.replace("import android.widget.FrameLayout\n", "import android.widget.FrameLayout\nimport androidx.compose.animation.Crossfade\n")
if "Crossfade(targetState = screen" not in h:
    old = """                when (screen) {
"""
    new = """                Crossfade(targetState = screen, label = "futverse-screen-transition") { activeScreen ->
                    when (activeScreen) {
"""
    if h.count(old) != 1:
        raise SystemExit("Unknown native host screen switch; refusing unsafe transition patch")
    h = h.replace(old, new)
    switch_start = h.index('Crossfade(targetState = screen')
    tail = """                }
            }
        }
    }"""
    replacement = """                    }
                }
            }
        }
    }"""
    tail_start = h.find(tail, switch_start)
    if tail_start < 0 or h.find(tail, tail_start + len(tail)) >= 0:
        raise SystemExit("Unknown native host transition closing point")
    h = h[:tail_start] + replacement + h[tail_start + len(tail):]
host.write_text(h, encoding="utf-8")
gradle = root / "android/app/build.gradle.kts"
g = gradle.read_text(encoding="utf-8")
animation_dependency = '    implementation("androidx.compose.animation:animation")'
if animation_dependency not in g:
    anchor = '    implementation("androidx.compose.material3:material3")'
    if g.count(anchor) != 1: raise SystemExit("Unknown Compose dependency insertion point")
    g = g.replace(anchor, anchor + "\n" + animation_dependency)
gradle.write_text(g, encoding="utf-8")
print("Native career dashboard and section screens received shared Futverse styling and animated route transitions.")


# Premium pass for the native launcher and career picker.
launcher = presentation / "NativeLauncherScreen.kt"
l = launcher.read_text(encoding="utf-8")
l = l.replace(
    'versionLabel: String = "RECONSTRUÇÃO NATIVA"',
    'versionLabel: String = "1.0 ALPHA"'
)
l = l.replace(
    'Brush.linearGradient(listOf(Color(0xFF102D20), FutverseBlack, Color(0xFF071A12)))',
    'Brush.linearGradient(listOf(Color(0xFF153B27), Color(0xFF0A1A11), FutverseBlack, Color(0xFF102B1D)))'
)
l = l.replace(
    'Text("O MUNDO DO FUTEBOL NAS SUAS MÃOS", color = FutverseLime, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 2.sp)',
    'Text("O UNIVERSO DO FUTEBOL", color = FutverseLime, fontSize = 10.sp, fontWeight = FontWeight.ExtraBold, letterSpacing = 2.5.sp)'
)
l = l.replace(
    'Text("Sua carreira. Suas decisões. Sua história.", color = FutverseText, fontSize = 25.sp, fontWeight = FontWeight.Bold, lineHeight = 31.sp)',
    '''Row(
                        Modifier.background(Color(0x332A6A3B), RoundedCornerShape(30.dp)).border(1.dp, Color(0x6659A66A), RoundedCornerShape(30.dp)).padding(horizontal = 11.dp, vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Box(Modifier.size(6.dp).background(FutverseLime, CircleShape))
                        Spacer(Modifier.width(7.dp))
                        Text("SUA PRÓXIMA HISTÓRIA COMEÇA AQUI", color = FutverseLime, fontSize = 9.sp, fontWeight = FontWeight.Bold, letterSpacing = .8.sp)
                    }
                    Spacer(Modifier.height(12.dp))
                    Text("Sua carreira.\\\\nSuas decisões.\\\\nSua história.", color = FutverseText, fontSize = 29.sp, fontWeight = FontWeight.Black, lineHeight = 33.sp)'''
)
l = l.replace(
    'Spacer(Modifier.height(10.dp))\\n                    LauncherAction("CONFIGURAÇÕES", false, onSettings)\\n                    Spacer(Modifier.height(10.dp))\\n                    LauncherAction("SOBRE", false, onAbout)',
    'Spacer(Modifier.height(10.dp))\\n                    Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {\\n                        Box(Modifier.weight(1f)) { LauncherAction("CONFIGURAÇÕES", false, onSettings) }\\n                        Box(Modifier.weight(.72f)) { LauncherAction("SOBRE", false, onAbout) }\\n                    }'
)
l = l.replace(
    'Box(Modifier.weight(0.95f).fillMaxHeight(), contentAlignment = Alignment.Center) {\\n                Box(\\n                    Modifier.size(260.dp).background(\\n                        Brush.radialGradient(listOf(Color(0x5539D875), Color.Transparent)),\\n                        CircleShape\\n                    ),\\n                    contentAlignment = Alignment.Center\\n                ) {\\n                    Text("⚽", fontSize = 154.sp, textAlign = TextAlign.Center)\\n                }\\n                Text(\\n                    "A PRÓXIMA TEMPORADA COMEÇA AQUI",',
    '''Box(Modifier.weight(0.95f).fillMaxHeight(), contentAlignment = Alignment.Center) {
                Box(
                    Modifier.fillMaxWidth().fillMaxHeight(.84f)
                        .background(Brush.linearGradient(listOf(Color(0xFF19442D), Color(0xFF0B1C12), Color(0xFF07120C))), RoundedCornerShape(26.dp))
                        .border(1.dp, Color(0x554C8B58), RoundedCornerShape(26.dp))
                ) {
                    Canvas(Modifier.fillMaxSize().padding(25.dp)) {
                        val w = size.width
                        val h = size.height
                        val line = Color(0x665FCB78)
                        val sw = 2.dp.toPx()
                        drawRoundRect(line, Offset(w * .06f, h * .07f), androidx.compose.ui.geometry.Size(w * .88f, h * .86f), androidx.compose.ui.geometry.CornerRadius(12.dp.toPx()), style = Stroke(sw))
                        drawLine(line, Offset(w * .5f, h * .07f), Offset(w * .5f, h * .93f), sw)
                        drawCircle(line, h * .15f, Offset(w * .5f, h * .5f), style = Stroke(sw))
                        drawRect(line, Offset(w * .06f, h * .29f), androidx.compose.ui.geometry.Size(w * .17f, h * .42f), style = Stroke(sw))
                        drawRect(line, Offset(w * .77f, h * .29f), androidx.compose.ui.geometry.Size(w * .17f, h * .42f), style = Stroke(sw))
                    }
                    Column(Modifier.align(Alignment.TopStart).padding(20.dp)) {
                        Text("FOOTBALL", color = Color(0xFFB8D6BD), fontSize = 9.sp, fontWeight = FontWeight.Bold, letterSpacing = 2.sp)
                        Text("MANAGEMENT", color = FutverseText, fontSize = 16.sp, fontWeight = FontWeight.Black, letterSpacing = 1.2.sp)
                    }
                    Text("⚽", Modifier.align(Alignment.Center), fontSize = 70.sp)
                    Column(Modifier.align(Alignment.BottomStart).padding(20.dp)) {
                        Text("CADA CLUBE TEM UMA HISTÓRIA.", color = FutverseLime, fontSize = 9.sp, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.sp)
                        Text("Qual será a sua?", color = FutverseText, fontSize = 17.sp, fontWeight = FontWeight.Bold)
                    }
                }
                Text(
                    "A PRÓXIMA TEMPORADA COMEÇA AQUI",'''
)
if "Canvas(Modifier.fillMaxSize()" in l and "FOOTBALL" in l and 'versionLabel: String = "1.0 ALPHA"' in l:
    launcher.write_text(l, encoding="utf-8")
else:
    raise SystemExit("Premium launcher transformation did not fully apply")

saves = presentation / "NativeSaveSelectionScreen.kt"
s = saves.read_text(encoding="utf-8")
s = s.replace(
    'import androidx.compose.ui.graphics.Color\\n',
    'import androidx.compose.ui.graphics.Color\\nimport androidx.compose.ui.graphics.Brush\\nimport androidx.compose.foundation.shape.CircleShape\\n'
)
s = s.replace(
    'Column(\\n        Modifier.fillMaxSize().background(Color(0xFF06110D)).padding(horizontal = 34.dp, vertical = 24.dp)\\n    ) {',
    'Column(\\n        Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0D2619), Color(0xFF07120C), Color(0xFF050D0A)))).padding(horizontal = 34.dp, vertical = 22.dp)\\n    ) {'
)
s = s.replace(
    'Button(onClick = onBack) { Text("VOLTAR") }',
    'OutlinedButton(onClick = onBack, shape = RoundedCornerShape(50), border = androidx.compose.foundation.BorderStroke(1.dp, Color(0xFF47634C))) { Text("←  VOLTAR", fontWeight = FontWeight.Bold) }'
)
s = s.replace(
    'Text("SELECIONAR CARREIRA", color = Color(0xFFF1F8F1), fontSize = 22.sp, fontWeight = FontWeight.Black)',
    'Text("SUAS CARREIRAS", color = Color(0xFFF1F8F1), fontSize = 25.sp, fontWeight = FontWeight.Black, letterSpacing = 1.2.sp)'
)
s = s.replace(
    'Text("Seus saves permanecem separados e identificáveis.", color = Color(0xFF9BB1A1), fontSize = 11.sp)',
    'Text("Continue uma jornada ou comece uma nova história.", color = Color(0xFF9BB1A1), fontSize = 11.sp)'
)
s = s.replace(
    'Modifier.fillMaxWidth().border(1.dp, Color(0xFF294735), RoundedCornerShape(15.dp))',
    'Modifier.fillMaxWidth().border(1.dp, if (save.isActive) Color(0xFF9ACD58) else Color(0xFF355640), RoundedCornerShape(15.dp))'
)
s = s.replace(
    'colors = CardDefaults.cardColors(containerColor = Color(0xFF10251B))',
    'colors = CardDefaults.cardColors(containerColor = Color(0xE612281C))'
)
s = s.replace(
    'Column(Modifier.weight(1f)) {\\n                            Text(save.name,',
    'Row(verticalAlignment = Alignment.CenterVertically) {\\n                            Box(Modifier.size(38.dp).background(Color(0x332E693B), CircleShape), contentAlignment = Alignment.Center) { Text("⚽", fontSize = 20.sp) }\\n                            Spacer(Modifier.width(12.dp))\\n                            Column(Modifier.weight(1f)) {\\n                            Text(save.name,'
)
s = s.replace(
    'Text(save.updatedLabel, color = Color(0xFF9BB1A1), fontSize = 10.sp)\\n                        }\\n                        Row(horizontalArrangement',
    'Text(save.updatedLabel, color = Color(0xFF9BB1A1), fontSize = 10.sp)\\n                            }\\n                        }\\n                        Row(horizontalArrangement'
)
s = s.replace(
    'Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {',
    'Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {'
)
if "SUAS CARREIRAS" in s and "CircleShape" in s and "Brush.verticalGradient" in s:
    saves.write_text(s, encoding="utf-8")
else:
    raise SystemExit("Premium save picker transformation did not fully apply")

# Imports required by the stadium-pitch hero artwork.
l = launcher.read_text(encoding="utf-8")
l = l.replace("import androidx.compose.foundation.background\n", "import androidx.compose.foundation.Canvas\nimport androidx.compose.foundation.background\n")
l = l.replace("import androidx.compose.ui.graphics.Color\n", "import androidx.compose.ui.graphics.Color\nimport androidx.compose.ui.graphics.drawscope.Stroke\n")
launcher.write_text(l, encoding="utf-8")
