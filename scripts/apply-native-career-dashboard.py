#!/usr/bin/env python3
"""Integrate the first real career screen as native Compose, backed by live simulator state."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
html_files = [root / "pwa/index.html", root / "android/app/src/main/assets/index.html"]
api = r"""
  function nativeCareerDashboardSnapshot(){
    const s=stats(),world=state.livingWorld||{},upcoming=nextFixturesPreview(6),recent=(state.history||[]).slice(-6).reverse();
    const cups=competitions.filter(c=>c.type==='cup'&&c.kind==='domestic');
    return {season:s.season,clubs:globalClubDirectory().length,competitions:s.competitions,matches:s.matches,
      leaguesCompleted:competitions.filter(c=>c.type==='league'&&isLeagueComplete(c)).length,
      leaguesTotal:competitions.filter(c=>c.type==='league').length,cupsTotal:cups.length,
      cupsActive:cups.filter(c=>state.cupResults[c.id]?.season===state.season&&!state.cupResults[c.id]?.winner&&state.cupResults[c.id]?.rounds?.length).length,
      cupsCompleted:cups.filter(c=>state.cupResults[c.id]?.season===state.season&&state.cupResults[c.id]?.winner).length,
      managers:Object.keys(world.managers||{}).length,players:(world.players||[]).length,transfers:Number(world.totals?.transfers)||0,
      upcoming:upcoming.map(m=>({home:m.a,away:m.b,competition:m.comp.name,round:m.round,group:m.group||''})),
      recent:recent.map(m=>({home:m.a,away:m.b,homeScore:m.h,awayScore:m.v,competition:m.comp,round:m.round}))};
  }
  global.FutverseNativeCareer={snapshot:nativeCareerDashboardSnapshot,action:(action,value)=>{
    if(action==='simulate-all'){doAction('simulate-all');return true;}
    if(action==='simulate-season'){doAction('finish-season');return true;}
    if(['calendar','competitions','clubs','strength','save'].includes(value)){navigate(value);return true;}return false;
  }};
"""
for path in html_files:
    text = path.read_text(encoding="utf-8")
    if "global.FutverseNativeCareer={snapshot:nativeCareerDashboardSnapshot" not in text:
        anchor = "  function render(){\n    if(!appRoot)return;"
        if text.count(anchor) != 1: raise SystemExit(f"Unknown render anchor: {path}")
        text = text.replace(anchor, api + anchor)
    marker = "    const pill=document.getElementById('seasonPill');if(pill)pill.textContent=`TEMPORADA ${state.season}`;"
    if "onCareerDashboardSnapshot(JSON.stringify(nativeCareerDashboardSnapshot()))" not in text:
        pos = text.find(marker)
        if pos < 0: raise SystemExit(f"Unknown dashboard render marker: {path}")
        end = text.find("\n", pos)
        text = text[:end] + "\n    if(document.body.classList.contains('career-active')&&currentView==='home'&&!global.__futverseNativeSectionRoute&&global.FutverseAndroid?.onCareerDashboardSnapshot){try{global.FutverseAndroid.onCareerDashboardSnapshot(JSON.stringify(nativeCareerDashboardSnapshot()));}catch(error){console.warn('Native dashboard sync deferred.',error);}}" + text[end:]
    path.write_text(text, encoding="utf-8")

base = root / "android/app/src/main/java/com/futverse/app"
presentation = base / "presentation"
presentation.mkdir(parents=True, exist_ok=True)
(presentation / "NativeCareerDashboardScreen.kt").write_text(r'''package com.futverse.app.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
import org.json.JSONArray
import org.json.JSONObject

data class CareerFixtureUi(val title: String, val detail: String)
data class CareerDashboardUi(val season:Int,val clubs:Int,val competitions:Int,val matches:Int,
    val leaguesCompleted:Int,val leaguesTotal:Int,val cupsActive:Int,val managers:Int,val players:Int,val transfers:Int,
    val upcoming:List<CareerFixtureUi>,val recent:List<CareerFixtureUi>) {
    companion object {
        fun fromJson(raw:String):CareerDashboardUi {
            val o=JSONObject(raw)
            fun list(key:String, recent:Boolean):List<CareerFixtureUi> {
                val a=o.optJSONArray(key)?:JSONArray()
                return (0 until a.length()).mapNotNull { i ->
                    val x=a.optJSONObject(i)?:return@mapNotNull null
                    val home=x.optString("home").trim()
                    val away=x.optString("away").trim()
                    val competition=x.optString("competition").trim()
                    if(home.isBlank()||away.isBlank()||competition.isBlank()) return@mapNotNull null
                    if(recent) CareerFixtureUi("$home  ${x.optString("homeScore","—")} × ${x.optString("awayScore","—")}  $away",competition)
                    else CareerFixtureUi("$home  ×  $away","$competition • Rodada ${x.optInt("round")}" + if(x.optString("group").isBlank()) "" else " • ${x.optString("group")}")
                }
            }
            return CareerDashboardUi(o.optInt("season",2027),o.optInt("clubs"),o.optInt("competitions"),o.optInt("matches"),
                o.optInt("leaguesCompleted"),o.optInt("leaguesTotal"),o.optInt("cupsActive"),o.optInt("managers"),o.optInt("players"),o.optInt("transfers"),
                list("upcoming",false),list("recent",true))
        }
    }
}

@Composable
fun NativeCareerDashboardScreen(data:CareerDashboardUi,onAction:(String,String?)->Unit,onMenu:()->Unit) {
    val bg=Color(0xFF070B12)
    val lime=Color(0xFF69E66E)
    BoxWithConstraints(Modifier.fillMaxSize()) {
        val compact=maxHeight<430.dp
        Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF101B25),bg,Color(0xFF05080D)))).padding(horizontal=if(compact) 12.dp else 24.dp, vertical=if(compact) 8.dp else 14.dp)) {
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.SpaceBetween) {
                Column(verticalArrangement=Arrangement.spacedBy(if(compact) 0.dp else 2.dp)) {
                    Text("FUTVERSE  /  CARREIRA",color=lime,fontSize=if(compact) 7.sp else 10.sp,fontWeight=FontWeight.Bold,letterSpacing=if(compact) 1.sp else 2.sp)
                    Text("Central da carreira",color=Color.White,fontSize=if(compact) 18.sp else 25.sp,fontWeight=FontWeight.Black)
                    Text("TEMPORADA ${data.season}   •   ${data.clubs} CLUBES   •   ${data.competitions} COMPETIÇÕES",color=Color(0xFF9EADBA),fontSize=if(compact) 6.sp else 9.sp,fontWeight=FontWeight.SemiBold,letterSpacing=.5.sp)
                }
                Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(if(compact) 5.dp else 10.dp)) {
                    OutlinedButton(onClick=onMenu,colors=ButtonDefaults.outlinedButtonColors(contentColor=Color(0xFFDCE7EC)),border=androidx.compose.foundation.BorderStroke(1.dp,Color(0xFF334452)),shape=RoundedCornerShape(9.dp),contentPadding=PaddingValues(horizontal=if(compact) 8.dp else 16.dp,vertical=if(compact) 4.dp else 10.dp)) { Text("‹  MENU",fontSize=if(compact) 7.sp else 10.sp,fontWeight=FontWeight.Bold) }
                    OutlinedButton(onClick={onAction("simulate-season",null)},colors=ButtonDefaults.outlinedButtonColors(contentColor=Color(0xFFEAF4ED)),border=androidx.compose.foundation.BorderStroke(1.dp,Color(0xFF4C8E5B)),shape=RoundedCornerShape(9.dp),contentPadding=PaddingValues(horizontal=if(compact) 8.dp else 18.dp,vertical=if(compact) 4.dp else 13.dp)) {
                        Text("SIMULAR UMA TEMPORADA",fontSize=if(compact) 7.sp else 11.sp,fontWeight=FontWeight.Black,letterSpacing=.2.sp)
                    }
                    Button(onClick={onAction("simulate-all",null)},colors=ButtonDefaults.buttonColors(containerColor=Color(0xFF55D95F),contentColor=Color(0xFF06110A)),shape=RoundedCornerShape(9.dp),contentPadding=PaddingValues(horizontal=if(compact) 10.dp else 24.dp,vertical=if(compact) 4.dp else 13.dp)) {
                        Text("▶   CONTINUAR / AVANÇAR",fontSize=if(compact) 7.sp else 12.sp,fontWeight=FontWeight.Black,letterSpacing=.25.sp)
                    }
                }
            }
            Spacer(Modifier.height(if(compact) 6.dp else 14.dp))
            Row(Modifier.fillMaxWidth().weight(1f),horizontalArrangement=Arrangement.spacedBy(if(compact) 6.dp else 14.dp)) {
                Column(Modifier.weight(1f).fillMaxHeight(),verticalArrangement=Arrangement.spacedBy(if(compact) 6.dp else 14.dp)) {
                    CareerTile("GESTÃO DE TEMPORADA","Calendário, agenda e decisões da temporada","CALENDÁRIO","▦",Color(0xFF32D66B),Modifier.weight(1f),compact){onAction("navigate","calendar")}
                    CareerTile("ESTATÍSTICAS","Números, desempenho e históricos","DADOS DA CARREIRA","▥",Color(0xFFB45AE8),Modifier.weight(1f),compact){onAction("navigate","statistics")}
                }
                Column(Modifier.weight(.72f).fillMaxHeight(),verticalArrangement=Arrangement.spacedBy(if(compact) 6.dp else 14.dp)) {
                    CareerTile("COMPETIÇÕES","Classificação da última competição selecionada","ÚLTIMA TABELA","♜",Color(0xFFFFC83D),Modifier.weight(1f),compact){onAction("navigate","competitions")}
                    CareerTile("NOTÍCIAS","Acontecimentos do mundo do futebol","GIRO DO FUTEBOL","▤",Color(0xFFFF554E),Modifier.weight(1f),compact){onAction("navigate","news")}
                }
                Column(Modifier.weight(1f).fillMaxHeight(),verticalArrangement=Arrangement.spacedBy(if(compact) 6.dp else 14.dp)) {
                    CareerTile("CLUBES","Diretório e informações dos clubes","UNIVERSO DE CLUBES","⚽",Color(0xFF258AFF),Modifier.weight(1f),compact){onAction("navigate","clubs")}
                    CareerTile("FORÇA / CLASSIFICAÇÃO","Ranking de clubes e, futuramente, seleções","RANKING GLOBAL","★",Color(0xFFE9F0F4),Modifier.weight(1f),compact){onAction("navigate","strength")}
                }
            }
        }
    }
}

@Composable
private fun CareerTile(title:String,subtitle:String,eyebrow:String,glyph:String,accent:Color,modifier:Modifier=Modifier,compact:Boolean=false,onClick:()->Unit) {
    val shape=RoundedCornerShape(if(compact) 12.dp else 17.dp)
    Box(modifier.fillMaxWidth().background(Brush.linearGradient(listOf(Color(0xFF172633),Color(0xFF0C141E),Color(0xFF101A25))),shape).border(1.dp,accent.copy(alpha=.64f),shape).semantics(mergeDescendants=true) { contentDescription=title; role=Role.Button }.clickable(onClick=onClick).padding(if(compact) 8.dp else 17.dp)) {
        Column(Modifier.fillMaxSize(),verticalArrangement=if(compact) Arrangement.SpaceEvenly else Arrangement.SpaceBetween) {
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween,verticalAlignment=Alignment.CenterVertically) {
                Box(Modifier.size(if(compact) 25.dp else 38.dp).background(accent.copy(alpha=.14f),RoundedCornerShape(8.dp)).border(1.dp,accent.copy(alpha=.38f),RoundedCornerShape(8.dp)),contentAlignment=Alignment.Center) {
                    Text(glyph,color=accent,fontSize=if(compact) 14.sp else 20.sp,fontWeight=FontWeight.Bold)
                }
                if(!compact) Text("↗",color=Color(0xFF8294A3),fontSize=17.sp,fontWeight=FontWeight.Bold)
            }
            Column(verticalArrangement=Arrangement.spacedBy(if(compact) 2.dp else 5.dp)) {
                Text(eyebrow,color=accent.copy(alpha=.92f),fontSize=if(compact) 6.sp else 8.sp,fontWeight=FontWeight.Bold,letterSpacing=if(compact) .5.sp else 1.25.sp,maxLines=1)
                Text(title,color=Color(0xFFF4F7FA),fontSize=if(compact) 10.sp else 14.sp,fontWeight=FontWeight.Black,letterSpacing=.15.sp,lineHeight=if(compact) 12.sp else 17.sp,maxLines=2)
                if(!compact) Text(subtitle,color=Color(0xFF9EADBA),fontSize=9.sp,lineHeight=13.sp)
            }
            if(!compact) Box(Modifier.fillMaxWidth().height(3.dp).background(Color(0xFF263542),RoundedCornerShape(3.dp))) {
                Box(Modifier.fillMaxWidth(.28f).height(3.dp).background(accent,RoundedCornerShape(3.dp)))
            }
        }
    }
}
''', encoding="utf-8")

host = presentation / "NativeShellHostView.kt"
host.write_text(r'''package com.futverse.app.presentation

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
    fun onExportSave(id: String)
    fun onExportAllData()
    fun onRestoreSnapshot()
    fun onCreateCareer()
    fun onCareerDashboardAction(action: String, value: String?)
    fun onCareerDashboardMenu()
}

/** Native Compose host for the launcher, save recovery and the first migrated career screen. */
class NativeShellHostView(context: Context, private val actions: NativeShellActions) : FrameLayout(context) {
    private val composeView = ComposeView(context)
    private var screen by mutableStateOf("launcher")
    private var inventory by mutableStateOf<NativeSaveInventoryUiState?>(null)
    private var dashboard by mutableStateOf<CareerDashboardUi?>(null)

    init {
        addView(composeView, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
        composeView.setContent {
            FutverseNativeTheme {
                when (screen) {
                    "career-dashboard" -> {
                        val model = dashboard
                        if (model != null) {
                            NativeCareerDashboardScreen(model, actions::onCareerDashboardAction, actions::onCareerDashboardMenu)
                        } else {
                            NativeLauncherScreen(onPlay = actions::onPlay, onSettings = actions::onSettings, onAbout = actions::onAbout)
                        }
                    }
                    "saves" -> {
                        val state = inventory
                        NativeSaveSelectionScreen(
                            saves = state?.saves.orEmpty(),
                            onOpenSave = actions::onOpenSave,
                            onExportSave = actions::onExportSave,
                            onExportAllData = actions::onExportAllData,
                            onRestoreSnapshot = actions::onRestoreSnapshot,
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
                }
            }
        }
    }

    fun showLauncher() {
        screen = "launcher"
        visibility = VISIBLE
    }

    fun showSaves(state: NativeSaveInventoryUiState) {
        inventory = state
        screen = "saves"
        visibility = VISIBLE
    }

    fun showCareerDashboard(json: String) {
        try {
            dashboard = CareerDashboardUi.fromJson(json)
            screen = "career-dashboard"
            visibility = VISIBLE
        } catch (_: Exception) {
            // Keep the previous screen when a bridge payload is malformed.
        }
    }

    fun handleSystemBack(): Boolean {
        if (visibility != VISIBLE || screen == "launcher") return false
        if (screen == "career-dashboard") {
            actions.onCareerDashboardMenu()
            return true
        }
        showLauncher()
        actions.onBackToLauncher()
        return true
    }
}
''', encoding="utf-8")

# Keep Settings entirely native. The diagnostics destination stays hidden until its
# data contract and Compose screen are implemented; never fall back to legacy navigation.

activity=root/"android/app/src/main/java/com/futverse/app/MainActivity.java"
s=activity.read_text(encoding="utf-8")
if "onJsConfirm(WebView view" not in s:
    if "import android.webkit.JsResult;" not in s:
        s=s.replace("import android.webkit.ConsoleMessage;\n", "import android.webkit.ConsoleMessage;\nimport android.webkit.JsResult;\n")
    confirm='''                @Override
                public boolean onJsConfirm(WebView view, String url, String message, JsResult result) {
                    new AlertDialog.Builder(MainActivity.this)
                        .setMessage(message == null ? "Confirmar ação?" : message)
                        .setPositiveButton("Confirmar", (dialog, which) -> result.confirm())
                        .setNegativeButton("Cancelar", (dialog, which) -> result.cancel())
                        .setOnCancelListener(dialog -> result.cancel())
                        .show();
                    return true;
                }

'''
    confirm_anchor="                @Override\n                public boolean onConsoleMessage(ConsoleMessage message) {"
    if s.count(confirm_anchor)!=1: raise SystemExit("Unknown WebChromeClient confirmation insertion point")
    s=s.replace(confirm_anchor,confirm+confirm_anchor)
if "onCareerDashboardAction(String action" not in s:
    s=s.replace('                @Override public void onCreateCareer() { runLegacyShellAction("createCareer", null); }\n            });','                @Override public void onCreateCareer() { runLegacyShellAction("createCareer", null); }\n                @Override public void onCareerDashboardAction(String action, String value) { runNativeCareerDashboardAction(action, value); }\n                @Override public void onCareerDashboardMenu() { showNativeCareerMenu(); }\n            });')
    anchor='''        @JavascriptInterface
        public String getPendingRestoreSnapshot() { return pendingRestoreContents; }
'''
    bridge='''        @JavascriptInterface
        public void onCareerDashboardSnapshot(String json) {
            if (json == null || json.length() > 100000) return;
            Log.i(TAG, "FUTVERSE_NATIVE_CAREER_DASHBOARD_READY");
            runOnUiThread(() -> {
                if (nativeShell == null || webView == null) return;
                webView.setAlpha(0f);
                nativeShell.showCareerDashboard(json);
            });
        }

'''
    if s.count(anchor)!=1: raise SystemExit("Unknown bridge insertion point")
    s=s.replace(anchor,bridge+anchor)
    anchor='    private void runLegacyShellAction(String action, String id) {\n'
    methods='''    private void runNativeCareerDashboardAction(String action, String value) {
        WebView current=webView;
        if(current==null||!pageReady)return;
        if("simulate-all".equals(action)){
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;api.action('simulate-all',null);return true;})()",result->{
                if("false".equals(result))Toast.makeText(this,"Não foi possível simular a rodada.",Toast.LENGTH_LONG).show();
            });
            return;
        }
        if("simulate-season".equals(action)){
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;api.action('simulate-season',null);return true;})()",result->{
                if("false".equals(result))Toast.makeText(this,"Não foi possível simular a temporada.",Toast.LENGTH_LONG).show();
            });
            return;
        }
        if("navigate".equals(action)&&value!=null){
            if(nativeShell!=null)nativeShell.setVisibility(View.GONE);
            current.setAlpha(1f);
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('navigate',"+org.json.JSONObject.quote(value)+");})()",null);
        }
    }

    private void showNativeCareerMenu() {
        if (nativeShell != null) nativeShell.showLauncher();
    }

'''
    if s.count(anchor)!=1: raise SystemExit("Unknown legacy action insertion point")
    s=s.replace(anchor,methods+anchor)
# The career-sections integration replaces the temporary action methods below with native snapshot routing.\n# No startup visibility branch is injected here; Compose owns presentation from Activity creation.
activity.write_text(s,encoding="utf-8")

# Consume the shared semantic palette rather than defining screen-local brand colors.
dashboard_screen = presentation / "NativeCareerDashboardScreen.kt"
dashboard_source = dashboard_screen.read_text(encoding="utf-8")
dashboard_source = dashboard_source.replace("val bg=Color(0xFF070B12)", "val bg=FutverseDesign.background")
dashboard_source = dashboard_source.replace("val lime=Color(0xFF69E66E)", "val lime=FutverseDesign.accent")
dashboard_source = dashboard_source.replace("Color(0xFF9EADBA)", "FutverseDesign.textSecondary")
dashboard_source = dashboard_source.replace("Color(0xFF55D95F)", "FutverseDesign.accentSecondary")
dashboard_source = dashboard_source.replace("Color(0xFF06110A)", "FutverseDesign.background")
dashboard_screen.write_text(dashboard_source, encoding="utf-8")

print("Native career dashboard patch applied.")
