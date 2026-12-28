#!/usr/bin/env python3
"""Migrate the main career sections to Compose while keeping the simulator as source of truth."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
api = r"""
  function nativeCareerSectionSnapshot(route, query='', entity='', parent=''){
    const q=normalizeName(String(query||''));
    const titleMap={management:'Gestão de temporada',competitions:'Competições',calendar:'Calendário',clubs:'Diretório de clubes',strength:'Força e evolução',news:'Central de notícias',statistics:'Estatísticas','competition-detail':'Detalhes da competição','club-detail':'Perfil do clube'};
    const subtitleMap={
      management:'Resumo da temporada, evolução e próximos compromissos.',
      competitions:'Ligas, copas e torneios do banco de dados da carreira.',
      calendar:'Próximos compromissos dos calendários das ligas.',
      clubs:'Clubes oficiais e suas competições cadastradas.',
      strength:'Ranking esportivo calculado pelo motor atual de força dos elencos.',
      news:'Acontecimentos confirmados da carreira, organizados em uma central editorial.',
      statistics:'Resumo estatístico calculado a partir dos dados atuais da carreira.'
    };
    let items=[],total=0;
    if(route==='management'){
      const summary=stats(),directory=globalClubDirectory(),upcoming=nextFixturesPreview(8),world=state.livingWorld||{};
      items=[
        {id:'season',title:'Temporada '+state.season,subtitle:'Visão geral da carreira em andamento',tag:String(summary.matches||0)+' partidas',detail:String(summary.competitions||0)+' competições registradas'},
        {id:'clubs',title:'Universo de clubes',subtitle:'Clubes disponíveis nesta carreira',tag:String(directory.length),detail:'Diretório global atual'},
        {id:'squads',title:'Elencos e jogadores',subtitle:'Jogadores presentes no mundo da carreira',tag:String((world.players||[]).length),detail:'Dados do universo atual'},
        {id:'transfers',title:'Mercado e movimentações',subtitle:'Transferências registradas pelo simulador',tag:String(Number(world.totals?.transfers)||0),detail:'Registro acumulado da carreira'},
        ...upcoming.map((match,index)=>({id:'fixture-'+index,title:match.a+'  ×  '+match.b,subtitle:match.comp.name,tag:'Rodada '+match.round,detail:match.group||'Próximo compromisso'}))
      ];
      total=items.length;
      return {route,title:titleMap[route],subtitle:subtitleMap[route],season:state.season,total,parentRoute:'home',items};
    }else if(route==='statistics'){
      const summary=stats(),directory=globalClubDirectory(),recent=(state.history||[]).slice(-12).reverse();
      items=[
        {id:'clubs',title:'Clubes cadastrados',subtitle:'Clubes presentes no universo desta carreira',tag:String(directory.length),detail:'Diretório atual'},
        {id:'competitions',title:'Competições',subtitle:'Competições registradas no simulador',tag:String(summary.competitions||0),detail:'Temporada '+state.season},
        {id:'matches',title:'Partidas simuladas',subtitle:'Jogos contabilizados pelo motor',tag:String(summary.matches||0),detail:'Histórico global'},
        ...recent.map((match,index)=>({id:'match-'+index,title:match.a+'  '+match.h+' × '+match.v+'  '+match.b,subtitle:String(match.comp||'Competição'),tag:'Resultado',detail:'Temporada '+(match.season||state.season)}))
      ];
      total=items.length;
      return {route,title:titleMap[route],subtitle:subtitleMap[route],season:state.season,total,parentRoute:'home',items};
    }else if(route==='competition-detail'){
      const comp=competitions.find(c=>c.id===entity);
      if(!comp)return {route,title:'Competição não encontrada',subtitle:'Registro indisponível nesta carreira.',season:state.season,total:0,parentRoute:'competitions',items:[]};
      const progress=progressFor(comp),rows=[];
      if(comp.type==='league'){
        standingsFor(comp).forEach((row,index)=>rows.push({
          id:'table-'+row.name,title:(index+1)+'. '+row.name,
          subtitle:row.p+' J • '+row.w+' V • '+row.d+' E • '+row.l+' D',
          tag:row.pts+' pts',detail:row.gf+' GP • '+row.ga+' GC'
        }));
      }else{
        const result=state.cupResults?.[comp.id];
        if(result?.season===state.season){
          (result.groups||[]).forEach((group,gi)=>{
            rows.push({id:'group-'+gi,title:group.name||('Grupo '+String.fromCharCode(65+gi)),subtitle:'Classificação da fase de grupos',tag:'',detail:'Tabela atual registrada na carreira.'});
            (group.standings||[]).forEach((row,index)=>rows.push({
              id:'group-'+gi+'-'+row.name,title:(index+1)+'. '+row.name,
              subtitle:row.p+' J • '+row.w+' V • '+row.d+' E • '+row.l+' D',
              tag:row.pts+' pts',detail:row.gf+' GP • '+row.ga+' GC'
            }));
          });
          (result.rounds||[]).forEach((round,ri)=>(round.matches||[]).forEach((match,mi)=>{
            rows.push({
              id:'round-'+ri+'-'+mi,
              title:match.a+'  '+match.h+' × '+match.v+'  '+match.b,
              subtitle:round.name||'Fase da competição',
              tag:match.winner?'Avançou: '+match.winner:'Empate',
              detail:match.decidedOnPenalties?'Decidido nos pênaltis':'Resultado da partida simulada'
            });
          }));
          if(result.winner)rows.unshift({id:'champion',title:'Campeão da temporada',subtitle:result.winner,tag:'🏆',detail:'Título registrado na carreira.'});
        }
      }
      if(!rows.length&&comp.type==='league'){
        comp.teams.forEach((team,index)=>rows.push({id:'team-'+team,title:(index+1)+'. '+team,subtitle:'Participante cadastrado',tag:'—',detail:'Ainda sem classificação registrada.'}));
      }
      return {route,title:competitionDisplayName(comp),subtitle:comp.region+' • '+(comp.type==='league'?'Liga • ':'Copa • ')+progress.label,season:state.season,total:rows.length,parentRoute:'competitions',items:rows.slice(0,120)};
    }
    if(route==='club-detail'){
      const club=globalClubDirectory().find(item=>item.name===entity);
      if(!club)return {route,title:'Clube não encontrado',subtitle:'Registro indisponível nesta carreira.',season:state.season,total:0,parentRoute:'clubs',items:[]};
      const profile=state.profiles?.[club.name]||null;
      const record=state.clubRecords?.[club.name]||{trophies:[],events:[]};
      const stadium=DB.clubStadiums?.[club.name]||'Não confirmado no cadastro';
      const score=clubDisplayStrength(club.name,profile);
      const starCount=Math.max(1,Math.min(5,Math.round(.5+((score-39)/60)*4.5)));
      const stars='★'.repeat(starCount)+'☆'.repeat(5-starCount);
      const breakdown=global.FutverseLivingWorld?.getSquadBreakdown?.(state,club.name);
      const rows=[
        {id:'country',title:'País / região',subtitle:club.country,tag:'',detail:club.primaryLeague},
        {id:'stadium',title:'Estádio',subtitle:stadium,tag:'',detail:stadium==='Não confirmado no cadastro'?'O cadastro atual não confirma o estádio.':'Estádio indicado no banco de dados.'},
        {id:'strength',title:'Força atual',subtitle:strengthBand(score),tag:stars,detail:breakdown?('Força do elenco '+Number(breakdown.rating||0).toFixed(1)+' • '+(breakdown.realCount||0)+' reais • '+(breakdown.generatedCount||0)+' gerados'):'Força baseada no perfil esportivo cadastrado.'},
        {id:'competitions',title:'Competições cadastradas',subtitle:club.competitions.length+' participações',tag:'',detail:club.competitions.map(c=>c.name).join(' • ')},
        {id:'profile',title:'Ciclo do clube',subtitle:profile?clubCycleLabel(profile):'Perfil pendente',tag:'',detail:profile?'Momento '+Number(profile.momentum||0).toFixed(1)+' • Reputação '+Number(profile.reputation||0).toFixed(0):'Perfil esportivo ainda não persistido.'}
      ];
      const trophies=[...(record.trophies||[])].sort((a,b)=>Number(b.season)-Number(a.season));
      trophies.forEach((t,index)=>rows.push({id:'trophy-'+index,title:'🏆 '+t.competition,subtitle:'Temporada '+t.season,tag:'Título',detail:'Conquista registrada nesta carreira.'}));
      const events=[...(record.events||[])].sort((a,b)=>Number(b.season)-Number(a.season)).slice(0,40);
      events.forEach((event,index)=>rows.push({id:'event-'+index,title:event.title||'Acontecimento registrado',subtitle:'Temporada '+event.season+' • '+event.type,tag:'',detail:event.detail||event.competition||''}));
      if(!trophies.length)rows.push({id:'no-trophies',title:'Sala de troféus',subtitle:'Nenhum título registrado nesta carreira ainda.',tag:'',detail:'O Futverse não inventa títulos históricos anteriores à carreira.'});
      if(!events.length)rows.push({id:'no-events',title:'Linha do tempo',subtitle:'Nenhum acontecimento registrado ainda.',tag:'',detail:'Acontecimentos serão adicionados conforme as temporadas avançarem.'});
      return {route,title:club.name,subtitle:club.country+' • '+club.primaryLeague,season:state.season,total:rows.length,parentRoute:parent==='strength'?'strength':'clubs',items:rows.slice(0,120)};
    }
    if(route==='news'){
      const history=(state.history||[]).slice(-80).reverse();
      const rows=history.map((match,index)=>{
        const home=String(match.a||'');const away=String(match.b||'');
        const hs=Number(match.h),as=Number(match.v);
        const winner=hs>as?home:(as>hs?away:'');
        const headline=winner?winner+' vence '+(winner===home?away:home):home+' e '+away+' empatam';
        return {id:'match-news-'+String(match.id||match.season||index)+'-'+index,title:headline,
          subtitle:String(match.comp||'Futverse')+' • Temporada '+String(match.season||state.season),
          tag:'RESULTADO',detail:'Placar registrado na carreira: '+hs+' × '+as+'. Notícia baseada no histórico da simulação.'};
      });
      const transferEvents=(state.livingWorld?.events||[]).slice(-30).reverse().map((event,index)=>({
        id:'world-event-'+index,title:String(event.title||event.type||'Movimentação no mundo do futebol'),
        subtitle:'Mercado e mundo do futebol • Temporada '+String(event.season||state.season),
        tag:'MUNDO VIVO',detail:String(event.detail||event.description||'Acontecimento registrado pelo universo da carreira.')
      }));
      items=[...rows,...transferEvents].slice(0,100);total=items.length;
    }else if(route==='competitions'){
      const rows=competitions.map(c=>{
        const progress=c.type==='league'?progressFor(c).label:(()=>{
          const result=state.cupResults?.[c.id];
          if(result?.season!==state.season)return 'Ainda não iniciada';
          const phaseCount=(result.rounds||[]).length;
          return phaseCount+(phaseCount===1?' fase':' fases')+(result.winner?' • concluída':' • em andamento');
        })();
        return {id:c.id,title:competitionDisplayName(c),subtitle:c.region+' • '+(c.type==='league'?'Liga':'Copa'),
          tag:c.teams.length+' clubes',detail:progress};
      }).filter(x=>!q||normalizeName(x.title+' '+x.subtitle).includes(q));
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
        const starCount=Math.max(1,Math.min(5,Math.round(.5+((score-39)/60)*4.5)));
        const stars='★'.repeat(starCount)+'☆'.repeat(5-starCount);
        return {id:item.name,title:item.name,subtitle:item.country+' • '+item.primaryLeague,tag:stars,detail:strengthBand(score),score};
      }).filter(x=>!q||normalizeName(x.title+' '+x.subtitle).includes(q))
        .sort((a,b)=>b.score-a.score||a.title.localeCompare(b.title,'pt-BR'));
      total=rows.length;items=rows.slice(0,120);
    }else{
      return {route:'',title:'Seção indisponível',subtitle:'Esta área ainda não foi migrada para a interface nativa.',season:state.season,total:0,items:[]};
    }
    return {route,title:titleMap[route],subtitle:subtitleMap[route],season:state.season,total,parentRoute:'home',items};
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
    if "action:(action,value,entity)=>{" not in source:
        source = source.replace("action:(action,value)=>{","action:(action,value,entity)=>{")
    old = "    if(['management','calendar','competitions','clubs','strength','news','statistics','save'].includes(value)){navigate(value);return true;}return false;"
    legacy_old = "    if(['calendar','competitions','clubs','strength','save'].includes(value)){navigate(value);return true;}return false;"
    new = """    if(action==='navigate'&&['home','integrity'].includes(value)){navigate(value);return true;}\n    if(action==='open-detail'&&['competitions','clubs','strength'].includes(value)&&entity){
      if(value==='competitions'){try{localStorage.setItem('futverse:last-selected-competition',String(entity));}catch(error){console.warn('Could not persist selected competition.',error);}}
      const route=value==='competitions'?'competition-detail':'club-detail';
      if(global.FutverseAndroid?.onCareerSectionSnapshot){
        try{global.FutverseAndroid.onCareerSectionSnapshot(route,JSON.stringify(nativeCareerSectionSnapshot(route,'',entity,value)));}catch(error){console.warn('Native detail sync deferred.',error);}
      }
      return true;
    }
    if(['management','calendar','competitions','clubs','strength','news','statistics','save'].includes(value)){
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
        if source.count(old) == 1:
            source = source.replace(old, new)
        elif source.count(legacy_old) == 1:
            source = source.replace(legacy_old, new)
        else:
            raise SystemExit(f"Unknown native career action mapping in {rel}")
    path.write_text(source, encoding="utf-8")

base = root / "android/app/src/main/java/com/futverse/app"
presentation = base / "presentation"
screen = presentation / "NativeCareerSectionScreen.kt"
screen.write_text(r'''package com.futverse.app.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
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
data class CareerSectionUi(val route:String,val title:String,val subtitle:String,val season:Int,val total:Int,val parentRoute:String,val items:List<CareerSectionRowUi>) {
    companion object {
        fun fromJson(route:String,raw:String):CareerSectionUi {
            val json=JSONObject(raw)
            val rows=json.optJSONArray("items")?:JSONArray()
            val items=(0 until rows.length()).mapNotNull { index ->
                val item=rows.optJSONObject(index)?:return@mapNotNull null
                CareerSectionRowUi(item.optString("id"),item.optString("title"),item.optString("subtitle"),item.optString("tag"),item.optString("detail"))
            }
            return CareerSectionUi(route,json.optString("title","Carreira"),json.optString("subtitle"),json.optInt("season",2027),json.optInt("total",items.size),json.optString("parentRoute"),items)
        }
    }
}

@Composable
fun NativeCareerSectionScreen(data:CareerSectionUi,onBack:()->Unit,onSearch:(String)->Unit,onOpen:(String,String)->Unit,onNavigate:(String)->Unit) {
    val bg=Color(0xFF06110D)
    val panel=Color(0xFF10251B)
    val lime=Color(0xFFC8F36A)
    var query by remember(data.route) { mutableStateOf("") }
    var newsCategory by remember(data.route) { mutableStateOf("TODAS") }
    val visibleItems = if(data.route=="news" && newsCategory!="TODAS") data.items.filter { it.tag==newsCategory } else data.items
    Column(Modifier.fillMaxSize().background(bg).padding(horizontal=24.dp,vertical=14.dp)) {
        Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.SpaceBetween) {
            Column(Modifier.weight(1f)) {
                Text("FUTVERSE  /  CARREIRA",color=lime,fontSize=10.sp,fontWeight=FontWeight.Bold,letterSpacing=1.3.sp)
                Text(data.title,color=Color.White,fontSize=25.sp,fontWeight=FontWeight.Black)
                Text(data.subtitle,color=Color(0xFF9BB1A1),fontSize=10.sp)
            }
            Column(horizontalAlignment=Alignment.End) {
                Text("TEMPORADA ${data.season}",color=lime,fontWeight=FontWeight.Bold,fontSize=11.sp)
                TextButton(onClick=onBack){Text("← VISÃO GERAL",color=Color.White)}
            }
        }
        Spacer(Modifier.height(10.dp))
        LazyRow(horizontalArrangement=Arrangement.spacedBy(7.dp),contentPadding=PaddingValues(end=8.dp)) {
            items(listOf("Visão geral" to "home","Gestão" to "management","Notícias" to "news","Competições" to "competitions","Calendário" to "calendar","Clubes" to "clubs","Força" to "strength")) { tab ->
                val selected = tab.second == data.route
                Surface(color=if(selected) Color(0xFF176B32) else Color(0xFF10251B),shape=RoundedCornerShape(9.dp),modifier=Modifier.clickable { onNavigate(tab.second) }) {
                    Text(tab.first,color=Color.White,fontSize=10.sp,fontWeight=FontWeight.Bold,modifier=Modifier.padding(horizontal=14.dp,vertical=10.dp))
                }
            }
        }
        Spacer(Modifier.height(7.dp))
        Row(Modifier.fillMaxWidth().background(panel,RoundedCornerShape(10.dp)).padding(10.dp),verticalAlignment=Alignment.CenterVertically) {
            Text("${data.total} registros disponíveis",color=Color.White,fontWeight=FontWeight.Bold,fontSize=12.sp,modifier=Modifier.weight(1f))
            Text("${data.items.size} exibidos",color=Color(0xFF9BB1A1),fontSize=10.sp)
        }
        if(data.route=="news") {
            Row(horizontalArrangement=Arrangement.spacedBy(7.dp),modifier=Modifier.fillMaxWidth()) {
                listOf("TODAS","RESULTADO","MUNDO VIVO").forEach { category ->
                    val selected=newsCategory==category
                    Surface(color=if(selected) Color(0xFF176B32) else panel,shape=RoundedCornerShape(20.dp),modifier=Modifier.clickable { newsCategory=category }) {
                        Text(category,color=Color.White,fontSize=9.sp,fontWeight=FontWeight.Bold,modifier=Modifier.padding(horizontal=12.dp,vertical=8.dp))
                    }
                }
            }
        }
        if(data.route=="news" && visibleItems.isNotEmpty()) {
            val lead=visibleItems.first()
            Column(
                Modifier.fillMaxWidth().background(Color(0xFF0B1D2A),RoundedCornerShape(12.dp))
                    .border(1.dp,Color(0xFF29465A),RoundedCornerShape(12.dp)).padding(14.dp)
            ) {
                Row(verticalAlignment=Alignment.CenterVertically) {
                    Text("▤  NOTÍCIAS",color=Color.White,fontWeight=FontWeight.Black,fontSize=15.sp)
                    Spacer(Modifier.weight(1f))
                    Text("TEMPORADA ${data.season}",color=lime,fontWeight=FontWeight.Bold,fontSize=9.sp)
                }
                Spacer(Modifier.height(10.dp))
                Box(
                    Modifier.fillMaxWidth().height(104.dp).background(Color(0xFF173A4C),RoundedCornerShape(9.dp)),
                    contentAlignment=Alignment.Center
                ) {
                    Column(horizontalAlignment=Alignment.CenterHorizontally) {
                        Text("FUTVERSE  •  CENTRAL ESPORTIVA",color=Color(0xFFB8D5E2),fontSize=9.sp,fontWeight=FontWeight.Bold)
                        Text("ÚLTIMOS ACONTECIMENTOS",color=Color.White,fontSize=13.sp,fontWeight=FontWeight.Black)
                    }
                }
                Spacer(Modifier.height(9.dp))
                Text(lead.title,color=Color.White,fontSize=18.sp,fontWeight=FontWeight.Black,lineHeight=21.sp)
                Text(lead.detail,color=Color(0xFFD0DCE2),fontSize=11.sp,lineHeight=15.sp)
                Spacer(Modifier.height(6.dp))
                Text(lead.tag,color=lime,fontSize=9.sp,fontWeight=FontWeight.Bold)
                if(visibleItems.size>1) {
                    Spacer(Modifier.height(8.dp))
                    Text("MAIS NOTÍCIAS  →",color=lime,fontSize=10.sp,fontWeight=FontWeight.Black)
                }
            }
            Spacer(Modifier.height(8.dp))
        }
        if(data.route=="clubs"||data.route=="competitions"||data.route=="strength") {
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
        if(visibleItems.isEmpty()) {
            Box(Modifier.weight(1f).fillMaxWidth(),contentAlignment=Alignment.Center) {
                Text(if(data.route=="news") "Nenhuma notícia nesta categoria." else "Nenhum registro encontrado para esta busca.",color=Color(0xFF9BB1A1))
            }
        } else {
            LazyColumn(Modifier.weight(1f).fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(6.dp),contentPadding=PaddingValues(bottom=12.dp)) {
                items(visibleItems,key={it.id}) { row ->
                    val rowModifier = Modifier.fillMaxWidth().then(
                        if ((data.route=="clubs" || data.route=="competitions" || data.route=="strength") && data.route!="club-detail" && data.route!="competition-detail")
                            Modifier.clickable { onOpen(data.route,row.id) } else Modifier
                    ).background(panel,RoundedCornerShape(9.dp)).border(1.dp,Color(0xFF294735),RoundedCornerShape(9.dp)).padding(horizontal=12.dp,vertical=9.dp)
                    Row(rowModifier,verticalAlignment=Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text(row.title,color=Color.White,fontWeight=FontWeight.Bold,fontSize=12.sp)
                            Text(row.subtitle,color=Color(0xFF9BB1A1),fontSize=9.sp)
                            if(row.detail.isNotBlank()) Text(row.detail,color=Color(0xFF779486),fontSize=9.sp)
                            if((data.route=="clubs"||data.route=="competitions")&&data.route!="club-detail"&&data.route!="competition-detail")
                                Text("TOQUE PARA ABRIR  →",color=Color(0xFF779486),fontSize=7.sp,fontWeight=FontWeight.Bold)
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
                        if (section != null) NativeCareerSectionScreen(
                            section,
                            onBack = { actions.onCareerDashboardAction("navigate", section.parentRoute) },
                            onSearch = { query -> actions.onCareerDashboardAction("search-section", query) },
                            onOpen = { parent, id -> actions.onCareerDashboardAction("open-detail", parent + "|" + id) },
                            onNavigate = { route -> actions.onCareerDashboardAction("navigate", route) }
                        )
                    }
'''
    if h.count(anchor) != 1: raise SystemExit("Unknown native host section insertion point")
    h = h.replace(anchor, branch + anchor)
if "fun showCareerSection(route: String, json: String)" not in h:
    anchor = "    fun showCareerDashboard(json: String) {\n"
    method = '''    fun showCareerSection(route: String, json: String) {
        if (route !in setOf("management", "competitions", "calendar", "clubs", "strength", "news", "statistics", "competition-detail", "club-detail")) return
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
            val section = careerSection
            if (section != null) {
                actions.onCareerDashboardAction("navigate", section.parentRoute)
            } else {
                actions.onCareerDashboardMenu()
            }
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
            if (!("management".equals(route) || "competitions".equals(route) || "calendar".equals(route) || "clubs".equals(route) || "strength".equals(route) || "news".equals(route) || "statistics".equals(route)
                    || "competition-detail".equals(route) || "club-detail".equals(route))) return;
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
            if ("save".equals(value) || "integrity".equals(value)) {
                if (nativeShell != null) nativeShell.setVisibility(View.GONE);
                current.setAlpha(1f);
            }
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('navigate'," + org.json.JSONObject.quote(value) + ");})()", null);
            return;
        }
        if ("search-section".equals(action) && value != null && value.length() <= 80) {
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('search-section'," + org.json.JSONObject.quote(value) + ");})()", null);
            return;
        }
        if ("open-detail".equals(action) && value != null) {
            int split=value.indexOf('|');
            if(split<1||split>=value.length()-1)return;
            String parent=value.substring(0,split),entity=value.substring(split+1);
            if(!("clubs".equals(parent)||"competitions".equals(parent)||"strength".equals(parent))||entity.length()>160)return;
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('open-detail'," + org.json.JSONObject.quote(parent) + "," + org.json.JSONObject.quote(entity) + ");})()", null);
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
        // The dashboard is a native Compose surface layered over the WebView.
        // Returning to the launcher must switch the visible Compose route too;
        // changing only the hidden WebView route leaves the dashboard on screen.
        if (nativeShell != null) {
            nativeShell.showLauncher();
            nativeShell.bringToFront();
        }
        current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('navigate','home');})()", null);
        android.util.Log.i("FUTVERSE_NAV", "FUTVERSE_CAREER_MENU_RETURNED_TO_LAUNCHER");
    }

'''
a = a[:start] + menu + a[end:]
activity.write_text(a, encoding="utf-8")

print("Native sections migrated: competitions, calendar, club directory and club strength.")
