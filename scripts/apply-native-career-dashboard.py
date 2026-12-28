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
    let lastCompetitionId='';try{lastCompetitionId=localStorage.getItem('futverse:last-selected-competition')||'';}catch(error){}
    const lastCompetition=competitions.find(c=>String(c.id)===String(lastCompetitionId))||null;
    let competitionPreview=[];
    if(lastCompetition&&lastCompetition.type==='league')competitionPreview=standingsFor(lastCompetition).slice(0,6).map((row,index)=>({title:(index+1)+'. '+row.name,detail:String(row.pts||0)+' pts • '+String(row.p||0)+' J'}));
    else if(lastCompetition){
      const result=state.cupResults?.[lastCompetition.id],group=(result?.groups||[]).find(item=>(item.standings||[]).length);
      if(group)competitionPreview=(group.standings||[]).slice(0,6).map((row,index)=>({title:(index+1)+'. '+row.name,detail:String(row.pts||0)+' pts • '+String(row.p||0)+' J'}));
      else competitionPreview=(result?.rounds||[]).slice(-1).flatMap(round=>(round.matches||[]).slice(0,6).map(match=>({title:String(match.a||'')+'  '+String(match.h??'—')+' × '+String(match.v??'—')+'  '+String(match.b||''),detail:String(round.name||'Última fase')})));
    }
    const latestEvent=(world.news||[])[0]||null;
    const latestMatch=(state.history||[]).slice(-1)[0]||null;
    let newsPreview='Acompanhe os acontecimentos da sua carreira';
    if(latestEvent)newsPreview=String(latestEvent.title||latestEvent.type||'Movimentação no mundo do futebol');
    else if(latestMatch){
      const home=String(latestMatch.a||''),away=String(latestMatch.b||''),hs=Number(latestMatch.h),as=Number(latestMatch.v);
      const winner=hs>as?home:(as>hs?away:'');
      newsPreview=winner?winner+' vence '+(winner===home?away:home):home+' e '+away+' empatam';
    }
    return {season:s.season,clubs:globalClubDirectory().length,competitions:s.competitions,matches:s.matches,
      leaguesCompleted:competitions.filter(c=>c.type==='league'&&isLeagueComplete(c)).length,leaguesTotal:competitions.filter(c=>c.type==='league').length,cupsTotal:cups.length,
      cupsActive:cups.filter(c=>state.cupResults[c.id]?.season===state.season&&!state.cupResults[c.id]?.winner&&state.cupResults[c.id]?.rounds?.length).length,
      cupsCompleted:cups.filter(c=>state.cupResults[c.id]?.season===state.season&&state.cupResults[c.id]?.winner).length,
      managers:Object.keys(world.managers||{}).length,players:(world.players||[]).length,transfers:Number(world.totals?.transfers)||0,
      lastCompetitionId:lastCompetition?String(lastCompetition.id):'',lastCompetitionName:lastCompetition?competitionDisplayName(lastCompetition):'Nenhuma competição selecionada',competitionPreview,newsPreview,
      upcoming:upcoming.map(m=>({home:m.a,away:m.b,competition:m.comp.name,round:m.round,group:m.group||''})),
      recent:recent.map(m=>({home:m.a,away:m.b,homeScore:m.h,awayScore:m.v,competition:m.comp,round:m.round}))};
  }
  global.FutverseNativeCareer={snapshot:nativeCareerDashboardSnapshot,action:(action,value)=>{
    if(action==='simulate-all'){doAction('simulate-all');return true;}
    if(action==='simulate-season'){doAction('finish-season');return true;}
    if(['management','calendar','competitions','clubs','strength','news','statistics','save'].includes(value)){navigate(value);return true;}return false;
  }};;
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
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import org.json.JSONArray
import org.json.JSONObject

data class CareerFixtureUi(val title: String, val detail: String)
data class CareerDashboardUi(val season:Int,val clubs:Int,val competitions:Int,val matches:Int,
    val leaguesCompleted:Int,val leaguesTotal:Int,val cupsActive:Int,val managers:Int,val players:Int,val transfers:Int,
    val lastCompetitionId:String,val lastCompetitionName:String,val competitionPreview:List<CareerFixtureUi>,val newsPreview:String,
    val upcoming:List<CareerFixtureUi>,val recent:List<CareerFixtureUi>) {
    companion object {
        fun fromJson(raw:String):CareerDashboardUi {
            val o=JSONObject(raw)
            fun list(key:String,recent:Boolean):List<CareerFixtureUi> {
                val a=o.optJSONArray(key)?:JSONArray()
                return (0 until a.length()).map{i->a.getJSONObject(i).let{x->
                    if(recent) CareerFixtureUi("${x.optString("home")}  ${x.optString("homeScore","—")} × ${x.optString("awayScore","—")}  ${x.optString("away")}",x.optString("competition"))
                    else CareerFixtureUi("${x.optString("home")}  ×  ${x.optString("away")}","${x.optString("competition")} • Rodada ${x.optInt("round")}" + if(x.optString("group").isBlank()) "" else " • ${x.optString("group")}")
                }}
            }
            val table=o.optJSONArray("competitionPreview")?:JSONArray()
            val preview=(0 until table.length()).map{i->table.getJSONObject(i).let{x->CareerFixtureUi(x.optString("title"),x.optString("detail"))}}
            return CareerDashboardUi(o.optInt("season",2027),o.optInt("clubs"),o.optInt("competitions"),o.optInt("matches"),
                o.optInt("leaguesCompleted"),o.optInt("leaguesTotal"),o.optInt("cupsActive"),o.optInt("managers"),o.optInt("players"),o.optInt("transfers"),
                o.optString("lastCompetitionId"),o.optString("lastCompetitionName","Nenhuma competição selecionada"),preview,o.optString("newsPreview","Acompanhe os acontecimentos da sua carreira"),list("upcoming",false),list("recent",true))
        }
    }
}

@Composable
fun NativeCareerDashboardScreen(data:CareerDashboardUi,onAction:(String,String?)->Unit,onMenu:()->Unit) {
    val lime=Color(0xFF25C45A)
    Column(Modifier.fillMaxSize().onGloballyPositioned { coordinates -> android.util.Log.i("FUTVERSE_NAV", "FUTVERSE_DASHBOARD_COMPOSED width=" + coordinates.size.width + " height=" + coordinates.size.height) }.background(Brush.verticalGradient(listOf(Color(0xFF101D28),Color(0xFF071018),Color(0xFF05090E)))).padding(horizontal=20.dp,vertical=12.dp)) {
        Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.SpaceBetween) {
            Column(verticalArrangement=Arrangement.spacedBy(2.dp)) {
                Text("FUTVERSE  /  CARREIRA",color=lime,fontSize=10.sp,fontWeight=FontWeight.Bold,letterSpacing=2.sp)
                Text("Central da carreira",color=Color.White,fontSize=24.sp,fontWeight=FontWeight.Black)
                Text("TEMPORADA " + data.season + " • " + data.clubs + " CLUBES • " + data.competitions + " COMPETIÇÕES",color=Color(0xFF9EADBA),fontSize=9.sp,fontWeight=FontWeight.SemiBold)
            }
            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(9.dp)) {
                OutlinedButton(onClick=onMenu,colors=ButtonDefaults.outlinedButtonColors(contentColor=Color(0xFFDCE7EC)),border=androidx.compose.foundation.BorderStroke(1.dp,Color(0xFF334452)),shape=RoundedCornerShape(11.dp),contentPadding=PaddingValues(horizontal=15.dp,vertical=9.dp)){Text("‹  MENU",fontSize=10.sp,fontWeight=FontWeight.Bold)}
                Button(onClick={onAction("simulate-all",null)},colors=ButtonDefaults.buttonColors(containerColor=lime,contentColor=Color(0xFF06110A)),shape=RoundedCornerShape(12.dp),contentPadding=PaddingValues(horizontal=22.dp,vertical=12.dp)){Text("▶  CONTINUAR / AVANÇAR",fontSize=12.sp,fontWeight=FontWeight.Black)}
            }
        }
        Spacer(Modifier.height(12.dp))
        Column(Modifier.fillMaxWidth().weight(1f),verticalArrangement=Arrangement.spacedBy(10.dp)) {
            Row(Modifier.fillMaxWidth().weight(.9f),horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                CareerTile("GESTÃO DE TEMPORADA","Decisões e visão geral da temporada","PAINEL DA TEMPORADA","⚙",lime,Modifier.weight(.95f),compact=true){onAction("navigate","management")}
                CareerTile("CALENDÁRIO","Agenda e próximos compromissos","PRÓXIMOS COMPROMISSOS","▦",lime,Modifier.weight(1.05f),compact=true){onAction("navigate","calendar")}
            }
            Row(Modifier.fillMaxWidth().weight(2.2f),horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                Box(Modifier.weight(.95f).fillMaxHeight()){CareerCompetitionPanel(data,lime,{onAction("open-detail","competitions|"+data.lastCompetitionId)},{onAction("navigate","competitions")})}
                CareerTile("NOTÍCIAS",data.newsPreview,"GIRO DO FUTEBOL","▤",lime,Modifier.weight(1.05f)){onAction("navigate","news")}
            }
            Row(Modifier.fillMaxWidth().weight(.9f),horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                CareerTile("ESTATÍSTICAS","Dados de partidas e jogadores da carreira","DADOS DA CARREIRA","▥",lime,Modifier.weight(.95f),compact=true){onAction("navigate","statistics")}
                CareerTile("CLASSIFICAÇÃO DE CLUBES","Ranking esportivo dos "+data.clubs+" clubes cadastrados","RANKING GLOBAL","★",lime,Modifier.weight(1.05f),compact=true){onAction("navigate","strength")}
            }
        }
    }
}

@Composable
private fun CareerCompetitionPanel(data:CareerDashboardUi,lime:Color,onOpenLast:()->Unit,onAll:()->Unit) {
    var expanded by remember { mutableStateOf(false) }
    val shape=RoundedCornerShape(17.dp)
    Box(Modifier.fillMaxSize()) {
        Column(Modifier.fillMaxSize().background(Brush.linearGradient(listOf(Color(0xFF172633),Color(0xFF0C141E),Color(0xFF101A25))),shape).border(1.dp,Color(0xFF47734A),shape).clickable{expanded=true}.padding(15.dp),verticalArrangement=Arrangement.spacedBy(7.dp)) {
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.SpaceBetween) {
                Column {Text("COMPETIÇÕES",color=Color.White,fontSize=13.sp,fontWeight=FontWeight.Black);Text("ÚLTIMA CLASSIFICAÇÃO",color=lime,fontSize=8.sp,fontWeight=FontWeight.Bold)}
                Text("⋮",Modifier.clickable{expanded=true}.padding(horizontal=8.dp),color=Color.White,fontSize=22.sp)
            }
            Text(data.lastCompetitionName,color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Bold,maxLines=1)
            if(data.competitionPreview.isEmpty()) Box(Modifier.fillMaxWidth().weight(1f),contentAlignment=Alignment.Center){Text("Selecione uma competição para fixar sua classificação aqui.",color=Color(0xFF9EADBA),fontSize=10.sp)}
            else data.competitionPreview.take(6).forEach{row->Row(Modifier.fillMaxWidth().background(Color(0xFF0B151E),RoundedCornerShape(7.dp)).padding(horizontal=9.dp,vertical=7.dp),verticalAlignment=Alignment.CenterVertically){Text(row.title,color=Color(0xFFF1F5F8),fontSize=10.sp,fontWeight=FontWeight.SemiBold,maxLines=1,modifier=Modifier.weight(1f));Text(row.detail,color=lime,fontSize=8.sp,fontWeight=FontWeight.Bold,maxLines=1)}}
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){Text("TOQUE PARA VER OPÇÕES",color=Color(0xFF8294A3),fontSize=8.sp,fontWeight=FontWeight.Bold);Text("ABRIR →",color=lime,fontSize=9.sp,fontWeight=FontWeight.Black)}
        }
        DropdownMenu(expanded=expanded,onDismissRequest={expanded=false},modifier=Modifier.align(Alignment.TopStart)){
            DropdownMenuItem(text={Text("Abrir última classificação")},enabled=data.lastCompetitionId.isNotBlank(),onClick={expanded=false;onOpenLast()})
            DropdownMenuItem(text={Text("Todas as competições")},onClick={expanded=false;onAll()})
        }
    }
}

@Composable
private fun CareerTile(title:String,subtitle:String,eyebrow:String,glyph:String,accent:Color,modifier:Modifier=Modifier,compact:Boolean=false,onClick:()->Unit) {
    val shape=RoundedCornerShape(17.dp)
    Box(modifier.fillMaxWidth().background(Brush.linearGradient(listOf(Color(0xFF172633),Color(0xFF0C141E),Color(0xFF101A25))),shape).border(1.dp,Color(0xFF31563A),shape).clickable(onClick=onClick).padding(if(compact) 10.dp else 17.dp)) {
        if(compact) {
            Row(Modifier.fillMaxSize(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                Box(Modifier.size(34.dp).background(accent.copy(alpha=.14f),RoundedCornerShape(10.dp)).border(1.dp,accent.copy(alpha=.38f),RoundedCornerShape(10.dp)),contentAlignment=Alignment.Center) {
                    Text(glyph,color=accent,fontSize=18.sp,fontWeight=FontWeight.Bold)
                }
                Text(title,color=Color(0xFFF4F7FA),fontSize=11.sp,fontWeight=FontWeight.Black,letterSpacing=.15.sp,lineHeight=13.sp,maxLines=2,modifier=Modifier.weight(1f))
                Text("↗",color=Color(0xFF8294A3),fontSize=15.sp,fontWeight=FontWeight.Bold)
            }
        } else {
            Column(Modifier.fillMaxSize(),verticalArrangement=Arrangement.SpaceBetween) {
                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween,verticalAlignment=Alignment.Top) {
                    Box(Modifier.size(38.dp).background(accent.copy(alpha=.14f),RoundedCornerShape(11.dp)).border(1.dp,accent.copy(alpha=.38f),RoundedCornerShape(11.dp)),contentAlignment=Alignment.Center) {
                        Text(glyph,color=accent,fontSize=20.sp,fontWeight=FontWeight.Bold)
                    }
                    Text("↗",color=Color(0xFF8294A3),fontSize=17.sp,fontWeight=FontWeight.Bold)
                }
                Column(verticalArrangement=Arrangement.spacedBy(5.dp)) {
                    Text(eyebrow,color=accent.copy(alpha=.92f),fontSize=8.sp,fontWeight=FontWeight.Bold,letterSpacing=1.25.sp)
                    Text(title,color=Color(0xFFF4F7FA),fontSize=14.sp,fontWeight=FontWeight.Black,letterSpacing=.25.sp,lineHeight=17.sp,maxLines=2)
                    Text(subtitle,color=Color(0xFF9EADBA),fontSize=9.sp,lineHeight=13.sp,maxLines=2)
                }
                Box(Modifier.fillMaxWidth().height(3.dp).background(Color(0xFF263542),RoundedCornerShape(3.dp))) {
                    Box(Modifier.fillMaxWidth(.28f).height(3.dp).background(accent,RoundedCornerShape(3.dp)))
                }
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
            val parsed = CareerDashboardUi.fromJson(json)
            android.util.Log.i("FUTVERSE_NAV", "FUTVERSE_DASHBOARD_JSON_PARSED season=" + parsed.season + " clubs=" + parsed.clubs + " competitions=" + parsed.competitions)
            dashboard = parsed
            screen = "career-dashboard"
            visibility = VISIBLE
            bringToFront()
            requestLayout()
            invalidate()
            composeView.post {
                composeView.requestLayout()
                composeView.invalidate()
                android.util.Log.i("FUTVERSE_NAV", "FUTVERSE_DASHBOARD_COMPOSE_POSTED width=" + composeView.width + " height=" + composeView.height)
            }
        } catch (error: Exception) {
            android.util.Log.e("FUTVERSE_NAV", "FUTVERSE_DASHBOARD_PARSE_FAILED", error)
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
legacy_back = """    @Override
    public void onBackPressed() {
        if (nativeShell != null && nativeShell.handleSystemBack()) return;
        if (webView != null && webView.canGoBack()) webView.goBack();
        else super.onBackPressed();
    }"""
if legacy_back in s:
    s = s.replace(legacy_back, "", 1)
elif "FUTVERSE_ON_BACK_DISPATCHER_REGISTERED" not in s:
    raise SystemExit("Unrecognized legacy Android Back handler; refusing to patch.")

if "FUTVERSE_ON_BACK_DISPATCHER_REGISTERED" not in s:
    if "import androidx.activity.OnBackPressedCallback;" not in s:
        if "import androidx.activity.ComponentActivity;" not in s:
            raise SystemExit("ComponentActivity import not found for modern Back dispatcher")
        s = s.replace("import androidx.activity.ComponentActivity;\n",
                      "import androidx.activity.ComponentActivity;\nimport androidx.activity.OnBackPressedCallback;\n", 1)
    back_anchor = "            nativeShell.setVisibility(View.GONE);"
    back_callback = """            getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
                @Override public void handleOnBackPressed() {
                    if (nativeShell != null && nativeShell.handleSystemBack()) {
                        android.util.Log.i("FUTVERSE_NAV", "FUTVERSE_CAREER_MENU_RETURNED_TO_LAUNCHER");
                        return;
                    }
                    setEnabled(false);
                    getOnBackPressedDispatcher().onBackPressed();
                    setEnabled(true);
                }
            });
            android.util.Log.i("FUTVERSE_NAV", "FUTVERSE_ON_BACK_DISPATCHER_REGISTERED");
"""
    if s.count(back_anchor) != 1:
        raise SystemExit("Native shell visibility anchor not unique for Back dispatcher")
    s = s.replace(back_anchor, back_callback + back_anchor, 1)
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
                android.util.Log.i("FUTVERSE_NAV", "FUTVERSE_CAREER_DASHBOARD_READY bytes=" + json.length());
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
        if("open-last-competition".equals(action)&&value!=null&&!value.isEmpty()){
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('open-detail','competitions',"+org.json.JSONObject.quote(value)+");})()",null);
            return;
        }
        if("navigate".equals(action)&&value!=null){
            if(nativeShell!=null)nativeShell.setVisibility(View.GONE);
            current.setAlpha(1f);
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('navigate',"+org.json.JSONObject.quote(value)+");})()",null);
        }
    }

    private void showNativeCareerMenu() {
        if(nativeShell==null)return;
        WebView current=webView;
        if(current!=null)current.setAlpha(0f);
        nativeShell.setVisibility(View.VISIBLE);
        nativeShell.showLauncher();
        nativeShell.bringToFront();
        android.util.Log.i("FUTVERSE_NAV","FUTVERSE_CAREER_MENU_RETURNED_TO_LAUNCHER");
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
