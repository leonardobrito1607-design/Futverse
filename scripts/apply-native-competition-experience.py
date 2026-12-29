#!/usr/bin/env python3
"""Structured native league standings, qualification zones and reliable system-back handling."""
from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else ".")
presentation=root/"android/app/src/main/java/com/futverse/app/presentation"
screen=presentation/"NativeCareerSectionScreen.kt"
source=screen.read_text(encoding="utf-8")
source=source.replace('"competition-detail" -> NativeCompetitionTable(data,onBack,onOpen)', '"competition-detail" -> NativeCompetitionTable(data,onBack,onOpen,onNavigate)')
old='data class CareerSectionRowUi(val id:String,val title:String,val subtitle:String,val tag:String,val detail:String)'
new='''data class CareerSectionRowUi(
 val id:String,val title:String,val subtitle:String,val tag:String,val detail:String,
 val position:Int=-1,val played:Int=-1,val wins:Int=-1,val draws:Int=-1,val losses:Int=-1,
 val goalsFor:Int=-1,val goalsAgainst:Int=-1,val points:Int=-1,val zone:String="",val scope:String="",val region:String="",val competitionType:String=""
)'''
if new not in source:
 if source.count(old)!=1: raise SystemExit("Unknown CareerSectionRowUi declaration")
 source=source.replace(old,new)
old='CareerSectionRowUi(item.optString("id"),item.optString("title"),item.optString("subtitle"),item.optString("tag"),item.optString("detail"))'
new='''CareerSectionRowUi(item.optString("id"),item.optString("title"),item.optString("subtitle"),item.optString("tag"),item.optString("detail"),
 item.optInt("position",-1),item.optInt("played",-1),item.optInt("wins",-1),item.optInt("draws",-1),item.optInt("losses",-1),
 item.optInt("goalsFor",-1),item.optInt("goalsAgainst",-1),item.optInt("points",-1),item.optString("zone"),item.optString("scope"),item.optString("region"),item.optString("competitionType"))'''
if new not in source:
 if source.count(old)!=1: raise SystemExit("Unknown CareerSectionRowUi JSON mapper")
 source=source.replace(old,new)
start=source.index("@Composable\nprivate fun NativeCompetitionTable(")
end=source.index("@Composable\nprivate fun NativeSeasonManagementPage(",start)
source=source[:start]+r'''@Composable
private fun NativeCompetitionTable(data:CareerSectionUi,onBack:()->Unit,onOpen:(String,String)->Unit,onNavigate:(String)->Unit) {
 val hasStandings=data.items.any { it.id.startsWith("table-") && it.position>0 }
 Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116),FutverseDesign.background,Color(0xFF030906)))).padding(horizontal=22.dp,vertical=12.dp)) {
  var showCompetitionInfo by remember { mutableStateOf(false) }
  Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
   Box {
    Button(onClick={showCompetitionInfo=true},colors=ButtonDefaults.buttonColors(containerColor=Color(0xFF173A25)),contentPadding=PaddingValues(horizontal=16.dp,vertical=8.dp),modifier=Modifier.height(42.dp)){Text("☰",fontSize=20.sp,fontWeight=FontWeight.Black)}
    DropdownMenu(expanded=showCompetitionInfo,onDismissRequest={showCompetitionInfo=false}){
     DropdownMenuItem(text={Text("GOLS E ESTATÍSTICAS")},onClick={showCompetitionInfo=false;onNavigate("statistics")})
     DropdownMenuItem(text={Text("NÚMEROS DA CARREIRA")},onClick={showCompetitionInfo=false;onNavigate("statistics")})
    }
   }
   Spacer(Modifier.width(10.dp))
   Column(Modifier.weight(1f)){
    Text("CAMPEONATO",color=FutverseDesign.accent,fontSize=8.sp,fontWeight=FontWeight.Black,letterSpacing=1.4.sp)
    Text(data.title,color=Color.White,fontSize=22.sp,fontWeight=FontWeight.Black,maxLines=1)
    Text(data.subtitle,color=FutverseDesign.textSecondary,fontSize=9.sp)
   }
   Text("TEMPORADA "+data.season.toString(),color=FutverseDesign.accent,fontSize=9.sp,fontWeight=FontWeight.Bold)
  }
  Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
   Button(onClick=onBack,colors=ButtonDefaults.buttonColors(containerColor=Color(0xFF246C38)),contentPadding=PaddingValues(horizontal=14.dp,vertical=7.dp),modifier=Modifier.height(34.dp)){Text("COMPETIÇÃO  ▾",fontSize=10.sp,fontWeight=FontWeight.Black)}
   Spacer(Modifier.weight(1f))
   Surface(color=Color(0xFF173A25),shape=RoundedCornerShape(8.dp)){Row(Modifier.padding(horizontal=12.dp,vertical=6.dp),verticalAlignment=Alignment.CenterVertically){
    Text(regionFlag(data.subtitle),fontSize=17.sp);Spacer(Modifier.width(6.dp));Text(data.total.toString()+" CLUBES",color=FutverseDesign.accent,fontSize=9.sp,fontWeight=FontWeight.Black)
   }}
  }
  Spacer(Modifier.height(12.dp))
  if(data.divisionTotal>1) {
   Row(Modifier.fillMaxWidth().background(Color(0xFF10251B),RoundedCornerShape(12.dp)).border(1.dp,Color(0xFF294735),RoundedCornerShape(12.dp)).padding(8.dp),verticalAlignment=Alignment.CenterVertically) {
    OutlinedButton(onClick={onOpen("competitions",data.previousCompetitionId)},enabled=data.previousCompetitionId.isNotBlank(),contentPadding=PaddingValues(horizontal=12.dp,vertical=7.dp)){Text("↑ ANTERIOR",fontSize=9.sp,fontWeight=FontWeight.Black)}
    Column(Modifier.weight(1f),horizontalAlignment=Alignment.CenterHorizontally){
     Text(data.divisionCountry.uppercase(),color=FutverseDesign.textSecondary,fontSize=8.sp,fontWeight=FontWeight.Bold)
     Text((data.divisionIndex+1).toString()+"ª DIVISÃO / "+data.divisionTotal.toString(),color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Black)
    }
    Button(onClick={onOpen("competitions",data.nextCompetitionId)},enabled=data.nextCompetitionId.isNotBlank(),colors=ButtonDefaults.buttonColors(containerColor=FutverseDesign.accent,contentColor=FutverseDesign.background),contentPadding=PaddingValues(horizontal=12.dp,vertical=7.dp)){Text("PRÓXIMA ↓",fontSize=9.sp,fontWeight=FontWeight.Black)}
   }
   Spacer(Modifier.height(10.dp))
  }
  if(hasStandings) NativeCompetitionStandingsTable(data.items,Modifier.weight(1f).fillMaxWidth())
  else {
   Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
    Text("FASES E RESULTADOS",color=FutverseDesign.accent,fontSize=11.sp,fontWeight=FontWeight.Black,letterSpacing=1.sp)
    Spacer(Modifier.weight(1f));Text(data.items.size.toString()+" registros",color=FutverseDesign.textMuted,fontSize=9.sp)
   }
   if(data.items.isEmpty()) Box(Modifier.weight(1f).fillMaxWidth(),contentAlignment=Alignment.Center){Column(horizontalAlignment=Alignment.CenterHorizontally){
    Text("🏆",fontSize=36.sp);Text("A competição ainda não começou",color=Color.White,fontSize=15.sp,fontWeight=FontWeight.Bold)
    Text("Os resultados aparecerão aqui conforme a temporada avançar.",color=FutverseDesign.textSecondary,fontSize=10.sp)
   }} else LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(7.dp),contentPadding=PaddingValues(vertical=8.dp)){
    items(data.items,key={it.id}){row->Row(Modifier.fillMaxWidth().background(Color(0xFF10251B),RoundedCornerShape(10.dp)).border(1.dp,Color(0xFF294735),RoundedCornerShape(10.dp)).padding(13.dp),verticalAlignment=Alignment.CenterVertically){
     Column(Modifier.weight(1f)){Text(row.title,color=Color.White,fontSize=13.sp,fontWeight=FontWeight.Black);Text(row.subtitle,color=FutverseDesign.textSecondary,fontSize=10.sp)}
     Text(row.tag,color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Bold)
    }}
   }
  }
 }
}

''' + source[end:]
screen.write_text(source,encoding="utf-8")
table=presentation/"NativeCompetitionStandingsTable.kt"
table.write_text(r'''package com.futverse.app.presentation
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
private val TableBg=Color(0xFF07140D)
private val TablePanel=Color(0xFF10251B)
private val TableAlt=Color(0xFF0C1D14)
private val TableLine=Color(0xFF294735)
private val TableText=Color(0xFFF2F8F2)
private val TableMuted=Color(0xFF9BB1A1)
private val TableLime=Color(0xFFC8F36A)
private fun zoneColor(zone:String):Color=when(zone){
 "zone-intl-primary"->Color(0xFF318CE7)
 "zone-intl-secondary","zone-intl-europa"->Color(0xFFE6B93F)
 "zone-brazil-secondary","zone-intl-conference"->Color(0xFF35B66A)
 "zone-promotion-playoff","zone-relegation-playoff"->Color(0xFF33443A)
 "zone-direct-promotion"->Color(0xFF9BCB54)
 "zone-direct-relegation"->Color(0xFFE35B5B)
 else->Color.Transparent
}
private fun zoneLabel(zone:String,region:String):String=when(zone){
 "zone-intl-primary"->if(region=="Brasil")"Libertadores" else if(region=="Europa")"Champions League" else "Vaga continental principal"
 "zone-intl-secondary"->if(region=="Brasil")"Pré-Libertadores" else "Vaga continental secundária"
 "zone-intl-europa"->"Europa League"
 "zone-intl-conference"->"Conference League"
 "zone-brazil-secondary"->"Sul-Americana"
 "zone-promotion-playoff"->"Playoff"
 "zone-relegation-playoff"->"Play-out"
 "zone-direct-promotion"->"Acesso"
 "zone-direct-relegation"->"Rebaixamento"
 else->""
}
@Composable
fun NativeCompetitionStandingsTable(rows:List<CareerSectionRowUi>,modifier:Modifier=Modifier){
 val ordered=rows.filter{it.position>0}.sortedBy{it.position}
 val zones=ordered.map{it.zone}.filter{it.isNotBlank()}.distinct()
 val competitionRegion=ordered.firstOrNull()?.region.orEmpty()
 Column(modifier.background(TableBg,RoundedCornerShape(14.dp)).border(1.dp,TableLine,RoundedCornerShape(14.dp))){
  Row(Modifier.fillMaxWidth().background(Color(0xFF173A25),RoundedCornerShape(topStart=14.dp,topEnd=14.dp)).padding(horizontal=14.dp,vertical=11.dp),verticalAlignment=Alignment.CenterVertically){
   Column(Modifier.weight(1f)){Text("CLASSIFICAÇÃO",color=TableText,fontSize=14.sp,fontWeight=FontWeight.Black,letterSpacing=1.2.sp);Text("Posição • desempenho • pontuação",color=TableMuted,fontSize=9.sp)}
   Text("PONTOS",color=TableLime,fontSize=9.sp,fontWeight=FontWeight.Black)
  }
  Row(Modifier.fillMaxWidth().background(Color(0xFF0D2116)).padding(horizontal=10.dp,vertical=8.dp),verticalAlignment=Alignment.CenterVertically){
   Head("#",36.dp);Box(Modifier.weight(1f),contentAlignment=Alignment.CenterStart){Text("CLUBE",color=TableMuted,fontSize=8.sp,fontWeight=FontWeight.Black)};Head("PJ",48.dp);Head("V",42.dp);Head("E",42.dp);Head("D",42.dp);Head("GP",48.dp);Head("GC",48.dp);Head("SG",48.dp);Head("PTS",58.dp,Alignment.CenterHorizontally,TableLime)
  }
  LazyColumn(Modifier.weight(1f).fillMaxWidth().heightIn(min=90.dp),verticalArrangement=Arrangement.spacedBy(2.dp),contentPadding=PaddingValues(horizontal=6.dp,vertical=5.dp)){
   items(ordered,key={it.id}){item->
    val accent=zoneColor(item.zone)
    Row(Modifier.fillMaxWidth().background(if(item.position%2==0)TableAlt else TablePanel,RoundedCornerShape(7.dp)).border(1.dp,if(accent==Color.Transparent)Color.Transparent else accent.copy(alpha=.65f),RoundedCornerShape(7.dp)).padding(vertical=8.dp,horizontal=3.dp),verticalAlignment=Alignment.CenterVertically){
     Box(Modifier.width(36.dp),contentAlignment=Alignment.Center){Surface(color=if(accent==Color.Transparent)Color(0xFF20372A)else accent,shape=RoundedCornerShape(6.dp)){Text(item.position.toString(),Modifier.padding(horizontal=6.dp,vertical=4.dp),color=if(item.zone=="zone-intl-primary"||item.zone=="zone-direct-relegation")Color.White else Color(0xFF06120A),fontSize=10.sp,fontWeight=FontWeight.Black)}}
     Row(Modifier.weight(1f).padding(start=6.dp),verticalAlignment=Alignment.CenterVertically){
      Surface(color=Color(0xFF294735),shape=RoundedCornerShape(50),modifier=Modifier.size(23.dp)){Box(contentAlignment=Alignment.Center){Text(item.title.substringAfter(". ",item.title).take(2).uppercase(),color=TableText,fontSize=7.sp,fontWeight=FontWeight.Black)}}
      Spacer(Modifier.width(6.dp));Text(item.title.substringAfter(". ",item.title),color=TableText,fontSize=10.sp,fontWeight=FontWeight.SemiBold,maxLines=1)
     }
     Cell(item.played,48.dp);Cell(item.wins,42.dp);Cell(item.draws,42.dp);Cell(item.losses,42.dp);Cell(item.goalsFor,48.dp);Cell(item.goalsAgainst,48.dp)
     Cell(item.goalsFor-item.goalsAgainst,48.dp,if(item.goalsFor>=item.goalsAgainst)TableLime else Color(0xFFE69A75))
     Cell(item.points,58.dp,TableLime,true)
    }
   }
  }
  if(zones.isNotEmpty())Column(Modifier.fillMaxWidth().background(Color(0xFF0D2116)).padding(horizontal=12.dp,vertical=9.dp),verticalArrangement=Arrangement.spacedBy(6.dp)){
   Text("ZONAS DA COMPETIÇÃO",color=TableMuted,fontSize=8.sp,fontWeight=FontWeight.Black,letterSpacing=1.sp)
   Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(12.dp),verticalAlignment=Alignment.CenterVertically){
    zones.forEach{zone->Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(4.dp)){
     Box(Modifier.size(8.dp).background(zoneColor(zone),RoundedCornerShape(3.dp)));Text(zoneLabel(zone,competitionRegion),color=TableMuted,fontSize=8.sp)
    }}
   }
  }
 }
}
@Composable private fun Head(label:String,width:androidx.compose.ui.unit.Dp,align:Alignment.Horizontal=Alignment.CenterHorizontally,color:Color=TableMuted){
 Box(Modifier.width(width),contentAlignment=Alignment.Center){Text(label,color=color,fontSize=8.sp,fontWeight=FontWeight.Black,textAlign=TextAlign.Center,maxLines=1)}
}
@Composable private fun Cell(value:Int,width:androidx.compose.ui.unit.Dp,color:Color=TableText,bold:Boolean=false){
 Box(Modifier.width(width),contentAlignment=Alignment.Center){Text(value.toString(),color=color,fontSize=9.sp,fontWeight=if(bold)FontWeight.Black else FontWeight.Medium,textAlign=TextAlign.Center)}
}
''',encoding="utf-8")
pwa=root/"pwa/index.html"
html=pwa.read_text(encoding="utf-8")
oldrow="""          id:'table-'+row.name,title:(index+1)+'. '+row.name,
          subtitle:row.p+' J • '+row.w+' V • '+row.d+' E • '+row.l+' D',
          tag:row.pts+' pts',detail:row.gf+' GP • '+row.ga+' GC'
"""
newrow="""          id:'table-'+row.name,title:(index+1)+'. '+row.name,
          subtitle:row.p+' J • '+row.w+' V • '+row.d+' E • '+row.l+' D',
          tag:row.pts+' pts',detail:row.gf+' GP • '+row.ga+' GC',
          position:index+1,played:row.p,wins:row.w,draws:row.d,losses:row.l,
          goalsFor:row.gf,goalsAgainst:row.ga,points:row.pts,zone:zoneForPosition(comp,index+1,row.name),region:comp.region
"""
if newrow not in html:
 if oldrow in html and html.count(oldrow)==1:
  html=html.replace(oldrow,newrow)
 else:
  marker="id:'table-'+row.name"
  start=html.find(marker)
  if start<0: raise SystemExit("Unknown league standings snapshot row: table row marker missing")
  block_end=html.find("}",start)
  if block_end<0: raise SystemExit("Unknown league standings snapshot row: row object is not closed")
  block=html[start:block_end]
  if "position:" not in block:
   detail_line=block.rfind("detail:")
   if detail_line<0: raise SystemExit("Unknown league standings snapshot row: detail field missing")
   line_end=html.find("\n",detail_line)
   if line_end<0 or line_end>block_end: line_end=block_end
   line=html[detail_line:line_end].rstrip()
   if not line.endswith(","): html=html[:line_end]+","+html[line_end:]
   insert="\n          position:index+1,played:row.p,wins:row.w,draws:row.d,losses:row.l,\n          goalsFor:row.gf,goalsAgainst:row.ga,points:row.pts,zone:zoneForPosition(comp,index+1,row.name),region:comp.region"
   html=html[:line_end+ (0 if line.endswith(",") else 1)]+insert+html[line_end+(0 if line.endswith(",") else 1):]
pwa.write_text(html,encoding="utf-8")
print("Competition experience updated.")


# Rebuild the competition hub as a clear, native hierarchy: competition family -> country -> tournament.
hub_start=source.index("@Composable\nprivate fun NativeCompetitionHub(")
hub_end=source.index("private fun regionFlag(",hub_start)
hub=r'''@Composable
private fun NativeCompetitionHub(data:CareerSectionUi,onBack:()->Unit,onSearch:(String)->Unit,onOpen:(String,String)->Unit) {
 val tabs=listOf("NACIONAIS","INTERNACIONAIS","INTERCONTINENTAIS")
 var selectedTab by remember { mutableStateOf(NativeCompetitionNavigationState.activeTab) }
 var selectedCountry by remember { mutableStateOf(NativeCompetitionNavigationState.selectedCountry) }
 var category by remember { mutableStateOf(NativeCompetitionNavigationState.category) }
 val national=data.items.filter{it.scope=="national"||it.scope=="state"}
 val countries=data.items.filter{it.scope=="country"}.map{it.region}.filter{it.isNotBlank()}.distinct().sorted()
 val currentRows=when(selectedTab){
  "NACIONAIS"->if(selectedCountry==null) emptyList() else national.filter{it.region==selectedCountry&&(if(selectedCountry=="Brasil"&&category=="ESTADUAIS")it.scope=="state" else it.scope=="national")}
  "INTERCONTINENTAIS"->data.items.filter{it.scope=="intercontinental"}
  else->data.items.filter{it.scope=="international"}
 }
 Column(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0B2116),FutverseDesign.background,Color(0xFF030906)))).padding(horizontal=24.dp,vertical=14.dp)){
  Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
   Column(Modifier.weight(1f)){
    Text("FUTVERSE  /  COMPETIÇÕES",color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Black,letterSpacing=1.5.sp)
    Text("Central de competições",color=Color.White,fontSize=25.sp,fontWeight=FontWeight.Black)
    Text("Escolha onde disputar sua próxima temporada.",color=FutverseDesign.textSecondary,fontSize=10.sp)
   }
   TextButton(onClick=onBack){Text("← VOLTAR",color=Color.White)}
  }
  Spacer(Modifier.height(14.dp))
  Row(Modifier.fillMaxWidth().background(Color(0xFF0C1D14),RoundedCornerShape(12.dp)).padding(5.dp),horizontalArrangement=Arrangement.spacedBy(4.dp)){
   tabs.forEach{tab->Surface(color=if(selectedTab==tab)FutverseDesign.accent else Color.Transparent,shape=RoundedCornerShape(8.dp),modifier=Modifier.weight(1f).clickable{selectedTab=tab;NativeCompetitionNavigationState.activeTab=tab;if(tab!="NACIONAIS"){selectedCountry=null;NativeCompetitionNavigationState.selectedCountry=null}}){
    Box(Modifier.padding(vertical=11.dp),contentAlignment=Alignment.Center){Text(tab,color=if(selectedTab==tab)Color(0xFF07130A)else FutverseDesign.textSecondary,fontSize=9.sp,fontWeight=FontWeight.Black)}
   }}
  }
  Spacer(Modifier.height(12.dp))
  if(selectedTab=="NACIONAIS"&&selectedCountry==null){
   Text("COMPETIÇÕES NACIONAIS",color=FutverseDesign.accent,fontSize=11.sp,fontWeight=FontWeight.Black,letterSpacing=1.sp)
   Text("Selecione um país para ver suas ligas, copas e divisões.",color=FutverseDesign.textSecondary,fontSize=10.sp)
   LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(8.dp),contentPadding=PaddingValues(vertical=10.dp)){
    items(countries){country->
     val rows=national.filter{it.region==country}
     val leagues=rows.count{it.scope=="national"&&it.competitionType=="league"}
     val cups=rows.count{it.scope=="national"&&it.competitionType=="cup"}
     val states=rows.count{it.scope=="state"}
     Row(Modifier.fillMaxWidth().background(Brush.linearGradient(listOf(Color(0xFF1B432C),Color(0xFF10251B))),RoundedCornerShape(12.dp)).border(1.dp,Color(0xFF294735),RoundedCornerShape(12.dp)).clickable{selectedCountry=country;NativeCompetitionNavigationState.selectedCountry=country;category="LIGAS";NativeCompetitionNavigationState.category="LIGAS"}.padding(15.dp),verticalAlignment=Alignment.CenterVertically){
      Text(regionFlag(country),fontSize=27.sp);Spacer(Modifier.width(14.dp))
      Column(Modifier.weight(1f)){Text(country,color=Color.White,fontSize=15.sp,fontWeight=FontWeight.Black);Text("$leagues ligas  •  $cups copas"+if(states>0)"  •  $states estaduais" else "",color=FutverseDesign.textSecondary,fontSize=10.sp)}
      Text("ABRIR  ›",color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Black)
     }
    }
   }
  }else if(selectedTab=="NACIONAIS"&&selectedCountry!=null){
   Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
    TextButton(onClick={selectedCountry=null;NativeCompetitionNavigationState.selectedCountry=null}){Text("‹ TODOS OS PAÍSES",color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Black)}
    Spacer(Modifier.weight(1f));Text(regionFlag(selectedCountry!!)+"  "+selectedCountry!!.uppercase(),color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Black)
   }
   val categories=if(selectedCountry=="Brasil")listOf("LIGAS","COPAS","ESTADUAIS") else listOf("LIGAS","COPAS")
   Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(7.dp)){
    categories.forEach{item->Surface(color=if(category==item)FutverseDesign.accent else Color(0xFF173A25),shape=RoundedCornerShape(9.dp),modifier=Modifier.clickable{category=item;NativeCompetitionNavigationState.category=item}){
     Text(item,color=if(category==item)Color(0xFF07130A)else Color.White,fontSize=9.sp,fontWeight=FontWeight.Black,modifier=Modifier.padding(horizontal=13.dp,vertical=10.dp))
    }}
   }
   val rows=when{
    selectedCountry=="Brasil"&&category=="ESTADUAIS"->currentRows.filter{it.scope=="state"}
    else->currentRows.filter{it.scope=="national"&&it.competitionType==(if(category=="COPAS")"cup" else "league")}
   }
   LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(7.dp),contentPadding=PaddingValues(vertical=10.dp)){
    items(rows,key={it.id}){row->CompetitionChoiceCard(row){onOpen("competitions",row.id)}}
   }
  }else{
   Text(if(selectedTab=="INTERCONTINENTAIS")"TORNEIOS INTERCONTINENTAIS" else "TORNEIOS INTERNACIONAIS",color=FutverseDesign.accent,fontSize=11.sp,fontWeight=FontWeight.Black,letterSpacing=1.sp)
   Text("Competições organizadas por região e confederação.",color=FutverseDesign.textSecondary,fontSize=10.sp)
   val grouped=currentRows.groupBy{it.region}.toSortedMap()
   LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(10.dp),contentPadding=PaddingValues(vertical=10.dp)){
    grouped.forEach{(region,rows)->
     item(key="header-$region"){Text(region.uppercase(),color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Black,modifier=Modifier.padding(top=5.dp))}
     items(rows,key={it.id}){row->CompetitionChoiceCard(row){onOpen("competitions",row.id)}}
    }
   }
  }
 }
}

private object NativeCompetitionNavigationState {
 var activeTab by mutableStateOf("NACIONAIS")
 var selectedCountry by mutableStateOf<String?>(null)
 var category by mutableStateOf("LIGAS E COPAS")
}

@Composable
private fun CompetitionChoiceCard(row:CareerSectionRowUi,onClick:()->Unit){
 Row(Modifier.fillMaxWidth().background(Brush.linearGradient(listOf(Color(0xFF1B432C),Color(0xFF10251B))),RoundedCornerShape(11.dp)).border(1.dp,Color(0xFF294735),RoundedCornerShape(11.dp)).clickable(onClick=onClick).padding(13.dp),verticalAlignment=Alignment.CenterVertically){
  Text(regionFlag(row.region),fontSize=23.sp);Spacer(Modifier.width(12.dp))
  Column(Modifier.weight(1f)){
   Text(row.title,color=Color.White,fontSize=13.sp,fontWeight=FontWeight.Black)
   Text((if(row.competitionType=="league")"LIGA" else "COPA")+"  •  "+row.tag,color=FutverseDesign.accent,fontSize=9.sp,fontWeight=FontWeight.Bold)
   Text(row.detail,color=FutverseDesign.textSecondary,fontSize=9.sp)
  }
  Text("ABRIR  ›",color=FutverseDesign.accent,fontSize=9.sp,fontWeight=FontWeight.Black)
 }
}

'''
source=source[:hub_start]+hub+source[hub_end:]
screen.write_text(source,encoding="utf-8")
# The legacy simulator remains the source of truth for whether a tournament is domestic or international.
pwa=root/"pwa/index.html"
html=pwa.read_text(encoding="utf-8")
# The native career-section generator already enriches this mapper with registered countries.
# Preserve that metadata and refine only the state-competition classification.
legacy_old="""        return {id:c.id,title:competitionDisplayName(c),subtitle:c.region+' • '+(c.type==='league'?'Liga':'Copa'),
          tag:c.teams.length+' clubes',detail:progress};
"""
legacy_new="""        const scope=registeredCountries.has(c.region)?(c.kind==='state'?'state':'national'):(/intercontinental|world|fifa/i.test(c.region+' '+String(c.name||''))?'intercontinental':'international');
        return {id:c.id,title:competitionDisplayName(c),subtitle:c.region+' • '+(c.type==='league'?'Liga':'Copa'),
          tag:c.teams.length+' clubes',detail:progress,scope,region:c.region,competitionType:c.type};
"""
modern_scope_old="""        const inferredScope=registeredCountries.has(region)?'national':(/intercontinental|world|fifa/i.test(region+' '+String(c.name||''))?'intercontinental':'international');
"""
modern_scope_new="""        const inferredScope=c.kind==='state'?'state':(registeredCountries.has(region)?'national':(/intercontinental|world|fifa/i.test(region+' '+String(c.name||''))?'intercontinental':'international'));
"""
if modern_scope_new not in html:
 if modern_scope_old in html:
  html=html.replace(modern_scope_old,modern_scope_new,1)
 elif legacy_old in html:
  html=html.replace(legacy_old,legacy_new,1)
 elif "scope:inferredScope,region,competitionType:c.type" not in html and "scope,region:c.region,competitionType:c.type" not in html:
  # Reconstructed V16 sources may contain the original competition mapper without
  # either newer formatting. Patch only that mapper, preserving the simulator logic.
  anchor="else if(route==='competitions'){"
  comp_start=html.find(anchor)
  if comp_start<0: raise SystemExit("Unknown competition snapshot row: competitions route missing")
  comp_end=html.find("}else if(route==='calendar'){",comp_start)
  if comp_end<0: raise SystemExit("Unknown competition snapshot row: calendar boundary missing")
  block=html[comp_start:comp_end]
  rows_anchor="const rows=competitions.map(c=>{"
  if rows_anchor not in block: raise SystemExit("Unknown competition snapshot row: competition collection mapper missing")
  if "const registeredCountries=" not in block:
   block=block.replace(rows_anchor,"const registeredCountries=new Set(globalClubDirectory().map(club=>String(club.country||'').trim()).filter(Boolean));\n      "+rows_anchor,1)
  if "const inferredScope=" not in block:
   block=block.replace(rows_anchor,rows_anchor+"\n        const region=String(c.region||'').trim();\n        const inferredScope=c.kind==='state'?'state':(registeredCountries.has(region)?'national':(/intercontinental|world|fifa/i.test(region+' '+String(c.name||''))?'intercontinental':'international'));",1)
  if "scope:inferredScope" not in block and "scope,region:c.region" not in block:
   if "detail:progress" not in block: raise SystemExit("Unknown competition snapshot row: progress field missing")
   block=block.replace("detail:progress","detail:progress,scope:inferredScope,region,competitionType:c.type",1)
  html=html[:comp_start]+block+html[comp_end:]
stats_old="""      items=[
        {id:'clubs',title:'Clubes cadastrados',subtitle:'Clubes presentes no universo desta carreira',tag:String(directory.length),detail:'Diretório atual'},
"""
stats_new="""      const scorerRows=Object.entries(state.scorers||{}).map(([name,goals])=>({name,goals:Number(goals)||0})).filter(row=>row.goals>0).sort((a,b)=>b.goals-a.goals||a.name.localeCompare(b.name)).slice(0,30);
      items=[
        {id:'scorers-heading',title:'GOLS POR CLUBE',subtitle:'Gols contabilizados por clube • somados entre competições',tag:'TOP 30',detail:'O simulador ainda não registra autores individuais de cada gol.'},
        ...scorerRows.map((row,index)=>({id:'scorer-'+index,title:(index+1)+'. '+row.name,subtitle:'Gols marcados na carreira',tag:String(row.goals),detail:'Gols do clube'})),
        {id:'clubs',title:'Clubes cadastrados',subtitle:'Clubes presentes no universo desta carreira',tag:String(directory.length),detail:'Diretório atual'},
"""
if stats_new not in html:
 if html.count(stats_old)!=1: raise SystemExit("Unknown statistics snapshot insertion point")
 html=html.replace(stats_old,stats_new)

pwa.write_text(html,encoding="utf-8")
