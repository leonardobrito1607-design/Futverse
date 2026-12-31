#!/usr/bin/env python3
"""Expose the existing Futverse crest catalog to native Compose screens."""
from pathlib import Path
import json
import re
import sys
import unicodedata

root=Path(sys.argv[1] if len(sys.argv)>1 else ".")
catalog_path=Path(__file__).resolve().parents[1]/"assets"/"football-logo-catalog.json"
external_catalog={}
ambiguous_name_keys={"liverpool","nacional","inter","portuguesa","racing","united","real","barcelona","riverplate","america","deportivo","universidad","central","atletico","vitoria","santos","botafogo","sport","athletic"}
if catalog_path.exists():
    payload=json.loads(catalog_path.read_text(encoding="utf-8"))
    for item in payload.get("items",[]):
        name=str(item.get("name",""))
        url=str(item.get("url",""))
        key=re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFD",name).encode("ascii","ignore").decode("ascii").lower())
        if key and key not in ambiguous_name_keys and url.startswith("https://") and key not in external_catalog:
            external_catalog[key]=url
helpers=r"""
  function nativeOfflineBadgeHash(value){
    let hash=2166136261;
    for(const ch of String(value||'')){hash^=ch.codePointAt(0);hash=Math.imul(hash,16777619);}
    return (hash>>>0).toString(16).padStart(8,'0');
  }
  function nativeClubBadgeSnapshot(name, competitionId=''){
    const key=normalizeName(String(name||''));
    const override=competitionId ? (clubLogoCompetitionOverrides?.[competitionId+':'+key]||'') : '';
    // Catalog PNG URLs are matched to normalized club identities; they only fill missing catalog entries.
    const verifiedFanSourceClubLogos={
      slovanbratislava:'https://assets.football-logos.cc/logos/slovakia/256x256/s-bratislava.dd35f4ab.png',
      astonvilla:'https://assets.football-logos.cc/logos/england/256x256/aston-villa.07a2646c.png',
      realmadrid:'https://assets.football-logos.cc/logos/spain/256x256/real-madrid.5ce15611.png',
      benfica:'https://assets.football-logos.cc/logos/portugal/256x256/benfica.3e4d3034.png',
      bayernmunchen:'https://assets.football-logos.cc/logos/germany/256x256/bayern-munchen.6c38f13a.png',
      bayernmnchen:'https://assets.football-logos.cc/logos/germany/256x256/bayern-munchen.6c38f13a.png',
      sabah:'https://assets.football-logos.cc/logos/azerbaijan/256x256/sabah.020bde4e.png',
      ferencvaros:'https://assets.football-logos.cc/logos/hungary/256x256/ferencvaros.750030f0.png',
      dinamozagreb:'https://assets.football-logos.cc/logos/croatia/256x256/dinamo-zagreb.3e622a37.png',
      hapoelbeersheva:'https://assets.football-logos.cc/logos/israel/256x256/hapoel-beer-sheva.fd4d9b31.png',
      liverpool:'https://assets.football-logos.cc/logos/england/256x256/liverpool.99c48ae3.png',
      liverpooluruguai:'https://assets.football-logos.cc/logos/uruguay/256x256/liverpool.63811610.png',
      liverpoolfcinglaterra:'https://assets.football-logos.cc/logos/england/256x256/liverpool.99c48ae3.png',
      amazonas:'https://assets.football-logos.cc/logos/brazil/256x256/amazonas.c47d0b8c.png',
      americamg:'https://assets.football-logos.cc/logos/brazil/256x256/america-mineiro.c851fba8.png',
      americaminerio:'https://assets.football-logos.cc/logos/brazil/256x256/america-mineiro.c851fba8.png',
      athletic:'https://assets.football-logos.cc/logos/brazil/256x256/athletic.c4c0b466.png',
      athleticmg:'https://assets.football-logos.cc/logos/brazil/256x256/athletic.c4c0b466.png',
      athleticopr:'https://assets.football-logos.cc/logos/brazil/256x256/athletico-paranaense.15469cc7.png',
      athleticoparanaense:'https://assets.football-logos.cc/logos/brazil/256x256/athletico-paranaense.15469cc7.png',
      atleticogoianiense:'https://assets.football-logos.cc/logos/brazil/256x256/atletico-goianiense.4eadd950.png',
      atleticogo:'https://assets.football-logos.cc/logos/brazil/256x256/atletico-goianiense.4eadd950.png',
      atleticomg:'https://assets.football-logos.cc/logos/brazil/256x256/atletico-mineiro.c5c81922.png',
      atleticomineiro:'https://assets.football-logos.cc/logos/brazil/256x256/atletico-mineiro.c5c81922.png',
      avai:'https://assets.football-logos.cc/logos/brazil/256x256/avai.cdb69a77.png',
      bahia:'https://assets.football-logos.cc/logos/brazil/256x256/bahia.ac6d69f5.png',
      botafogo:'https://assets.football-logos.cc/logos/brazil/256x256/botafogo.e439f7a4.png',
      botafogofr:'https://assets.football-logos.cc/logos/brazil/256x256/botafogo.e439f7a4.png',
      botafogosp:'https://assets.football-logos.cc/logos/brazil/256x256/botafogo-sp.50f2da52.png',
      ceara:'https://assets.football-logos.cc/logos/brazil/256x256/ceara.ea9d0cdd.png',
      chapecoense:'https://assets.football-logos.cc/logos/brazil/256x256/chapecoense.7256ba28.png',
      crb:'https://assets.football-logos.cc/logos/brazil/256x256/crb.f44e564b.png',
      remo:'https://assets.football-logos.cc/logos/brazil/256x256/clube-do-remo.b65728ef.png',
      clubedoremo:'https://assets.football-logos.cc/logos/brazil/256x256/clube-do-remo.b65728ef.png',
      corinthians:'https://assets.football-logos.cc/logos/brazil/256x256/corinthians.c51ae739.png',
      coritiba:'https://assets.football-logos.cc/logos/brazil/256x256/coritiba.6d282e13.png',
      criciuma:'https://assets.football-logos.cc/logos/brazil/256x256/criciuma.d06aa52e.png',
      cruzeiro:'https://assets.football-logos.cc/logos/brazil/256x256/cruzeiro.6c188ab8.png',
      cuiaba:'https://assets.football-logos.cc/logos/brazil/256x256/cuiaba.2ff467a8.png',
      ferroviaria:'https://assets.football-logos.cc/logos/brazil/256x256/ferroviaria.5b66a085.png',
      fluminense:'https://assets.football-logos.cc/logos/brazil/256x256/fluminense.118d8b5e.png',
      fortaleza:'https://assets.football-logos.cc/logos/brazil/256x256/fortaleza.5f34e5ff.png',
      goias:'https://assets.football-logos.cc/logos/brazil/256x256/goias.e5a0bc09.png',
      gremio:'https://assets.football-logos.cc/logos/brazil/256x256/gremio.d252cec9.png',
      gremionovorizontino:'https://assets.football-logos.cc/logos/brazil/256x256/novorizontino.689cca10.png',
      novorizontino:'https://assets.football-logos.cc/logos/brazil/256x256/novorizontino.689cca10.png',
      internacional:'https://assets.football-logos.cc/logos/brazil/256x256/internacional.82f72a2f.png',
      juventude:'https://assets.football-logos.cc/logos/brazil/256x256/juventude.fe8abf7c.png',
      mirassol:'https://assets.football-logos.cc/logos/brazil/256x256/mirassol.3da1a222.png',
      operarioferroviario:'https://assets.football-logos.cc/logos/brazil/256x256/operario-ferroviario.9fc8aa8a.png',
      palmeiras:'https://assets.football-logos.cc/logos/brazil/256x256/palmeiras.9ab1d558.png',
      paysandu:'https://assets.football-logos.cc/logos/brazil/256x256/paysandu.d4c75168.png',
      bragantino:'https://assets.football-logos.cc/logos/brazil/256x256/rb-bragantino.58ea7195.png',
      rbbragantino:'https://assets.football-logos.cc/logos/brazil/256x256/rb-bragantino.58ea7195.png',
      santos:'https://assets.football-logos.cc/logos/brazil/256x256/santos.5ea20e58.png',
      santosfc:'https://assets.football-logos.cc/logos/brazil/256x256/santos.5ea20e58.png',
      saopaulo:'https://assets.football-logos.cc/logos/brazil/256x256/sao-paulo.468eaeb3.png',
      sport:'https://assets.football-logos.cc/logos/brazil/256x256/sport-recife.42103cc4.png',
      sportrecife:'https://assets.football-logos.cc/logos/brazil/256x256/sport-recife.42103cc4.png',
      vasco:'https://assets.football-logos.cc/logos/brazil/256x256/vasco-da-gama.74746cfd.png',
      vascodagama:'https://assets.football-logos.cc/logos/brazil/256x256/vasco-da-gama.74746cfd.png',
      vilanova:'https://assets.football-logos.cc/logos/brazil/256x256/vila-nova.cbb31747.png',
      vitoria:'https://assets.football-logos.cc/logos/brazil/256x256/vitoria.227522d4.png',
      voltaredonda:'https://assets.football-logos.cc/logos/brazil/256x256/volta-redonda.957c0ec2.png'
    };
    for(const [clubKey,url] of Object.entries(verifiedFanSourceClubLogos)){
      if(!clubLogoIndex[clubKey])clubLogoIndex[clubKey]=url;
    }
    if(!clubLogoIndex[key]&&externalClubLogoCatalog[key])clubLogoIndex[key]=externalClubLogoCatalog[key];
    const primary=override||clubLogoIndex[key]||'';
    const backup=clubLogoBackupIndex[key]||'';
    const legacyFallback=clubFallbackBadge(String(name||''));
    const imageUrl=/^https?:\/\//i.test(primary)?primary:(/^https?:\/\//i.test(backup)?backup:'');
    const imageBackupUrl=imageUrl&&imageUrl===primary&&backup&&backup!==primary&&/^https?:\/\//i.test(backup)?backup:'';
    const imageAsset=/^club-fallbacks\/[a-f0-9]+\.png$/i.test(legacyFallback)?legacyFallback:'club-offline-fallbacks/'+nativeOfflineBadgeHash(key)+'.png';
    return {imageUrl,imageBackupUrl,imageAsset,imageLabel:String(name||''),imageKind:imageUrl?'club-image-source':'futverse-nonofficial-club-art'};
  }
  function nativeCompetitionBadgeSnapshot(comp){
    if(!comp)return {imageUrl:'',imageBackupUrl:'',imageAsset:'',imageLabel:'',imageKind:'generic-fallback'};
    const verifiedCompetitionMarkSources={
      brA:'https://assets.football-logos.cc/logos/brazil/256x256/brazilian-serie-a.f6ec92f8.png',
      brB:'https://assets.football-logos.cc/logos/brazil/256x256/brazilian-serie-b.d3b0aafc.png',
      copa_brasil:'https://assets.football-logos.cc/logos/brazil/256x256/copa-do-brasil.7306a59b.png',
      ucl:'https://assets.football-logos.cc/logos/tournaments/256x256/uefa-champions-league.9cf50c73.png',
      uel:'https://assets.football-logos.cc/logos/tournaments/256x256/uefa-europa-league.b9b0820b.png',
      uecl:'https://assets.football-logos.cc/logos/tournaments/256x256/uefa-conference-league.da91e9a1.png',
      liberta:'https://assets.football-logos.cc/logos/tournaments/256x256/conmebol-libertadores.e25a1311.png',
      copa_del_rey:'https://assets.football-logos.cc/logos/spain/256x256/copa-del-rey.1bc6178d.png',
      coppa_italia:'https://assets.football-logos.cc/logos/italy/256x256/coppa-italia.ef86d7e0.png',
      fa_cup:'https://assets.football-logos.cc/logos/england/256x256/emirates-fa-cup.a5da3afb.png',
      fifa_cwc:'https://assets.football-logos.cc/logos/tournaments/256x256/fifa-club-world-cup.3496d669.png',
      state_rs:'https://assets.football-logos.cc/logos/brazil/256x256/campeonato-gaucho.f9257137.png',
      state_al:'https://upload.wikimedia.org/wikipedia/commons/7/7f/Alagoano2027.png',
      state_pb:'https://upload.wikimedia.org/wikipedia/commons/1/1f/Logo_do_Campeonato_Paraibano_%282027-%29.png',
      state_es:'https://commons.wikimedia.org/wiki/Special:FilePath/Logotipo_Capixab%C3%A3o.png',
      state_ms:'https://upload.wikimedia.org/wikipedia/commons/1/1c/Logomarca_S%C3%A9rie_A_2026.png'
    };
    const primary=competitionLogoIndex?.[comp.id]||verifiedCompetitionMarkSources[comp.id]||'';
    const backup=competitionLogoFallbackIndex?.[comp.id]||'';
    const imageUrl=/^https?:\/\//i.test(primary)?primary:(/^https?:\/\//i.test(backup)?backup:'');
    const imageBackupUrl=imageUrl&&imageUrl===primary&&backup&&backup!==primary&&/^https?:\/\//i.test(backup)?backup:'';
    const stateAsset=/^state-emblems\/[a-z0-9_-]+\.png$/i.test(backup)?backup:'';
    const imageAsset=stateAsset||('competition-offline-fallbacks/'+nativeOfflineBadgeHash(comp.id)+'.png');
    const imageKind=imageUrl?'competition-image-source':(stateAsset?'futverse-nonofficial-state-art':'futverse-generated-competition-mark');
    return {imageUrl,imageBackupUrl,imageAsset,imageLabel:String(comp.name||''),imageKind};
  }
"""
helpers=helpers.replace("  function nativeOfflineBadgeHash(value){", "  const externalClubLogoCatalog="+json.dumps(external_catalog, ensure_ascii=False, separators=(",",":"))+";\\n  function nativeOfflineBadgeHash(value){", 1)
def once(text,old,new,label):
    n=text.count(old)
    if n==0 and new in text:return text
    if n!=1:raise SystemExit(f"Expected one {label} anchor, found {n}")
    return text.replace(old,new,1)

for rel in ("pwa/index.html","android/app/src/main/assets/index.html"):
    p=root/rel
    s=p.read_text(encoding="utf-8")
    start=s.find("  function nativeClubBadgeSnapshot(")
    end=s.find("  function nativeCareerSectionSnapshot(",start)
    if start >= 0 and end > start:
        s=s[:start]+helpers+"\n"+s[end:]
    else:
        anchor="  function nativeCareerSectionSnapshot(route, query='', entity='', parent=''){"
        s=once(s,anchor,helpers+"\n"+anchor,"native snapshot helper")
    pairs=[
      ("zone:zoneForPosition(comp,index+1,row.name),region:comp.region\n",
       "zone:zoneForPosition(comp,index+1,row.name),region:comp.region,...nativeClubBadgeSnapshot(row.name,comp.id)\n","league club crest"),
      ("tag:row.pts+' pts',detail:row.gf+' GP • '+row.ga+' GC'\n            }));",
       "tag:row.pts+' pts',detail:row.gf+' GP • '+row.ga+' GC',...nativeClubBadgeSnapshot(row.name,comp.id)\n            }));","cup group club crest"),
      ("comp.teams.forEach((team,index)=>rows.push({id:'team-'+team,title:(index+1)+'. '+team,subtitle:'Participante cadastrado',tag:'—',detail:'Ainda sem classificação registrada.'}));",
       "comp.teams.forEach((team,index)=>rows.push({id:'team-'+team,title:(index+1)+'. '+team,subtitle:'Participante cadastrado',tag:'—',detail:'Ainda sem classificação registrada.',...nativeClubBadgeSnapshot(team,comp.id)}));","league fallback club crest"),
      ("divisionNext:divisionIds[divisionIndex+1]||'',items:rows.slice(0,120)};",
       "divisionNext:divisionIds[divisionIndex+1]||'',...nativeCompetitionBadgeSnapshot(comp),items:rows.slice(0,120)};","competition detail emblem"),
      ("total:rows.length,parentRoute:parent==='strength'?'strength':'clubs',items:rows.slice(0,120)};",
       "total:rows.length,parentRoute:parent==='strength'?'strength':'clubs',...nativeClubBadgeSnapshot(club.name),items:rows.slice(0,120)};","club profile crest"),
      ("tag:c.teams.length+' clubes',detail:progress,scope:inferredScope,region,competitionType:c.type};",
       "tag:c.teams.length+' clubes',detail:progress,scope:inferredScope,region,competitionType:c.type,...nativeCompetitionBadgeSnapshot(c)};","competition list emblem"),
      ("id:[m.comp.id,m.round,m.a,m.b].join('|'),title:m.a+'  ×  '+m.b,\n        subtitle:m.comp.name,tag:'Rodada '+m.round,detail:m.group||'Calendário da liga'",
       "id:[m.comp.id,m.round,m.a,m.b].join('|'),title:m.a+'  ×  '+m.b,\n        subtitle:m.comp.name,tag:'Rodada '+m.round,detail:m.group||'Calendário da liga',...nativeCompetitionBadgeSnapshot(m.comp),homeImageUrl:nativeClubBadgeSnapshot(m.a,m.comp.id).imageUrl,homeImageAsset:nativeClubBadgeSnapshot(m.a,m.comp.id).imageAsset,awayImageUrl:nativeClubBadgeSnapshot(m.b,m.comp.id).imageUrl,awayImageAsset:nativeClubBadgeSnapshot(m.b,m.comp.id).imageAsset","calendar team and competition marks"),
      ("tag:item.competitions.length+' competições',detail:item.profile?'Perfil esportivo registrado':'Perfil esportivo pendente'\n      }));",
       "tag:item.competitions.length+' competições',detail:item.profile?'Perfil esportivo registrado':'Perfil esportivo pendente',...nativeClubBadgeSnapshot(item.name)\n      }));","club directory crest"),
      ("return {id:item.name,title:item.name,subtitle:item.country+' • '+item.primaryLeague,tag:stars,detail:strengthBand(score),score};",
       "return {id:item.name,title:item.name,subtitle:item.country+' • '+item.primaryLeague,tag:stars,detail:strengthBand(score),score,...nativeClubBadgeSnapshot(item.name)};","strength ranking crest")
    ]
    for old,new,label in pairs:s=once(s,old,new,label)
    p.write_text(s,encoding="utf-8")

base=root/"android/app/src/main/java/com/futverse/app/presentation"
screen=base/"NativeCareerSectionScreen.kt"
s=screen.read_text(encoding="utf-8")
old_model='''data class CareerSectionRowUi(
 val id:String,val title:String,val subtitle:String,val tag:String,val detail:String,
 val position:Int=-1,val played:Int=-1,val wins:Int=-1,val draws:Int=-1,val losses:Int=-1,
 val goalsFor:Int=-1,val goalsAgainst:Int=-1,val points:Int=-1,val zone:String="",val scope:String="",val region:String="",val competitionType:String=""
)
data class CareerSectionUi(val route:String,val title:String,val subtitle:String,val season:Int,val total:Int,val parentRoute:String,val items:List<CareerSectionRowUi>,val divisionCountry:String="",val divisionIndex:Int=-1,val divisionTotal:Int=1,val previousCompetitionId:String="",val nextCompetitionId:String="") {'''
new_model='''data class CareerSectionRowUi(
    val id:String,val title:String,val subtitle:String,val tag:String,val detail:String,
    val position:Int=-1,val played:Int=-1,val wins:Int=-1,val draws:Int=-1,val losses:Int=-1,
    val goalsFor:Int=-1,val goalsAgainst:Int=-1,val points:Int=-1,val zone:String="",val scope:String="",val region:String="",val competitionType:String="",
    val imageUrl:String="",val imageBackupUrl:String="",val imageAsset:String="",val imageLabel:String="",val imageKind:String="",
    val homeImageUrl:String="",val homeImageAsset:String="",val awayImageUrl:String="",val awayImageAsset:String=""
)
data class CareerSectionUi(
    val route:String,val title:String,val subtitle:String,val season:Int,val total:Int,val parentRoute:String,val items:List<CareerSectionRowUi>,
    val divisionCountry:String="",val divisionIndex:Int=-1,val divisionTotal:Int=1,val previousCompetitionId:String="",val nextCompetitionId:String="",
    val imageUrl:String="",val imageBackupUrl:String="",val imageAsset:String="",val imageLabel:String="",val imageKind:String=""
) {'''
s=once(s,old_model,new_model,"native section data models")
old_row='''CareerSectionRowUi(item.optString("id"),item.optString("title"),item.optString("subtitle"),item.optString("tag"),item.optString("detail"),
 item.optInt("position",-1),item.optInt("played",-1),item.optInt("wins",-1),item.optInt("draws",-1),item.optInt("losses",-1),
 item.optInt("goalsFor",-1),item.optInt("goalsAgainst",-1),item.optInt("points",-1),item.optString("zone"),item.optString("scope"),item.optString("region"),item.optString("competitionType"))'''
new_row='''CareerSectionRowUi(item.optString("id"),item.optString("title"),item.optString("subtitle"),item.optString("tag"),item.optString("detail"),
 item.optInt("position",-1),item.optInt("played",-1),item.optInt("wins",-1),item.optInt("draws",-1),item.optInt("losses",-1),
 item.optInt("goalsFor",-1),item.optInt("goalsAgainst",-1),item.optInt("points",-1),item.optString("zone"),item.optString("scope"),item.optString("region"),item.optString("competitionType"),
 item.optString("imageUrl"),item.optString("imageBackupUrl"),item.optString("imageAsset"),item.optString("imageLabel"),item.optString("imageKind"),
 item.optString("homeImageUrl"),item.optString("homeImageAsset"),item.optString("awayImageUrl"),item.optString("awayImageAsset"))'''
new_row_code='''CareerSectionRowUi(
                    item.optString("id"),item.optString("title"),item.optString("subtitle"),item.optString("tag"),item.optString("detail"),
                    item.optInt("position",-1),item.optInt("played",-1),item.optInt("wins",-1),item.optInt("draws",-1),item.optInt("losses",-1),
                    item.optInt("goalsFor",-1),item.optInt("goalsAgainst",-1),item.optInt("points",-1),item.optString("zone"),item.optString("scope"),item.optString("region"),item.optString("competitionType"),
                    item.optString("imageUrl"),item.optString("imageBackupUrl"),item.optString("imageAsset"),item.optString("imageLabel"),item.optString("imageKind"),
                    item.optString("homeImageUrl"),item.optString("homeImageAsset"),item.optString("awayImageUrl"),item.optString("awayImageAsset")
                )'''
s=once(s,old_row,new_row_code,"native row image parser")
old_return='''return CareerSectionUi(route,json.optString("title","Carreira"),json.optString("subtitle"),json.optInt("season",2027),json.optInt("total",items.size),json.optString("parentRoute"),items,json.optString("divisionCountry"),json.optInt("divisionIndex",-1),json.optInt("divisionTotal",1),json.optString("divisionPrevious"),json.optString("divisionNext"))'''
new_return='''return CareerSectionUi(
                route,json.optString("title","Carreira"),json.optString("subtitle"),json.optInt("season",2027),json.optInt("total",items.size),
                json.optString("parentRoute"),items,json.optString("divisionCountry"),json.optInt("divisionIndex",-1),json.optInt("divisionTotal",1),
                json.optString("divisionPrevious"),json.optString("divisionNext"),json.optString("imageUrl"),json.optString("imageBackupUrl"),
                json.optString("imageAsset"),json.optString("imageLabel"),json.optString("imageKind")
            )'''
s=once(s,old_return,new_return,"native top-level image parser")

# Detail headers show the club or competition emblem where supplied.
old_header='''        Column(Modifier.weight(1f)) {
            Text(kicker,color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Black,letterSpacing=1.4.sp)'''
new_header='''        if (data.imageUrl.isNotBlank() || data.imageAsset.isNotBlank() || data.imageLabel.isNotBlank()) {
            NativeCrestMark(data.imageUrl,data.imageBackupUrl,data.imageAsset,data.imageLabel,data.imageKind,Modifier.size(52.dp))
            Spacer(Modifier.width(12.dp))
        }
        Column(Modifier.weight(1f)) {
            Text(kicker,color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Black,letterSpacing=1.4.sp)'''
s=once(s,old_header,new_header,"detail page emblem")
old_dir='''                    Text(regionFlag(row.subtitle),fontSize=22.sp)
                    Spacer(Modifier.width(10.dp))'''
new_dir='''                    NativeCrestMark(row.imageUrl,row.imageBackupUrl,row.imageAsset,row.imageLabel.ifBlank { row.title },row.imageKind,Modifier.size(38.dp))
                    Spacer(Modifier.width(10.dp))'''
s=once(s,old_dir,new_dir,"club directory emblem")

def replace_in_block(text,start_marker,end_marker,old,new,label):
    a=text.find(start_marker)
    if a<0: raise SystemExit("Missing block start "+label)
    b=text.find(end_marker,a+len(start_marker))
    if b<0: raise SystemExit("Missing block end "+label)
    block=text[a:b]
    block=once(block,old,new,label)
    return text[:a]+block+text[b:]

s=replace_in_block(
 s,"private fun NativeStrengthRankingPage","private fun NativeCareerStatisticsPage",
 '''                    Column(Modifier.weight(1f)){Text(row.title,color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Bold);Text(row.subtitle,color=FutverseDesign.textSecondary,fontSize=9.sp)}''',
 '''                    NativeCrestMark(row.imageUrl,row.imageBackupUrl,row.imageAsset,row.imageLabel.ifBlank { row.title },row.imageKind,Modifier.size(34.dp))
                    Spacer(Modifier.width(9.dp))
                    Column(Modifier.weight(1f)){Text(row.title,color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Bold);Text(row.subtitle,color=FutverseDesign.textSecondary,fontSize=9.sp)}''',
 "strength list emblem")
s=replace_in_block(
 s,"private fun NativeSeasonManagementPage","private fun NativeNewsCenterPage",
 '''                    Column(Modifier.weight(1f)) {
                        Text(row.title,color=Color.White,fontSize=13.sp,fontWeight=FontWeight.Black)''',
 '''                    Row(verticalAlignment=Alignment.CenterVertically) {
                        NativeCrestMark(row.homeImageUrl,"",row.homeImageAsset,row.title.substringBefore(" × "), "",Modifier.size(30.dp))
                        Spacer(Modifier.width(5.dp))
                        Text("×",color=FutverseDesign.textSecondary,fontSize=10.sp)
                        Spacer(Modifier.width(5.dp))
                        NativeCrestMark(row.awayImageUrl,"",row.awayImageAsset,row.title.substringAfter("× ").ifBlank { row.title }, "",Modifier.size(30.dp))
                    }
                    Spacer(Modifier.width(9.dp))
                    Column(Modifier.weight(1f)) {
                        Text(row.title,color=Color.White,fontSize=13.sp,fontWeight=FontWeight.Black)''',
 "calendar fixture crests")
old_card='''  Text(regionFlag(row.region),fontSize=23.sp);Spacer(Modifier.width(12.dp))'''
new_card='''  NativeCrestMark(row.imageUrl,row.imageBackupUrl,row.imageAsset,row.imageLabel.ifBlank { row.title },row.imageKind,Modifier.size(36.dp));Spacer(Modifier.width(12.dp))'''
s=once(s,old_card,new_card,"competition choice card emblem")
screen.write_text(s,encoding="utf-8")

crest_file=base/"NativeCrestMark.kt"
crest_file.write_text(r'''package com.futverse.app.presentation

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.util.LruCache
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.net.HttpURLConnection
import java.net.URL

private object NativeCrestBitmapCache {
    private val cache = object : LruCache<String, Bitmap>(10 * 1024) {
        override fun sizeOf(key: String, value: Bitmap): Int = (value.allocationByteCount / 1024).coerceAtLeast(1)
    }
    fun get(key: String): Bitmap? = synchronized(cache) { cache.get(key) }
    fun put(key: String, value: Bitmap) = synchronized(cache) { cache.put(key, value); Unit }
}

private fun fetchCrestBitmap(context: Context, imageUrl: String, backupUrl: String, assetPath: String): Bitmap? {
    val cacheKey = listOf(imageUrl, backupUrl, assetPath).joinToString("|")
    NativeCrestBitmapCache.get(cacheKey)?.let { return it }

    fun openAsset(path: String): Bitmap? {
        if (path.isBlank() || path.startsWith("/") || path.contains("..")) return null
        return try { context.assets.open(path).use { BitmapFactory.decodeStream(it) } } catch (_: Exception) { null }
    }
    fun openRemote(urlText: String): Bitmap? {
        if (!urlText.startsWith("https://", ignoreCase = true)) return null
        var connection: HttpURLConnection? = null
        return try {
            connection = (URL(urlText).openConnection() as HttpURLConnection).apply {
                instanceFollowRedirects = true
                connectTimeout = 6500
                readTimeout = 7500
                requestMethod = "GET"
                setRequestProperty("User-Agent", "Futverse-Android/1.0")
                setRequestProperty("Accept", "image/png,image/*;q=0.9,*/*;q=0.5")
            }
            connection.connect()
            if (connection.contentLengthLong > 4L * 1024L * 1024L) return null
            connection.inputStream.use { BitmapFactory.decodeStream(it) }
        } catch (_: Exception) { null }
        finally { connection?.disconnect() }
    }

    val bitmap = openRemote(imageUrl) ?: openRemote(backupUrl) ?: openAsset(assetPath)
    if (bitmap != null) NativeCrestBitmapCache.put(cacheKey, bitmap)
    return bitmap
}

private fun crestInitials(label: String): String {
    val words = label.trim().split(Regex("[\\s-]+")).filter { it.isNotBlank() }
    return (if (words.size >= 2) words.take(2).map { it.take(1) }.joinToString("") else label.filter { it.isLetterOrDigit() }.take(3)).uppercase().ifBlank { "FC" }
}

@Composable
fun NativeCrestMark(
    imageUrl: String,
    backupUrl: String,
    assetPath: String,
    label: String,
    imageKind: String,
    modifier: Modifier = Modifier
) {
    val context = LocalContext.current
    val bitmap by produceState<Bitmap?>(initialValue = null, imageUrl, backupUrl, assetPath) {
        value = if (imageUrl.isBlank() && backupUrl.isBlank() && assetPath.isBlank()) null
            else withContext(Dispatchers.IO) { fetchCrestBitmap(context, imageUrl, backupUrl, assetPath) }
    }
    val hash = label.hashCode().toUInt().toLong()
    val backgrounds = listOf(Color(0xFF173C2B), Color(0xFF173B68), Color(0xFF572B36), Color(0xFF244D5C), Color(0xFF503B76), Color(0xFF274C3A))
    val background = backgrounds[(hash % backgrounds.size).toInt()]
    val description = when {
        imageKind.contains("nonofficial") || imageKind.contains("competition-mark") -> "Arte alternativa não oficial do Futverse para " + label
        imageKind.contains("source") -> "Emblema carregado do catálogo para " + label
        else -> "Identificação visual provisória de " + label
    }
    Box(
        modifier.clip(RoundedCornerShape(8.dp))
            .background(Color(0xFF0D2116))
            .border(1.dp, Color(0xFF345846), RoundedCornerShape(8.dp)),
        contentAlignment = Alignment.Center
    ) {
        if (bitmap != null) {
            Image(bitmap!!.asImageBitmap(), contentDescription = description, modifier = Modifier.fillMaxSize().padding(2.dp), contentScale = ContentScale.Fit)
        } else {
            Box(Modifier.fillMaxSize().padding(2.dp).clip(RoundedCornerShape(6.dp)).background(background), contentAlignment = Alignment.Center) {
                Text(crestInitials(label), color = Color.White, fontSize = 8.sp, fontWeight = FontWeight.Black)
            }
        }
    }
}
''',encoding="utf-8")

print("Native badge metadata and Compose image rendering integrated.")
