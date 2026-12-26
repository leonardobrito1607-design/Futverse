#!/usr/bin/env python3
"""Migrate the main career sections to Compose while keeping the simulator as source of truth."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
api = r"""
  function nativeCareerSectionSnapshot(route, query=''){
    const q=normalizeName(String(query||''));
    const titleMap={competitions:'Competições',calendar:'Calendário',clubs:'Diretório de clubes',strength:'Força e evolução'};
    const subtitleMap={
      competitions:'Ligas, copas e torneios do banco de dados da carreira.',
      calendar:'Próximos compromissos dos calendários das ligas.',
      clubs:'Clubes oficiais e suas competições cadastradas.',
      strength:'Ranking esportivo calculado pelo motor atual de força dos elencos.'
    };
    let items=[],total=0;
    if(route==='competitions'){
      const rows=competitions.map(c=>{const p=progressFor(c);return {
        id:c.id,title:competitionDisplayName(c),subtitle:c.region+' • '+(c.type==='league'?'Liga':'Copa'),
        tag:c.teams.length+' clubes',detail:p.label
      };}).filter(x=>!q||normalizeName(x.title+' '+x.subtitle).includes(q));
      total=rows.length;items=rows.slice(0,160);
    }else if(route==='calendar'){
      const rows=nextFixturesPreview(120).map(m=>({
        id:[m.comp.id,m.round,m.a,m.b].join('|'),title:m.a+'  ×  '+m.b,
        subtitle:m.comp.name,tag:'Rodada '+m.round,detail:m.group||'Calendário da liga'
      })).filter(x=>!q||normalizeName(x.title+' '+x.subtitle+' '+x.detail).includes(q));
      total=rows.length;items=rows.slice(0,120);
    }else if(route==='clubs'){
      const rows=globalClubDirectory().filter(item=>!q||normalizeName(item.name+' '+item.country+' '+item.primaryLeague).includes(q));
      total=rows.length;items=rows.slice(0,120).map(item=>({
        id:item.name,title:item.name,subtitle:item.country+' • '+item.primaryLeague,
        tag:item.competitions.length+' competições',detail:item.profile?'Perfil esportivo registrado':'Perfil esportivo pendente'
      }));
    }else if(route==='strength'){
      const rows=globalClubDirectory().map(item=>{
        const score=clubDisplayStrength(item.name,item.profile);
        const half=Math.max(.5,Math.min(5,Math.round((.5+((score-39)/60)*4.5)*2)/2));
        const full=Math.floor(half),hasHalf=half-full>=.5;
        const stars='★'.repeat(full)+(hasHalf?'⯨':'')+'☆'.repeat(5-full-(hasHalf?1:0));
        return {id:item.name,title:item.name,subtitle:item.country+' • '+item.primaryLeague,tag:stars,detail:strengthBand(score),score};
      }).filter(x=>!q||normalizeName(x.title+' '+x.subtitle).includes(q))
        .sort((a,b)=>b.score-a.score||a.title.localeCompare(b.title,'pt-BR'));
      total=rows.length;items=rows.slice(0,120);
    }else{
      return {route:'',title:'Seção indisponível',subtitle:'Esta área ainda não foi migrada para a interface nativa.',season:state.season,total:0,items:[]};
    }
    return {route,title:titleMap[route],subtitle:subtitleMap[route],season:state.season,total,items};
  }
"""
for rel in ("pwa/index.html", "android/app/src/main/assets/index.html"):
    path = root / rel
    source = path.read_text(encoding="utf-8")
    if "function nativeCareerSectionSnapshot(route" not in source:
        anchor = "  function render(){\n    if(!appRoot)return;"
        if source.count(anchor) != 1:
            raise SystemExit(f"Unknown render anchor in {rel}")
        source = source.replace(anchor, api + anchor)
    old = "    if(action==='navigate'&&value==='home'){navigate('home');return true;}\n    if(['calendar','competitions','clubs','strength','save'].includes(value)){navigate(value);return true;}return false;"
    new = """    if(['calendar','competitions','clubs','strength','save'].includes(value)){
      navigate(value);
      if(value!=='save'&&global.FutverseAndroid?.onCareerSectionSnapshot){
        try{global.FutverseAndroid.onCareerSectionSnapshot(value,JSON.stringify(nativeCareerSectionSnapshot(value)));}catch(error){console.warn('Native section sync deferred.',error);}
      }
      return true;
    }
    if(action==='search-section'&&['clubs','competitions','strength','calendar'].includes(currentView)){
      if(global.FutverseAndroid?.onCareerSectionSnapshot){
        try{global.FutverseAndroid.onCareerSectionSnapshot(currentView,JSON.stringify(nativeCareerSectionSnapshot(currentView,value)));}catch(error){console.warn('Native section search deferred.',error);}
      }
      return true;
    }
    return false;"""
    if new not in source:
        if source.count(old) != 1:
            raise SystemExit(f"Unknown native career action mapping in {rel}")
        source = source.replace(old, new)
    path.write_text(source, encoding="utf-8")

base = root / "android/app/src/main/java/com/futverse/app"
presentation = base / "presentation"
screen = presentation / "NativeCareerSectionScreen.kt"
screen.write_text(r'''package com.futverse.app.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import org.json.JSONArray
import org.json.JSONObject

data class CareerSectionRowUi(val id:String,val title:String,val subtitle:String,val tag:String,val detail:String)
data class CareerSectionUi(val route:String,val title:String,val subtitle:String,val season:Int,val total:Int,val items:List<CareerSectionRowUi>) {
    companion object {
        fun fromJson(route:String,raw:String):CareerSectionUi {
            val json=JSONObject(raw)
            val rows=json.optJSONArray("items")?:JSONArray()
            val items=(0 until rows.length()).mapNotNull { index ->
                val item=rows.optJSONObject(index)?:return@mapNotNull null
                CareerSectionRowUi(item.optString("id"),item.optString("title"),item.optString("subtitle"),item.optString("tag"),item.optString("detail"))
            }
            return CareerSectionUi(route,json.optString("title","Carreira"),json.optString("subtitle"),json.optInt("season",2027),json.optInt("total",items.size),items)
        }
    }
}

@Composable
fun NativeCareerSectionScreen(data:CareerSectionUi,onBack:()->Unit,onSearch:(String)->Unit) {
    val bg=Color(0xFF06110D)
    val panel=Color(0xFF10251B)
    val lime=Color(0xFFC8F36A)
    var query by remember(data.route) { mutableStateOf("") }
    Column(Modifier.fillMaxSize().background(bg).padding(horizontal=24.dp,vertical=14.dp)) {
        Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.SpaceBetween) {
            Column(Modifier.weight(1f)) {
                Text("FUTVERSE  /  CARREIRA",color=lime,fontSize=10.sp,fontWeight=FontWeight.Bold,letterSpacing=1.3.sp)
                Text(data.title,color=Color.White,fontSize=25.sp,fontWeight=FontWeight.Black)
                Text(data.subtitle,color=Color(0xFF9BB1A1),fontSize=10.sp)
            }
            Column(horizontalAlignment=Alignment.End) {
                Text("TEMPORADA \${data.season}",color=lime,fontWeight=FontWeight.Bold,fontSize=11.sp)
                TextButton(onClick=onBack){Text("← VISÃO GERAL",color=Color.White)}
            }
        }
        Spacer(Modifier.height(10.dp))
        Row(Modifier.fillMaxWidth().background(panel,RoundedCornerShape(10.dp)).padding(10.dp),verticalAlignment=Alignment.CenterVertically) {
            Text("\${data.total} registros disponíveis",color=Color.White,fontWeight=FontWeight.Bold,fontSize=12.sp,modifier=Modifier.weight(1f))
            Text("\${data.items.size} exibidos",color=Color(0xFF9BB1A1),fontSize=10.sp)
        }
        if(data.route!="calendar") {
            Spacer(Modifier.height(8.dp))
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
                OutlinedTextField(value=query,onValueChange={query=it},modifier=Modifier.weight(1f),singleLine=true,
                    label={Text(if(data.route=="clubs") "Buscar clube, país ou liga" else "Buscar nesta seção")},
                    colors=OutlinedTextFieldDefaults.colors(focusedTextColor=Color.White,unfocusedTextColor=Color.White,
                        focusedBorderColor=lime,unfocusedBorderColor=Color(0xFF45614F),focusedLabelColor=lime,unfocusedLabelColor=Color(0xFF9BB1A1)))
                Spacer(Modifier.width(8.dp))
                Button(onClick={onSearch(query)}){Text("BUSCAR")}
            }
        }
        Spacer(Modifier.height(8.dp))
        if(data.items.isEmpty()) {
            Box(Modifier.fillMaxSize(),contentAlignment=Alignment.Center) {
                Text("Nenhum registro encontrado para esta busca.",color=Color(0xFF9BB1A1))
            }
        } else {
            LazyColumn(Modifier.fillMaxSize(),verticalArrangement=Arrangement.spacedBy(6.dp),contentPadding=PaddingValues(bottom=12.dp)) {
                items(data.items,key={it.id}) { row ->
                    Row(Modifier.fillMaxWidth().background(panel,RoundedCornerShape(9.dp)).border(1.dp,Color(0xFF294735),RoundedCornerShape(9.dp)).padding(horizontal=12.dp,vertical=9.dp),verticalAlignment=Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text(row.title,color=Color.White,fontWeight=FontWeight.Bold,fontSize=12.sp)
                            Text(row.subtitle,color=Color(0xFF9BB1A1),fontSize=9.sp)
                            if(row.detail.isNotBlank()) Text(row.detail,color=Color(0xFF779486),fontSize=9.sp)
                        }
                        if(row.tag.isNotBlank()) Text(row.tag,color=lime,fontWeight=FontWeight.Bold,fontSize=11.sp)
                    }
                }
            }
        }
    }
}
''', encoding="utf-8")

host = presentation / "NativeShellHostView.kt"
h = host.read_text(encoding="utf-8")
if "private var careerSection" not in h:
    anchor = "    private var dashboard by mutableStateOf<CareerDashboardUi?>(null)\n"
    if h.count(anchor) != 1: raise SystemExit("Unknown native host dashboard state")
    h = h.replace(anchor, anchor + "    private var careerSection by mutableStateOf<CareerSectionUi?>(null)\n")
if '"career-section" ->' not in h:
    anchor = '                    "saves" -> {\n'
    branch = '''                    "career-section" -> {
                        val section = careerSection
                        if (section != null) NativeCareerSectionScreen(section, actions::onCareerDashboardMenu) { query ->
                            actions.onCareerDashboardAction("search-section", query)
                        }
                    }
'''
    if h.count(anchor) != 1: raise SystemExit("Unknown native host section insertion point")
    h = h.replace(anchor, branch + anchor)
if "fun showCareerSection(route: String, json: String)" not in h:
    anchor = "    fun showCareerDashboard(json: String) {\n"
    method = '''    fun showCareerSection(route: String, json: String) {
        if (route !in setOf("competitions", "calendar", "clubs", "strength")) return
        try {
            careerSection = CareerSectionUi.fromJson(route, json)
            screen = "career-section"
            visibility = VISIBLE
        } catch (_: Exception) {
            // Preserve the current native screen when a section payload is malformed.
        }
    }

'''
    if h.count(anchor) != 1: raise SystemExit("Unknown native host dashboard method")
    h = h.replace(anchor, method + anchor)
if 'if (screen == "career-section")' not in h:
    old = '''        if (screen == "career-dashboard") {
            actions.onCareerDashboardMenu()
            return true
        }
'''
    new = old + '''        if (screen == "career-section") {
            actions.onCareerDashboardMenu()
            return true
        }
'''
    if h.count(old) != 1: raise SystemExit("Unknown native host back handler")
    h = h.replace(old, new)
host.write_text(h, encoding="utf-8")

activity = root / "android/app/src/main/java/com/futverse/app/MainActivity.java"
a = activity.read_text(encoding="utf-8")
if "onCareerSectionSnapshot(String route" not in a:
    anchor = '''        @JavascriptInterface
        public String getPendingRestoreSnapshot() { return pendingRestoreContents; }
'''
    bridge = '''        @JavascriptInterface
        public void onCareerSectionSnapshot(String route, String json) {
            if (route == null || json == null || json.length() > 250000) return;
            if (!("competitions".equals(route) || "calendar".equals(route) || "clubs".equals(route) || "strength".equals(route))) return;
            runOnUiThread(() -> {
                if (nativeShell == null || webView == null || !pageReady) return;
                webView.setAlpha(0f);
                nativeShell.showCareerSection(route, json);
            });
        }

'''
    if a.count(anchor) != 1: raise SystemExit("Unknown JavaScript bridge insertion point")
    a = a.replace(anchor, bridge + anchor)

start = a.find("    private void runNativeCareerDashboardAction(")
end = a.find("    private void showNativeCareerMenu()", start)
if start < 0 or end < 0: raise SystemExit("Unknown native career action methods")
replacement = '''    private void runNativeCareerDashboardAction(String action, String value) {
        WebView current = webView;
        if (current == null || !pageReady) return;
        if ("simulate-all".equals(action)) {
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;api.action('simulate-all',null);return true;})()", result -> {
                if ("false".equals(result)) Toast.makeText(this, "Não foi possível simular a rodada.", Toast.LENGTH_LONG).show();
            });
            return;
        }
        if ("navigate".equals(action) && value != null) {
            if ("save".equals(value)) {
                if (nativeShell != null) nativeShell.setVisibility(View.GONE);
                current.setAlpha(1f);
            }
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('navigate'," + org.json.JSONObject.quote(value) + ");})()", null);
            return;
        }
        if ("search-section".equals(action) && value != null) {
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('search-section'," + org.json.JSONObject.quote(value) + ");})()", null);
        }
    }

'''
a = a[:start] + replacement + a[end:]
start = a.find("    private void showNativeCareerMenu()")
end = a.find("    private void runLegacyShellAction(", start)
if start < 0 or end < 0: raise SystemExit("Unknown native career menu method")
menu = '''    private void showNativeCareerMenu() {
        WebView current = webView;
        if (current == null || !pageReady) return;
        current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('navigate','home');})()", null);
    }

'''
a = a[:start] + menu + a[end:]
activity.write_text(a, encoding="utf-8")

print("Native sections migrated: competitions, calendar, club directory and club strength.")
