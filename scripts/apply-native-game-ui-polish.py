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
d = d.replace(
    "Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF101B25),bg,Color(0xFF05080D)))).padding(horizontal=24.dp,vertical=14.dp)) {",
    "Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116),bg,Color(0xFF030906)))).padding(horizontal=24.dp, vertical=14.dp)) {"
)
d = d.replace(
    "Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116),bg,Color(0xFF030906)))).padding(horizontal=24.dp, vertical=14.dp)) {",
    "BoxWithConstraints(Modifier.fillMaxSize()) {\n        val compact=maxHeight<430.dp\n        Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116),bg,Color(0xFF030906)))).padding(horizontal=if(compact) 12.dp else 24.dp, vertical=if(compact) 8.dp else 14.dp)) {"
)
d = d.replace(
    "Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116),bg,Color(0xFF030906)))).padding(horizontal=24.dp, vertical=14.dp)) {",
    "BoxWithConstraints(Modifier.fillMaxSize()) {\n        val compact=maxHeight<430.dp\n        Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116),bg,Color(0xFF030906)))).padding(horizontal=if(compact) 12.dp else 24.dp, vertical=if(compact) 8.dp else 14.dp)) {"
)
d = d.replace('Text("FUTVERSE  /  CARREIRA",color=lime,fontSize=10.sp', 'Text("FUTVERSE  /  CARREIRA",color=lime,fontSize=if(compact) 7.sp else 10.sp')
d = d.replace('Text("Central da carreira",color=Color.White,fontSize=25.sp', 'Text("Central da carreira",color=Color.White,fontSize=if(compact) 18.sp else 25.sp')
d = d.replace('fontSize=9.sp,fontWeight=FontWeight.SemiBold,letterSpacing=.7.sp)', 'fontSize=if(compact) 6.sp else 9.sp,fontWeight=FontWeight.SemiBold,letterSpacing=.5.sp)', 1)
d = d.replace('Spacer(Modifier.height(14.dp))', 'Spacer(Modifier.height(if(compact) 6.dp else 14.dp))', 1)
d = d.replace('Modifier.weight(1f),horizontalArrangement=Arrangement.spacedBy(14.dp)', 'Modifier.weight(1f),horizontalArrangement=Arrangement.spacedBy(if(compact) 6.dp else 14.dp)', 1)
d = d.replace('verticalArrangement=Arrangement.spacedBy(14.dp)', 'verticalArrangement=Arrangement.spacedBy(if(compact) 6.dp else 14.dp)', 3)
d = d.replace('Modifier.weight(1f)){onAction(', 'Modifier.weight(1f),compact){onAction(')
d = d.replace('modifier:Modifier=Modifier,onClick:()->Unit)', 'modifier:Modifier=Modifier,compact:Boolean=false,onClick:()->Unit)')
d = d.replace('.clickable(onClick=onClick).padding(17.dp)', '.clickable(onClick=onClick).padding(if(compact) 8.dp else 17.dp)')
# Keep the dashboard row at its natural weighted height; the fixtures panel below sizes to content.
# Keep the dashboard tiles legible on landscape phones: icon and label share a compact row.
old_tile = """        Row(Modifier.fillMaxSize(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(if(compact) 6.dp else 12.dp)) {
            Box(Modifier.size(if(compact) 25.dp else 34.dp).background(accent.copy(alpha=.14f),RoundedCornerShape(10.dp)).border(1.dp,accent.copy(alpha=.38f),RoundedCornerShape(10.dp)),contentAlignment=Alignment.Center) {
                Text(glyph,color=accent,fontSize=if(compact) 14.sp else 19.sp,fontWeight=FontWeight.Bold)
            }
            Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(if(compact) 1.dp else 3.dp)) {
                Text(eyebrow,color=accent.copy(alpha=.92f),fontSize=if(compact) 6.sp else 8.sp,fontWeight=FontWeight.Bold,letterSpacing=if(compact) .5.sp else 1.1.sp,maxLines=1)
                Text(title,color=Color(0xFFF4F7FA),fontSize=if(compact) 9.sp else 12.sp,fontWeight=FontWeight.Black,letterSpacing=.15.sp,lineHeight=if(compact) 11.sp else 14.sp,maxLines=2)
            }
            if(!compact) Text("↗",color=Color(0xFF8294A3),fontSize=16.sp,fontWeight=FontWeight.Bold)
        }"""
new_tile = """        Row(Modifier.fillMaxSize(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(12.dp)) {
            Box(Modifier.size(34.dp).background(accent.copy(alpha=.14f),RoundedCornerShape(10.dp)).border(1.dp,accent.copy(alpha=.38f),RoundedCornerShape(10.dp)),contentAlignment=Alignment.Center) {
                Text(glyph,color=accent,fontSize=19.sp,fontWeight=FontWeight.Bold)
            }
            Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(3.dp)) {
                Text(eyebrow,color=accent.copy(alpha=.92f),fontSize=8.sp,fontWeight=FontWeight.Bold,letterSpacing=1.1.sp,maxLines=1)
                Text(title,color=Color(0xFFF4F7FA),fontSize=12.sp,fontWeight=FontWeight.Black,letterSpacing=.15.sp,lineHeight=14.sp,maxLines=1)
            }
            Text("↗",color=Color(0xFF8294A3),fontSize=16.sp,fontWeight=FontWeight.Bold)
        }"""
if old_tile in d:
    d = d.replace(old_tile, new_tile, 1)
elif "CareerTile(" not in d:
    raise SystemExit("Unknown dashboard tile layout; refusing unsafe rewrite")
# Apply compact dimensions to either supported tile composition without assuming its inner arrangement.
d = d.replace("Modifier.size(38.dp)", "Modifier.size(if(compact) 25.dp else 38.dp)")
d = d.replace("Modifier.size(34.dp)", "Modifier.size(if(compact) 25.dp else 34.dp)")
d = d.replace("fontSize=20.sp,fontWeight=FontWeight.Bold", "fontSize=if(compact) 14.sp else 20.sp,fontWeight=FontWeight.Bold")
d = d.replace("fontSize=19.sp,fontWeight=FontWeight.Bold", "fontSize=if(compact) 14.sp else 19.sp,fontWeight=FontWeight.Bold")
d = d.replace("fontSize=17.sp,fontWeight=FontWeight.Bold", "fontSize=if(compact) 12.sp else 17.sp,fontWeight=FontWeight.Bold")
d = d.replace("fontSize=8.sp,fontWeight=FontWeight.Bold,letterSpacing=1.25.sp", "fontSize=if(compact) 6.sp else 8.sp,fontWeight=FontWeight.Bold,letterSpacing=if(compact) .5.sp else 1.25.sp")
d = d.replace("fontSize=14.sp,fontWeight=FontWeight.Black,letterSpacing=.25.sp,lineHeight=17.sp", "fontSize=if(compact) 9.sp else 14.sp,fontWeight=FontWeight.Black,letterSpacing=.15.sp,lineHeight=if(compact) 11.sp else 17.sp,maxLines=2")
d = d.replace("fontSize=9.sp,lineHeight=13.sp)", "fontSize=6.sp,lineHeight=8.sp)", 1)
d = d.replace("verticalArrangement=Arrangement.spacedBy(5.dp)", "verticalArrangement=Arrangement.spacedBy(if(compact) 1.dp else 5.dp)")

d = d.replace(
    "Box(modifier.fillMaxWidth().background(Brush.linearGradient(listOf(Color(0xFF172633),Color(0xFF0C141E),Color(0xFF101A25))),shape).border(1.dp,accent.copy(alpha=.64f),shape)",
    "Box(modifier.fillMaxWidth().background(Brush.linearGradient(listOf(Color(0xFF183B28),Color(0xFF0D1D14),Color(0xFF10251B))),shape).border(1.dp,Color(0xFF31563A),shape)"
)
dashboard_anchor = "\n    }\n}\n}\n\n@Composable\nprivate fun CareerTile"
if "PRÓXIMOS COMPROMISSOS" not in d:
    if d.count(dashboard_anchor) != 1:
        raise SystemExit("Unknown dashboard fixture panel insertion point")
    fixture_panel = """
        if(!compact) {
        Spacer(Modifier.height(10.dp))
        Column(
            Modifier.fillMaxWidth()
                .background(Brush.linearGradient(listOf(Color(0xFF1C4930),Color(0xFF10251B),Color(0xFF0A1911))),RoundedCornerShape(16.dp))
                .border(1.dp,Color(0xFF47734A),RoundedCornerShape(16.dp))
                .padding(horizontal=16.dp,vertical=10.dp),
            verticalArrangement=Arrangement.spacedBy(7.dp)
        ) {
            Text("PRÓXIMOS COMPROMISSOS",color=Color(0xFFB7E8BD),fontSize=10.sp,fontWeight=FontWeight.Black,letterSpacing=1.4.sp)
            if(data.upcoming.isEmpty()) {
                Text("Nenhum compromisso próximo disponível.",color=Color(0xFF9EADBA),fontSize=11.sp)
            } else {
                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(12.dp)) {
                    data.upcoming.take(3).forEach { fixture ->
                        Column(Modifier.weight(1f).background(Color(0x332D6040),RoundedCornerShape(9.dp)).padding(9.dp)) {
                            Text(fixture.title,color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Bold,maxLines=1,overflow=androidx.compose.ui.text.style.TextOverflow.Ellipsis)
                            Text(fixture.detail,color=Color(0xFFB5C9BB),fontSize=9.sp,maxLines=1,overflow=androidx.compose.ui.text.style.TextOverflow.Ellipsis)
                        }
                    }
                }
            }
        }
        }
    }
}
}
 
@Composable
private fun CareerTile"""
    d = d.replace(dashboard_anchor, "\n" + fixture_panel, 1)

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
# The dedicated page generator uses semantic design tokens rather than legacy local color aliases.
s = s.replace(
    "Column(Modifier.fillMaxSize().background(FutverseDesign.background).padding(horizontal=24.dp,vertical=14.dp)) {",
    "Column(Modifier.fillMaxSize().animateContentSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116),FutverseDesign.background,Color(0xFF030906)))).padding(horizontal = 24.dp, vertical = 14.dp)) {"
)
s = s.replace(
    "background(FutverseDesign.surface,RoundedCornerShape(10.dp))",
    "background(Brush.linearGradient(listOf(Color(0xFF1B432C),Color(0xFF10251B))),RoundedCornerShape(10.dp))"
)
s = s.replace(
    "background(FutverseDesign.surface,RoundedCornerShape(11.dp))",
    "background(Brush.linearGradient(listOf(Color(0xFF1B432C),Color(0xFF10251B))),RoundedCornerShape(11.dp))"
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
    h = h.replace("import android.widget.FrameLayout\n", "import android.widget.FrameLayout\nimport androidx.compose.animation.Crossfade\nimport androidx.compose.foundation.layout.fillMaxSize\nimport androidx.compose.ui.Modifier\n")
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
h = h.replace('Crossfade(targetState = screen, label = "futverse-screen-transition")', 'Crossfade(targetState = screen, modifier = Modifier.fillMaxSize(), label = "futverse-screen-transition")')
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
import re

launcher = presentation / "NativeLauncherScreen.kt"
l = launcher.read_text(encoding="utf-8")
l = l.replace('import androidx.compose.foundation.background\n',
              'import androidx.compose.foundation.Canvas\nimport androidx.compose.foundation.background\n')
l = l.replace('import androidx.compose.ui.graphics.Color\n',
              'import androidx.compose.ui.graphics.Color\nimport androidx.compose.ui.geometry.Offset\nimport androidx.compose.ui.graphics.drawscope.Stroke\n')
l = l.replace('versionLabel: String = "RECONSTRUÇÃO NATIVA"',
              'versionLabel: String = "1.0 ALPHA"')
l = l.replace('Text("O MUNDO DO FUTEBOL NAS SUAS MÃOS",',
              'Text("O UNIVERSO DO FUTEBOL",')
l = l.replace('Text("Sua carreira. Suas decisões. Sua história.", color = FutverseText, fontSize = 25.sp, fontWeight = FontWeight.Bold, lineHeight = 31.sp)',
              'Text("Sua carreira.\\nSuas decisões.\\nSua história.", color = FutverseText, fontSize = 29.sp, fontWeight = FontWeight.Black, lineHeight = 33.sp)')
l = l.replace('Brush.linearGradient(listOf(Color(0xFF102D20), FutverseBlack, Color(0xFF071A12)))',
              'Brush.linearGradient(listOf(Color(0xFF153B27), Color(0xFF0A1A11), FutverseBlack, Color(0xFF102B1D)))')
# Replace the former floating football artwork with a drawn pitch panel.
pattern = re.compile(r'            Box\(Modifier\.weight\(0\.95f\)\.fillMaxHeight\(\), contentAlignment = Alignment\.Center\) \{.*?            \}\n        \}\n    \}\n\}', re.S)
art = '''            Box(Modifier.weight(0.95f).fillMaxHeight(), contentAlignment = Alignment.Center) {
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
                Text("A PRÓXIMA TEMPORADA COMEÇA AQUI",
                    Modifier.align(Alignment.BottomCenter).padding(bottom = 2.dp),
                    color = FutverseMuted, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.5.sp)
            }
        }
    }
}'''
l, n = pattern.subn(art, l, count=1)
if n != 1:
    raise SystemExit("Launcher artwork anchor not found; refusing unsafe rewrite")
if "Canvas(Modifier.fillMaxSize()" not in l or 'versionLabel: String = "1.0 ALPHA"' not in l:
    raise SystemExit("Premium launcher verification failed")
launcher.write_text(l, encoding="utf-8")

saves = presentation / "NativeSaveSelectionScreen.kt"
s = saves.read_text(encoding="utf-8")
s = s.replace('import androidx.compose.foundation.background\n',
              'import androidx.compose.foundation.background\nimport androidx.compose.foundation.shape.CircleShape\n')
s = s.replace('import androidx.compose.ui.graphics.Color\n',
              'import androidx.compose.ui.graphics.Color\nimport androidx.compose.ui.graphics.Brush\n')
s = s.replace('Modifier.fillMaxSize().background(Color(0xFF06110D)).padding(horizontal = 34.dp, vertical = 24.dp)',
              'Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0D2619), Color(0xFF07120C), Color(0xFF050D0A)))).padding(horizontal = 34.dp, vertical = 22.dp)')
s = s.replace('Button(onClick = onBack) { Text("VOLTAR") }',
              'OutlinedButton(onClick = onBack, shape = RoundedCornerShape(50)) { Text("←  VOLTAR", fontWeight = FontWeight.Bold) }')
s = s.replace('Text("SELECIONAR CARREIRA", color = Color(0xFFF1F8F1), fontSize = 22.sp, fontWeight = FontWeight.Black)',
              'Text("SUAS CARREIRAS", color = Color(0xFFF1F8F1), fontSize = 25.sp, fontWeight = FontWeight.Black, letterSpacing = 1.2.sp)')
s = s.replace('Text("Seus saves permanecem separados e identificáveis.", color = Color(0xFF9BB1A1), fontSize = 11.sp)',
              'Text("Continue uma jornada ou comece uma nova história.", color = Color(0xFF9BB1A1), fontSize = 11.sp)')
s = s.replace('Modifier.fillMaxWidth().border(1.dp, Color(0xFF294735), RoundedCornerShape(15.dp))',
              'Modifier.fillMaxWidth().border(1.dp, if (save.isActive) Color(0xFFC8F36A) else Color(0xFF355640), RoundedCornerShape(15.dp))')
s = s.replace('colors = CardDefaults.cardColors(containerColor = Color(0xFF10251B))',
              'colors = CardDefaults.cardColors(containerColor = Color(0xE612281C))')
if "SUAS CARREIRAS" not in s or "Brush.verticalGradient" not in s or "CircleShape" not in s:
    raise SystemExit("Premium save picker verification failed")
saves.write_text(s, encoding="utf-8")
