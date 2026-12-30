#!/usr/bin/env python3
"""Migrate the main career sections to Compose while keeping the simulator as source of truth."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
# Native section bridge logs are preserved by the emulator verifier for route-level diagnosis.
api = r"""
  function nativeCareerSectionSnapshot(route, query='', entity='', parent=''){
    const q=normalizeName(String(query||''));
    const titleMap={competitions:'Competições',calendar:'Calendário',clubs:'Diretório de clubes',strength:'Força e evolução',news:'Central de notícias',statistics:'Estatísticas','competition-detail':'Detalhes da competição','club-detail':'Perfil do clube'};
    const subtitleMap={
      competitions:'Ligas, copas e torneios do banco de dados da carreira.',
      calendar:'Próximos compromissos dos calendários das ligas.',
      clubs:'Clubes oficiais e suas competições cadastradas.',
      strength:'Ranking esportivo calculado pelo motor atual de força dos elencos.',
      news:'Acontecimentos confirmados da carreira, organizados em uma central editorial.',
      statistics:'Resumo estatístico calculado a partir dos dados atuais da carreira.'
    };
    let items=[],total=0;
    if(route==='statistics'){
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
          tag:row.pts+' pts',detail:row.gf+' GP • '+row.ga+' GC',
          position:index+1,played:row.p,wins:row.w,draws:row.d,losses:row.l,
          goalsFor:row.gf,goalsAgainst:row.ga,points:row.pts,
          zone:zoneForPosition(comp,index+1,row.name),region:comp.region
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
      const divisionGroup=comp.type==='league'&&typeof divisionGroupFor==='function'?divisionGroupFor(comp):{country:comp.region,ids:[comp.id]};
      const divisionIds=[...new Set((divisionGroup.ids||[comp.id]).filter(id=>competitions.some(item=>item.id===id)))];
      if(!divisionIds.includes(comp.id))divisionIds.push(comp.id);
      const divisionIndex=divisionIds.indexOf(comp.id);
      return {route,title:competitionDisplayName(comp),subtitle:comp.region+' • '+(comp.type==='league'?'Liga • ':'Copa • ')+progress.label,season:state.season,total:rows.length,parentRoute:'competitions',divisionCountry:divisionGroup.country||comp.region,divisionIndex,divisionTotal:divisionIds.length,divisionPrevious:divisionIds[divisionIndex-1]||'',divisionNext:divisionIds[divisionIndex+1]||'',items:rows.slice(0,120)};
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
      const registeredCountries=new Set(globalClubDirectory().map(club=>String(club.country||'').trim()).filter(Boolean));
      const rows=competitions.map(c=>{
        const region=String(c.region||'').trim();
        const inferredScope=registeredCountries.has(region)?'national':(/intercontinental|world|fifa/i.test(region+' '+String(c.name||''))?'intercontinental':'international');
        const progress=c.type==='league'?progressFor(c).label:(()=>{
          const result=state.cupResults?.[c.id];
          if(result?.season!==state.season)return 'Ainda não iniciada';
          const phaseCount=(result.rounds||[]).length;
          return phaseCount+(phaseCount===1?' fase':' fases')+(result.winner?' • concluída':' • em andamento');
        })();
        return {id:c.id,title:competitionDisplayName(c),subtitle:region+' • '+(c.type==='league'?'Liga':'Copa'),
          tag:c.teams.length+' clubes',detail:progress,scope:inferredScope,region,competitionType:c.type};
      }).filter(x=>!q||normalizeName(x.title+' '+x.subtitle).includes(q));
      const countryRows=[...registeredCountries].sort((a,b)=>a.localeCompare(b,'pt-BR')).map(country=>({id:'country-'+normalizeName(country),title:country,subtitle:'País cadastrado',tag:'PAÍS',detail:'Selecione para ver as competições nacionais.',scope:'country',region:country,competitionType:'country'}));
      total=rows.length;items=[...rows.slice(0,400),...countryRows];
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
    old = "    if(['calendar','competitions','clubs','strength','news','statistics','save'].includes(value)){navigate(value);return true;}return false;"
    legacy_old = "    if(['calendar','competitions','clubs','strength','save'].includes(value)){navigate(value);return true;}return false;"
    new = """    if(action==='navigate'&&value==='home'){
      currentView='home';
      if(global.FutverseAndroid?.onCareerDashboardSnapshot){try{global.FutverseAndroid.onCareerDashboardSnapshot(JSON.stringify(nativeCareerDashboardSnapshot()));}catch(error){console.warn('Native dashboard sync deferred.',error);}}
      return true;
    }
    if(action==='navigate'&&['calendar','competitions','clubs','strength','news','statistics'].includes(value)){
      // Keep the hidden simulator view in sync with the visible Compose route.
      // Otherwise its periodic dashboard refresh overwrites the section screen.
      currentView=value;
      if(global.FutverseAndroid?.onCareerSectionSnapshot){try{global.FutverseAndroid.onCareerSectionSnapshot(value,JSON.stringify(nativeCareerSectionSnapshot(value)));}catch(error){console.warn('Native section sync deferred.',error);}}
      return true;
    }
    if(action==='open-detail'&&['competitions','clubs','strength'].includes(value)&&entity){
      const route=value==='competitions'?'competition-detail':'club-detail';
      if(global.FutverseAndroid?.onCareerSectionSnapshot){try{global.FutverseAndroid.onCareerSectionSnapshot(route,JSON.stringify(nativeCareerSectionSnapshot(route,'',entity,value)));}catch(error){console.warn('Native detail sync deferred.',error);}}
      return true;
    }
    if(action==='search-section'&&['clubs','competitions','strength','calendar'].includes(value)){
      if(global.FutverseAndroid?.onCareerSectionSnapshot){try{global.FutverseAndroid.onCareerSectionSnapshot(value,JSON.stringify(nativeCareerSectionSnapshot(value,entity||'')));}catch(error){console.warn('Native section search deferred.',error);}}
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
data class CareerSectionUi(val route:String,val title:String,val subtitle:String,val season:Int,val total:Int,val parentRoute:String,val items:List<CareerSectionRowUi>,val divisionCountry:String="",val divisionIndex:Int=-1,val divisionTotal:Int=1,val previousCompetitionId:String="",val nextCompetitionId:String="") {
    companion object {
        fun fromJson(route:String,raw:String):CareerSectionUi {
            val json=JSONObject(raw)
            val rows=json.optJSONArray("items")?:JSONArray()
            val items=(0 until rows.length()).mapNotNull { index ->
                val item=rows.optJSONObject(index)?:return@mapNotNull null
                CareerSectionRowUi(item.optString("id"),item.optString("title"),item.optString("subtitle"),item.optString("tag"),item.optString("detail"))
            }
            return CareerSectionUi(route,json.optString("title","Carreira"),json.optString("subtitle"),json.optInt("season",2027),json.optInt("total",items.size),json.optString("parentRoute"),items,json.optString("divisionCountry"),json.optInt("divisionIndex",-1),json.optInt("divisionTotal",1),json.optString("divisionPrevious"),json.optString("divisionNext"))
        }
    }
}

@Composable
fun NativeCareerSectionScreen(data:CareerSectionUi,onBack:()->Unit,onSearch:(String)->Unit,onOpen:(String,String)->Unit,onNavigate:(String)->Unit) {
    when(data.route) {
        "competitions" -> NativeCompetitionHub(data,onBack,onSearch,onOpen)
        "competition-detail" -> NativeCompetitionTable(data,onBack,onOpen)
        "calendar" -> NativeSeasonManagementPage(data,onBack,onNavigate)
        "news" -> NativeNewsCenterPage(data,onBack)
        "clubs" -> NativeClubDirectoryPage(data,onBack,onOpen)
        "club-detail" -> NativeClubProfilePage(data,onBack)
        "strength" -> NativeStrengthRankingPage(data,onBack,onOpen)
        "statistics" -> NativeCareerStatisticsPage(data,onBack)
        else -> NativeGenericSectionPage(data,onBack)
    }
}

@Composable
private fun NativePageHeader(data:CareerSectionUi,onBack:()->Unit,kicker:String) {
    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(kicker,color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Black,letterSpacing=1.4.sp)
            Text(data.title,color=Color.White,fontSize=25.sp,fontWeight=FontWeight.Black)
            Text(data.subtitle,color=FutverseDesign.textSecondary,fontSize=10.sp)
            Text("VISÃO GERAL",color=FutverseDesign.accent,fontSize=8.sp,fontWeight=FontWeight.Black)
        }
        Column(horizontalAlignment=Alignment.End) {
            Text("TEMPORADA ${data.season}",color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Bold)
            Text("${data.total} registros disponíveis",color=FutverseDesign.textSecondary,fontSize=8.sp)
            Text("${data.items.size} exibidos",color=FutverseDesign.textMuted,fontSize=8.sp)
            TextButton(onClick=onBack){Text("← VOLTAR",color=Color.White)}
        }
    }
}

@Composable
private fun NativeCompetitionHub(data:CareerSectionUi,onBack:()->Unit,onSearch:(String)->Unit,onOpen:(String,String)->Unit) {
    var query by remember { mutableStateOf("") }
    val regions=listOf("TODAS")+data.items.map { it.subtitle.substringBefore(" • ").trim() }.filter { it.isNotBlank() }.distinct().sorted()
    var region by remember { mutableStateOf(if(regions.contains("Brasil")) "Brasil" else "TODAS") }
    val rows=data.items.filter { row ->
        val country=row.subtitle.substringBefore(" • ").trim()
        val label=(row.title+" "+row.subtitle).lowercase()
        (region=="TODAS" || country==region) && (query.isBlank() || label.contains(query.lowercase()))
    }
    Column(Modifier.fillMaxSize().background(FutverseDesign.background).padding(horizontal=24.dp,vertical=14.dp)) {
        NativePageHeader(data,onBack,"FUTVERSE  /  CENTRAL DE COMPETIÇÕES")
        Spacer(Modifier.height(12.dp))
        Text("PAÍSES E REGIÕES",color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Black)
        LazyRow(horizontalArrangement=Arrangement.spacedBy(7.dp),contentPadding=PaddingValues(vertical=8.dp)) {
            items(regions) { item ->
                Surface(color=if(region==item) Color(0xFF246C38) else FutverseDesign.surface,shape=RoundedCornerShape(9.dp),modifier=Modifier.clickable { region=item }) {
                    Text(item,color=Color.White,fontSize=9.sp,fontWeight=FontWeight.Bold,modifier=Modifier.padding(horizontal=12.dp,vertical=10.dp))
                }
            }
        }
        OutlinedTextField(value=query,onValueChange={value->query=value;onSearch(query)},modifier=Modifier.fillMaxWidth(),singleLine=true,label={Text("Pesquisar competição")})
        Spacer(Modifier.height(8.dp))
        Text(rows.size.toString()+" COMPETIÇÕES",color=FutverseDesign.textSecondary,fontSize=9.sp,fontWeight=FontWeight.Bold)
        LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(7.dp),contentPadding=PaddingValues(vertical=8.dp)) {
            items(rows,key={it.id}) { row ->
                Row(Modifier.fillMaxWidth().background(FutverseDesign.surface,RoundedCornerShape(11.dp)).border(1.dp,Color(0xFF294735),RoundedCornerShape(11.dp)).clickable { onOpen("competitions",row.id) }.padding(13.dp),verticalAlignment=Alignment.CenterVertically) {
                    Text(regionFlag(row.subtitle),fontSize=25.sp)
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text(row.title,color=Color.White,fontSize=13.sp,fontWeight=FontWeight.Black)
                        Text(row.subtitle,color=FutverseDesign.textSecondary,fontSize=9.sp)
                        Text(row.detail,color=FutverseDesign.textMuted,fontSize=9.sp)
                    }
                    Text("ABRIR  ›",color=FutverseDesign.accent,fontSize=9.sp,fontWeight=FontWeight.Black)
                }
            }
        }
    }
}

private fun regionFlag(label:String):String {
    val s=label.lowercase()
    return when {
        s.contains("brasil") -> "🇧🇷"
        s.contains("ingl") -> "🏴"
        s.contains("espan") -> "🇪🇸"
        s.contains("ital") -> "🇮🇹"
        s.contains("aleman") -> "🇩🇪"
        s.contains("fran") -> "🇫🇷"
        s.contains("portug") -> "🇵🇹"
        s.contains("argentin") -> "🇦🇷"
        s.contains("uefa")||s.contains("europa") -> "🇪🇺"
        s.contains("conmebol") -> "🌎"
        else -> "🏆"
    }
}

@Composable
private fun NativeCompetitionTable(data:CareerSectionUi,onBack:()->Unit,onOpen:(String,String)->Unit) {
    Column(Modifier.fillMaxSize().background(FutverseDesign.background).padding(horizontal=24.dp,vertical=14.dp)) {
        NativePageHeader(data,onBack,"FUTVERSE  /  TABELA DA COMPETIÇÃO")
        if(data.divisionTotal>1) {
            Row(Modifier.fillMaxWidth().background(FutverseDesign.surface,RoundedCornerShape(10.dp)).padding(horizontal=10.dp,vertical=7.dp),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                Button(onClick={onOpen("competitions",data.previousCompetitionId)},enabled=data.previousCompetitionId.isNotBlank(),colors=ButtonDefaults.buttonColors(containerColor=Color(0xFF245C37)),contentPadding=PaddingValues(horizontal=12.dp,vertical=7.dp)) { Text("↑",fontWeight=FontWeight.Black) }
                Column(Modifier.weight(1f),horizontalAlignment=Alignment.CenterHorizontally) {
                    Text(data.divisionCountry.uppercase(),color=FutverseDesign.textSecondary,fontSize=8.sp,fontWeight=FontWeight.Black)
                    Text("${data.divisionIndex+1}ª DIVISÃO DE ${data.divisionTotal}",color=Color.White,fontSize=11.sp,fontWeight=FontWeight.Black)
                }
                Button(onClick={onOpen("competitions",data.nextCompetitionId)},enabled=data.nextCompetitionId.isNotBlank(),colors=ButtonDefaults.buttonColors(containerColor=Color(0xFF245C37)),contentPadding=PaddingValues(horizontal=12.dp,vertical=7.dp)) { Text("↓",fontWeight=FontWeight.Black) }
            }
        }
        Spacer(Modifier.height(8.dp))
        Row(Modifier.fillMaxWidth().background(Color(0xFF173A25),RoundedCornerShape(8.dp)).padding(10.dp)) {
            Text("CLUBE / CLASSIFICAÇÃO",color=Color.White,fontSize=11.sp,fontWeight=FontWeight.Black,modifier=Modifier.weight(1f))
            Text("J  V  E  D",color=FutverseDesign.textSecondary,fontSize=9.sp)
            Spacer(Modifier.width(12.dp))
            Text("PTS",color=FutverseDesign.accent,fontSize=9.sp,fontWeight=FontWeight.Black)
        }
        LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(4.dp)) {
            items(data.items,key={it.id}) { row ->
                Row(Modifier.fillMaxWidth().background(FutverseDesign.surface,RoundedCornerShape(7.dp)).padding(horizontal=10.dp,vertical=10.dp),verticalAlignment=Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text(row.title,color=Color.White,fontSize=11.sp,fontWeight=FontWeight.Bold)
                        Text(row.subtitle,color=FutverseDesign.textSecondary,fontSize=9.sp)
                    }
                    Text(row.detail,color=FutverseDesign.textMuted,fontSize=9.sp)
                    Spacer(Modifier.width(10.dp))
                    Text(row.tag,color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Black)
                }
            }
        }
        Text("A navegação entre divisões será exibida quando o cadastro confirmar a ligação entre elas.",color=FutverseDesign.textMuted,fontSize=9.sp)
    }
}

@Composable
private fun NativeSeasonManagementPage(data:CareerSectionUi,onBack:()->Unit,onNavigate:(String)->Unit) {
    Column(Modifier.fillMaxSize().background(FutverseDesign.background).padding(horizontal=24.dp,vertical=14.dp)) {
        NativePageHeader(data,onBack,"FUTVERSE  /  GESTÃO DE TEMPORADA")
        Spacer(Modifier.height(12.dp))
        Row(horizontalArrangement=Arrangement.spacedBy(9.dp)) {
            listOf("AGENDA","CALENDÁRIO","COMPETIÇÕES").forEach { label ->
                Column(Modifier.weight(1f).background(FutverseDesign.surface,RoundedCornerShape(10.dp)).padding(12.dp)) {
                    Text(label,color=FutverseDesign.accent,fontSize=9.sp,fontWeight=FontWeight.Black)
                    Text(if(label=="COMPETIÇÕES") "Tabelas e fases" else "Temporada "+data.season,color=Color.White,fontSize=11.sp,fontWeight=FontWeight.Bold)
                }
            }
        }
        Spacer(Modifier.height(14.dp))
        Text("PRÓXIMOS COMPROMISSOS",color=FutverseDesign.accent,fontSize=11.sp,fontWeight=FontWeight.Black,letterSpacing=1.sp)
        if(data.items.isEmpty()) Box(Modifier.weight(1f).fillMaxWidth(),contentAlignment=Alignment.Center){Text("Nenhum compromisso próximo disponível.",color=FutverseDesign.textSecondary)}
        else LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(7.dp),contentPadding=PaddingValues(vertical=8.dp)) {
            items(data.items,key={it.id}) { row ->
                Row(Modifier.fillMaxWidth().background(FutverseDesign.surface,RoundedCornerShape(10.dp)).padding(13.dp),verticalAlignment=Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text(row.title,color=Color.White,fontSize=13.sp,fontWeight=FontWeight.Black)
                        Text(row.subtitle,color=FutverseDesign.textSecondary,fontSize=10.sp)
                        Text(row.detail,color=FutverseDesign.textMuted,fontSize=9.sp)
                    }
                    Text(row.tag,color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Bold)
                }
            }
        }
        Button(onClick={onNavigate("competitions")},colors=ButtonDefaults.buttonColors(containerColor=FutverseDesign.accent)){Text("VER COMPETIÇÕES  →",color=Color(0xFF07130A),fontWeight=FontWeight.Black)}
    }
}

@Composable
private fun NativeNewsCenterPage(data:CareerSectionUi,onBack:()->Unit) {
    var newsCategory by remember { mutableStateOf("TODAS") }
    val visibleItems=if(newsCategory=="TODAS") data.items else data.items.filter { it.tag==newsCategory }
    val category=newsCategory
    Column(Modifier.fillMaxSize().background(FutverseDesign.background).padding(horizontal=24.dp,vertical=14.dp)) {
        NativePageHeader(data,onBack,"FUTVERSE  /  CENTRAL DE NOTÍCIAS")
        Text(category,color=Color.White,fontSize=9.sp,fontWeight=FontWeight.Bold)
        LazyRow(horizontalArrangement=Arrangement.spacedBy(7.dp),contentPadding=PaddingValues(vertical=9.dp)) {
            items(listOf("TODAS","RESULTADO","MUNDO VIVO")) { item ->
                Surface(color=if(newsCategory==item) Color(0xFF246C38) else FutverseDesign.surface,shape=RoundedCornerShape(18.dp),modifier=Modifier.clickable { newsCategory=item }) {
                    Text(item,color=Color.White,fontSize=9.sp,fontWeight=FontWeight.Bold,modifier=Modifier.padding(horizontal=12.dp,vertical=8.dp))
                }
            }
        }
        if(visibleItems.isEmpty()) Box(Modifier.weight(1f).fillMaxWidth(),contentAlignment=Alignment.Center){Text("Nenhuma notícia nesta categoria",color=FutverseDesign.textSecondary)}
        else LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(8.dp)) {
            items(visibleItems,key={it.id}) { story ->
                Column(Modifier.fillMaxWidth().background(Color(0xFF102638),RoundedCornerShape(11.dp)).border(1.dp,Color(0xFF25465A),RoundedCornerShape(11.dp)).padding(14.dp)) {
                    Text(story.tag,color=FutverseDesign.accent,fontSize=9.sp,fontWeight=FontWeight.Black)
                    Text(story.title,color=Color.White,fontSize=15.sp,fontWeight=FontWeight.Black,lineHeight=18.sp)
                    Text(story.subtitle,color=Color(0xFF9FB7C4),fontSize=10.sp)
                    Spacer(Modifier.height(5.dp))
                    Text(story.detail,color=Color(0xFFD1DCE2),fontSize=11.sp,lineHeight=15.sp)
                }
            }
        }
    }
}

@Composable
private fun NativeClubDirectoryPage(data:CareerSectionUi,onBack:()->Unit,onOpen:(String,String)->Unit) {
    var query by remember { mutableStateOf("") }
    val rows=data.items.filter { it.title.contains(query,true)||it.subtitle.contains(query,true) }
    Column(Modifier.fillMaxSize().background(FutverseDesign.background).padding(horizontal=24.dp,vertical=14.dp)) {
        NativePageHeader(data,onBack,"FUTVERSE  /  UNIVERSO DE CLUBES")
        OutlinedTextField(value=query,onValueChange={query=it},modifier=Modifier.fillMaxWidth(),singleLine=true,label={Text("Pesquisar clube ou país")})
        LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(6.dp)) {
            items(rows,key={it.id}) { row ->
                Row(Modifier.fillMaxWidth().background(FutverseDesign.surface,RoundedCornerShape(9.dp)).clickable { onOpen("clubs",row.id) }.padding(12.dp),verticalAlignment=Alignment.CenterVertically) {
                    Text(regionFlag(row.subtitle),fontSize=22.sp)
                    Spacer(Modifier.width(10.dp))
                    Column(Modifier.weight(1f)){Text(row.title,color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Bold);Text(row.subtitle,color=FutverseDesign.textSecondary,fontSize=9.sp)}
                    Text("PERFIL  ›",color=FutverseDesign.accent,fontSize=9.sp,fontWeight=FontWeight.Black)
                }
            }
        }
    }
}

@Composable
private fun NativeClubProfilePage(data:CareerSectionUi,onBack:()->Unit) {
    Column(Modifier.fillMaxSize().background(FutverseDesign.background).padding(horizontal=24.dp,vertical=14.dp)) {
        NativePageHeader(data,onBack,"FUTVERSE  /  PERFIL DO CLUBE")
        LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(8.dp)) {
            items(data.items,key={it.id}) { row ->
                Column(Modifier.fillMaxWidth().background(FutverseDesign.surface,RoundedCornerShape(10.dp)).padding(13.dp)) {
                    Text(row.title,color=FutverseDesign.accent,fontSize=9.sp,fontWeight=FontWeight.Black)
                    Text(row.subtitle,color=Color.White,fontSize=13.sp,fontWeight=FontWeight.Bold)
                    Text(row.detail,color=FutverseDesign.textSecondary,fontSize=10.sp)
                    Text(row.tag,color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Black)
                }
            }
        }
    }
}

@Composable
private fun NativeStrengthRankingPage(data:CareerSectionUi,onBack:()->Unit,onOpen:(String,String)->Unit) {
    Column(Modifier.fillMaxSize().background(FutverseDesign.background).padding(horizontal=24.dp,vertical=14.dp)) {
        NativePageHeader(data,onBack,"FUTVERSE  /  RANKING GLOBAL")
        LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(5.dp)) {
            items(data.items,key={it.id}) { row ->
                Row(Modifier.fillMaxWidth().background(FutverseDesign.surface,RoundedCornerShape(8.dp)).clickable { onOpen("strength",row.id) }.padding(12.dp),verticalAlignment=Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)){Text(row.title,color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Bold);Text(row.subtitle,color=FutverseDesign.textSecondary,fontSize=9.sp)}
                    Text(row.tag,color=FutverseDesign.accent,fontSize=11.sp)
                }
            }
        }
    }
}

@Composable
private fun NativeCareerStatisticsPage(data:CareerSectionUi,onBack:()->Unit) {
    Column(Modifier.fillMaxSize().background(FutverseDesign.background).padding(horizontal=24.dp,vertical=14.dp)) {
        NativePageHeader(data,onBack,"FUTVERSE  /  ESTATÍSTICAS")
        LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(7.dp)) {
            items(data.items,key={it.id}) { row ->
                Row(Modifier.fillMaxWidth().background(FutverseDesign.surface,RoundedCornerShape(10.dp)).padding(13.dp),verticalAlignment=Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)){Text(row.title,color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Bold);Text(row.subtitle,color=FutverseDesign.textSecondary,fontSize=9.sp)}
                    Text(row.tag,color=FutverseDesign.accent,fontWeight=FontWeight.Black,fontSize=14.sp)
                }
            }
        }
    }
}

@Composable
private fun NativeGenericSectionPage(data:CareerSectionUi,onBack:()->Unit) {
    Column(Modifier.fillMaxSize().background(FutverseDesign.background).padding(horizontal=24.dp,vertical=14.dp)) {
        NativePageHeader(data,onBack,"FUTVERSE  /  CARREIRA")
        LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(6.dp)) {
            items(data.items,key={it.id}) { row ->
                Row(Modifier.fillMaxWidth().background(FutverseDesign.surface,RoundedCornerShape(9.dp)).padding(12.dp)) {
                    Column(Modifier.weight(1f)){Text(row.title,color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Bold);Text(row.subtitle,color=FutverseDesign.textSecondary,fontSize=9.sp)}
                    Text(row.tag,color=FutverseDesign.accent,fontSize=10.sp)
                }
            }
        }
    }
}

''', encoding="utf-8")

# Reuse the shared semantic palette across every career section.
section_source = screen.read_text(encoding="utf-8")
section_source = section_source.replace("val bg=Color(0xFF06110D)", "val bg=FutverseDesign.background")
section_source = section_source.replace("val panel=Color(0xFF10251B)", "val panel=FutverseDesign.surface")
section_source = section_source.replace("val lime=Color(0xFFC8F36A)", "val lime=FutverseDesign.accent")
section_source = section_source.replace("Color(0xFF9BB1A1)", "FutverseDesign.textSecondary")
section_source = section_source.replace("Color(0xFF779486)", "FutverseDesign.textMuted")
screen.write_text(section_source, encoding="utf-8")

host = presentation / "NativeShellHostView.kt"
h = host.read_text(encoding="utf-8")
if "import android.util.Log" not in h:
    h = h.replace("import android.content.Context\n", "import android.content.Context\nimport android.util.Log\n", 1)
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
                            onSearch = { query -> actions.onCareerDashboardAction("search-section", section.route + "|" + query) },
                            onOpen = { parent, id -> Log.i("FUTVERSE_NATIVE", "Compose open-detail parent=" + parent + " id=" + id); actions.onCareerDashboardAction("open-detail", parent + "|" + id) },
                            onNavigate = { route -> actions.onCareerDashboardAction("navigate", route) }
                        )
                    }
'''
    if h.count(anchor) != 1: raise SystemExit("Unknown native host section insertion point")
    h = h.replace(anchor, branch + anchor)
if "fun showCareerSection(route: String, json: String)" not in h:
    anchor = "    fun showCareerDashboard(json: String) {\n"
    method = '''    fun showCareerSection(route: String, json: String) {
        if (route !in setOf("competitions", "calendar", "clubs", "strength", "news", "statistics", "competition-detail", "club-detail")) return
        try {
            careerSection = CareerSectionUi.fromJson(route, json)
            screen = "career-section"
            visibility = VISIBLE
        } catch (error: Exception) {
            Log.e("FUTVERSE_NATIVE", "Failed to parse native section route=" + route + " bytes=" + json.length, error)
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
if "FUTVERSE_NATIVE" not in h:
    old_catch = """        } catch (_: Exception) {
            // Preserve the current native screen when a section payload is malformed.
        }
"""
    new_catch = """        } catch (error: Exception) {
            Log.e("FUTVERSE_NATIVE", "Failed to parse native section route=" + route + " bytes=" + json.length, error)
            // Preserve the current native screen when a section payload is malformed.
        }
"""
    if h.count(old_catch) != 1: raise SystemExit("Unknown native section parse handler for diagnostics")
    h = h.replace(old_catch, new_catch, 1)
host.write_text(h, encoding="utf-8")

activity = root / "android/app/src/main/java/com/futverse/app/MainActivity.java"
a = activity.read_text(encoding="utf-8")
if "onCareerSectionSnapshot(String route" not in a:
    anchor = '''        @JavascriptInterface
        public String getPendingRestoreSnapshot() { return pendingRestoreContents; }
'''
    bridge = '''        @JavascriptInterface
        public void onCareerSectionSnapshot(String route, String json) {
            if (route == null || json == null) {
                Log.w(TAG, "Native section payload missing route or JSON.");
                return;
            }
            Log.i(TAG, "Native section bridge received route=" + route + " bytes=" + json.length());
            if (json.length() > 250000) {
                Log.e(TAG, "Native section payload rejected by size guard route=" + route + " bytes=" + json.length());
                return;
            }
            if (!("competitions".equals(route) || "calendar".equals(route) || "clubs".equals(route) || "strength".equals(route) || "news".equals(route)
                    || "competition-detail".equals(route) || "club-detail".equals(route) || "statistics".equals(route))) return;
            runOnUiThread(() -> {
                if (nativeShell == null || webView == null || !pageReady) {
                    Log.w(TAG, "Native section bridge lost host readiness route=" + route);
                    return;
                }
                Log.i(TAG, "Native section dispatching to Compose route=" + route);
                webView.setAlpha(0f);
                nativeShell.showCareerSection(route, json);
            });
        }

'''
    if a.count(anchor) != 1: raise SystemExit("Unknown JavaScript bridge insertion point")
    a = a.replace(anchor, bridge + anchor)

if "Native section bridge received route=" not in a:
    old_guard = """            if (route == null || json == null || json.length() > 250000) return;
"""
    new_guard = """            if (route == null || json == null) {
                Log.w(TAG, "Native section payload missing route or JSON.");
                return;
            }
            Log.i(TAG, "Native section bridge received route=" + route + " bytes=" + json.length());
            if (json.length() > 250000) {
                Log.e(TAG, "Native section payload rejected by size guard route=" + route + " bytes=" + json.length());
                return;
            }
"""
    if a.count(old_guard) != 1: raise SystemExit("Unknown existing native section bridge guard")
    a = a.replace(old_guard, new_guard, 1)
    old_dispatch = """                if (nativeShell == null || webView == null || !pageReady) return;
                webView.setAlpha(0f);
                nativeShell.showCareerSection(route, json);
"""
    new_dispatch = """                if (nativeShell == null || webView == null || !pageReady) {
                    Log.w(TAG, "Native section bridge lost host readiness route=" + route);
                    return;
                }
                Log.i(TAG, "Native section dispatching to Compose route=" + route);
                webView.setAlpha(0f);
                nativeShell.showCareerSection(route, json);
"""
    if a.count(old_dispatch) != 1: raise SystemExit("Unknown existing native section bridge dispatcher")
    a = a.replace(old_dispatch, new_dispatch, 1)

start = a.find("    private void runNativeCareerDashboardAction(")
end = a.find("    private void showNativeCareerMenu()", start)
if start < 0 or end < 0: raise SystemExit("Unknown native career action methods")
replacement = '''    private void runNativeCareerDashboardAction(String action, String value) {
        Log.i("FUTVERSE_NATIVE", "Activity career action=" + action + " value=" + String.valueOf(value));
        WebView current = webView;
        if (current == null || !pageReady) {
            Log.w("FUTVERSE_NATIVE", "Activity career action ignored: WebView not ready.");
            return;
        }
        if ("simulate-all".equals(action)) {
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;api.action('simulate-all',null);return true;})()", result -> {
                if ("false".equals(result)) Toast.makeText(this, "Não foi possível simular a rodada.", Toast.LENGTH_LONG).show();
            });
            return;
        }
        if ("navigate".equals(action) && value != null && value.length() <= 32) {
            if (!("home".equals(value)||"calendar".equals(value)||"competitions".equals(value)||"clubs".equals(value)||"strength".equals(value)||"news".equals(value)||"statistics".equals(value))) return;
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('navigate'," + org.json.JSONObject.quote(value) + ");})()", null);
            return;
        }
        if ("search-section".equals(action) && value != null && value.length() <= 100) {
            int split=value.indexOf('|');
            if(split<1)return;
            String route=value.substring(0,split),query=value.substring(split+1);
            if(!("clubs".equals(route)||"competitions".equals(route)||"strength".equals(route)||"calendar".equals(route))||query.length()>80)return;
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('search-section'," + org.json.JSONObject.quote(route) + "," + org.json.JSONObject.quote(query) + ");})()", null);
            return;
        }
        if ("open-detail".equals(action) && value != null) {
            int split=value.indexOf('|');
            if(split<1||split>=value.length()-1)return;
            String parent=value.substring(0,split),entity=value.substring(split+1);
            if(!("clubs".equals(parent)||"competitions".equals(parent)||"strength".equals(parent))||entity.length()>160)return;
            current.evaluateJavascript("(function(){var api=window.FutverseNativeCareer;if(!api)return false;return api.action('open-detail'," + org.json.JSONObject.quote(parent) + "," + org.json.JSONObject.quote(entity) + ");})()", result ->
                Log.i("FUTVERSE_NATIVE", "JavaScript open-detail result=" + result + " parent=" + parent + " entity=" + entity));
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
