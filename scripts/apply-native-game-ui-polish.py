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
