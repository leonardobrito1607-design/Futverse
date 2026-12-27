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
        text = text[:end] + "\n    if(document.body.classList.contains('career-active')&&currentView==='home'&&global.FutverseAndroid?.onCareerDashboardSnapshot){try{global.FutverseAndroid.onCareerDashboardSnapshot(JSON.stringify(nativeCareerDashboardSnapshot()));}catch(error){console.warn('Native dashboard sync deferred.',error);}}" + text[end:]
    path.write_text(text, encoding="utf-8")

base = root / "android/app/src/main/java/com/futverse/app"
presentation = base / "presentation"
presentation.mkdir(parents=True, exist_ok=True)
(presentation / "NativeCareerDashboardScreen.kt").write_text(r'''package com.futverse.app.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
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
                return (0 until a.length()).map { i -> a.getJSONObject(i).let { x ->
                    if(recent) CareerFixtureUi("${x.optString("home")}  ${x.optString("homeScore","—")} × ${x.optString("awayScore","—")}  ${x.optString("away")}",x.optString("competition"))
                    else CareerFixtureUi("${x.optString("home")}  ×  ${x.optString("away")}","${x.optString("competition")} • Rodada ${x.optInt("round")}" + if(x.optString("group").isBlank()) "" else " • ${x.optString("group")}")
                } }
            }
            return CareerDashboardUi(o.optInt("season",2027),o.optInt("clubs"),o.optInt("competitions"),o.optInt("matches"),
                o.optInt("leaguesCompleted"),o.optInt("leaguesTotal"),o.optInt("cupsActive"),o.optInt("managers"),o.optInt("players"),o.optInt("transfers"),
                list("upcoming",false),list("recent",true))
        }
    }
}

@Composable
fun NativeCareerDashboardScreen(data:CareerDashboardUi,onAction:(String,String?)->Unit,onMenu:()->Unit) {
    val bg=Color(0xFF06110D);val panel=Color(0xFF10251B);val lime=Color(0xFFC8F36A)
    Column(Modifier.fillMaxSize().background(bg).padding(horizontal=26.dp,vertical=16.dp)) {
        Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.SpaceBetween) {
            Column { Text("FUTVERSE  /  CENTRAL DA TEMPORADA",color=lime,fontSize=10.sp,fontWeight=FontWeight.Bold,letterSpacing=1.4.sp);Text("Visão geral",color=Color.White,fontSize=26.sp,fontWeight=FontWeight.Black) }
            Row(verticalAlignment=Alignment.CenterVertically) { Text("TEMPORADA ${data.season}",color=lime,fontWeight=FontWeight.Bold,modifier=Modifier.padding(end=12.dp));OutlinedButton(onClick=onMenu){Text("MENU")} }
        }
        Spacer(Modifier.height(9.dp))
        LazyRow(horizontalArrangement=Arrangement.spacedBy(7.dp),contentPadding=PaddingValues(end=8.dp)) {
            items(listOf("Notícias" to "news","Competições" to "competitions","Calendário" to "calendar","Clubes" to "clubs","Força" to "strength","Saves" to "save")) { tab ->
                Surface(color=Color(0xFF10251B),shape=RoundedCornerShape(9.dp),modifier=Modifier.clickable { onAction("navigate",tab.second) }) {
                    Text(tab.first,color=Color.White,fontSize=10.sp,fontWeight=FontWeight.Bold,modifier=Modifier.padding(horizontal=15.dp,vertical=11.dp))
                }
            }
        }
        Spacer(Modifier.height(9.dp))
        Row(Modifier.fillMaxWidth().background(panel,RoundedCornerShape(14.dp)).padding(14.dp),verticalAlignment=Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) { Text("O MUNDO DO FUTEBOL EM UMA SÓ CARREIRA",color=Color.White,fontWeight=FontWeight.ExtraBold,fontSize=16.sp);Text("Acompanhe competições, calendário e evolução do universo simulado.",color=Color(0xFF9BB1A1),fontSize=11.sp) }
            Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                Button(onClick={onAction("simulate-all",null)}){Text("▶  PRÓXIMA RODADA")}
                OutlinedButton(onClick={onAction("simulate-season",null)}){Text("⏩  SIMULAR 1 TEMPORADA")}
            }
        }
        Spacer(Modifier.height(10.dp))
        Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
            Metric("CLUBES",data.clubs,Modifier.weight(1f));Metric("COMPETIÇÕES",data.competitions,Modifier.weight(1f));Metric("PARTIDAS",data.matches,Modifier.weight(1f));Metric("LIGAS", "${data.leaguesCompleted}/${data.leaguesTotal}",Modifier.weight(1f));Metric("COPAS ATIVAS",data.cupsActive,Modifier.weight(1f))
        }
        Spacer(Modifier.height(10.dp))
        Row(Modifier.weight(1f),horizontalArrangement=Arrangement.spacedBy(10.dp)) {
            Column(Modifier.weight(1.4f).fillMaxHeight()) {
                Panel("PRÓXIMOS COMPROMISSOS",Modifier.weight(1f)){FixtureList(data.upcoming,"Não há jogos pendentes.")}
                Spacer(Modifier.height(9.dp))
                Panel("ÚLTIMAS PARTIDAS",Modifier.weight(1f)){FixtureList(data.recent,"Ainda não há resultados. Simule a próxima rodada para iniciar a temporada.")}
            }
            Column(Modifier.weight(.85f).fillMaxHeight(),verticalArrangement=Arrangement.spacedBy(9.dp)) {
                Panel("MUNDO VIVO",Modifier.weight(1f)){Info("Treinadores",data.managers);Info("Jogadores ativos",data.players);Info("Transferências",data.transfers)}
                Panel("ACESSO RÁPIDO",Modifier.weight(1f)){
                    listOf("Competições" to "competitions","Calendário" to "calendar","Clubes" to "clubs","Força e evolução" to "strength","Notícias" to "news","Temporada e saves" to "save").forEach{(label,key)->
                        TextButton(onClick={onAction("navigate",key)},modifier=Modifier.fillMaxWidth()){Text(label,color=Color.White,modifier=Modifier.weight(1f));Text("→",color=lime)}
                    }
                }
            }
        }
    }
}
@Composable private fun Metric(label:String,value:Int,modifier:Modifier=Modifier)=Metric(label,value.toString(),modifier)
@Composable private fun Metric(label:String,value:String,modifier:Modifier=Modifier){
    Column(modifier.background(Color(0xFF10251B),RoundedCornerShape(10.dp)).padding(10.dp)){Text(label,color=Color(0xFF9BB1A1),fontSize=8.sp,fontWeight=FontWeight.Bold);Text(value,color=Color(0xFFC8F36A),fontSize=21.sp,fontWeight=FontWeight.Black)}
}
@Composable private fun Panel(title:String,modifier:Modifier=Modifier,content:@Composable ColumnScope.()->Unit){
    Column(modifier.fillMaxWidth().background(Color(0xFF10251B),RoundedCornerShape(12.dp)).border(1.dp,Color(0xFF294735),RoundedCornerShape(12.dp)).padding(11.dp)){Text(title,color=Color(0xFFC8F36A),fontSize=9.sp,fontWeight=FontWeight.ExtraBold,letterSpacing=1.sp);Spacer(Modifier.height(7.dp));content()}
}
@Composable private fun FixtureList(rows:List<CareerFixtureUi>,empty:String){
    if(rows.isEmpty()) Text(empty,color=Color(0xFF9BB1A1),fontSize=11.sp)
    else LazyColumn(verticalArrangement=Arrangement.spacedBy(5.dp)){items(rows){row->Column(Modifier.fillMaxWidth().background(Color(0xFF0A1A12),RoundedCornerShape(7.dp)).padding(7.dp)){Text(row.title,color=Color.White,fontSize=10.sp,fontWeight=FontWeight.Bold);Text(row.detail,color=Color(0xFF9BB1A1),fontSize=8.sp)}}}
}
@Composable private fun Info(label:String,value:Int){Row(Modifier.fillMaxWidth().padding(vertical=4.dp),horizontalArrangement=Arrangement.SpaceBetween){Text(label,color=Color(0xFF9BB1A1),fontSize=11.sp);Text(value.toString(),color=Color.White,fontWeight=FontWeight.Bold)}}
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

# Preserve the native Settings -> Integridade route after replacing the host shell.
h = host.read_text(encoding="utf-8")
h = h.replace(
    '"settings" -> NativeSettingsScreen(onBack = ::showLauncher)',
    '"settings" -> NativeSettingsScreen(onBack = ::showLauncher, onIntegrity = { actions.onCareerDashboardAction("navigate", "integrity") })'
)
host.write_text(h, encoding="utf-8")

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
            runOnUiThread(() -> {
                if (nativeShell == null || webView == null || !pageReady) return;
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
        WebView current=webView;
        if(current==null||!pageReady)return;
        if(nativeShell!=null)nativeShell.showLauncher();
        current.setAlpha(1f);
        current.evaluateJavascript("(function(){var b=document.querySelector('[data-fv=\\\"menu\\\"]');if(b)b.click();})()",null);
    }

'''
    if s.count(anchor)!=1: raise SystemExit("Unknown legacy action insertion point")
    s=s.replace(anchor,methods+anchor)
boot_anchor = 'else { nativeShell.setVisibility(View.GONE); view.setAlpha(1f); }'
boot_replacement = 'else { nativeShell.setVisibility(View.GONE); view.setAlpha(1f); view.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(api&&document.body.classList.contains(\\"career-active\\"))window.FutverseAndroid.onCareerDashboardSnapshot(JSON.stringify(api.snapshot()));})()", null); }'
if "api.snapshot()" not in s:
    if s.count(boot_anchor) != 1: raise SystemExit("Unknown JavaScript-ready career branch")
    s = s.replace(boot_anchor, boot_replacement)
activity.write_text(s,encoding="utf-8")
print("Native career dashboard patch applied.")
