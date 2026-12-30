#!/usr/bin/env python3
"""Expose the existing Futverse crest catalog to native Compose screens."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
helpers = r"""
  function nativeClubBadgeSnapshot(name, competitionId=''){
    const key=normalizeName(String(name||''));
    const override=competitionId ? (clubLogoCompetitionOverrides?.[competitionId+':'+key]||'') : '';
    const primary=override||clubLogoIndex[key]||'';
    const backup=clubLogoBackupIndex[key]||'';
    const fallback=clubFallbackBadge(String(name||''));
    const imageUrl=/^https?:\/\//i.test(primary)?primary:(/^https?:\/\//i.test(backup)?backup:'');
    const imageBackupUrl=imageUrl&&imageUrl===primary&&backup&&backup!==primary&&/^https?:\/\//i.test(backup)?backup:'';
    const imageAsset=/^club-fallbacks\/[a-f0-9]+\.png$/i.test(fallback)?fallback:'';
    return {imageUrl,imageBackupUrl,imageAsset,imageLabel:String(name||''),imageKind:imageUrl?'club-image-source':(imageAsset?'futverse-nonofficial-club-art':'generic-fallback')};
  }
  function nativeCompetitionBadgeSnapshot(comp){
    if(!comp)return {imageUrl:'',imageBackupUrl:'',imageAsset:'',imageLabel:'',imageKind:'generic-fallback'};
    const primary=competitionLogoIndex?.[comp.id]||'';
    const backup=competitionLogoFallbackIndex?.[comp.id]||'';
    const imageUrl=/^https?:\/\//i.test(primary)?primary:(/^https?:\/\//i.test(backup)?backup:'');
    const imageBackupUrl=imageUrl&&imageUrl===primary&&backup&&backup!==primary&&/^https?:\/\//i.test(backup)?backup:'';
    const imageAsset=/^state-emblems\/[a-z0-9_-]+\.png$/i.test(backup)?backup:'';
    const imageKind=imageUrl?'competition-image-source':(imageAsset?'futverse-nonofficial-state-art':'futverse-generated-competition-mark');
    return {imageUrl,imageBackupUrl,imageAsset,imageLabel:String(comp.name||''),imageKind};
  }
"""
for rel in ("pwa/index.html", "android/app/src/main/assets/index.html"):
    path = root / rel
    source = path.read_text(encoding="utf-8")
    if "function nativeClubBadgeSnapshot(" not in source:
        anchor = "  function nativeCareerSectionSnapshot(route, query='', entity='', parent=''){"
        if source.count(anchor) != 1:
            raise SystemExit(f"Unknown native career snapshot anchor in {rel}")
        source = source.replace(anchor, helpers + "\n" + anchor, 1)
    replacements = [
        (
            "zone:zoneForPosition(comp,index+1,row.name),region:comp.region\n",
            "zone:zoneForPosition(comp,index+1,row.name),region:comp.region,...nativeClubBadgeSnapshot(row.name,comp.id)\n"
        ),
        (
            "tag:row.pts+' pts',detail:row.gf+' GP • '+row.ga+' GC'\n            }));",
            "tag:row.pts+' pts',detail:row.gf+' GP • '+row.ga+' GC',...nativeClubBadgeSnapshot(row.name,comp.id)\n            }));"
        ),
        (
            "if(!rows.length&&comp.type==='league'){\n        comp.teams.forEach((team,index)=>rows.push({id:'team-'+team,title:(index+1)+'. '+team,subtitle:'Participante cadastrado',tag:'—',detail:'Ainda sem classificação registrada.'}));\n      }",
            "if(!rows.length&&comp.type==='league'){\n        comp.teams.forEach((team,index)=>rows.push({id:'team-'+team,title:(index+1)+'. '+team,subtitle:'Participante cadastrado',tag:'—',detail:'Ainda sem classificação registrada.',...nativeClubBadgeSnapshot(team,comp.id)}));\n      }"
        ),
        (
            "divisionNext:divisionIds[divisionIndex+1]||'',items:rows.slice(0,120)};",
            "divisionNext:divisionIds[divisionIndex+1]||'',...nativeCompetitionBadgeSnapshot(comp),items:rows.slice(0,120)};"
        ),
        (
            "total:rows.length,parentRoute:parent==='strength'?'strength':'clubs',items:rows.slice(0,120)};",
            "total:rows.length,parentRoute:parent==='strength'?'strength':'clubs',...nativeClubBadgeSnapshot(club.name),items:rows.slice(0,120)};"
        ),
        (
            "tag:c.teams.length+' clubes',detail:progress,scope:inferredScope,region,competitionType:c.type};",
            "tag:c.teams.length+' clubes',detail:progress,scope:inferredScope,region,competitionType:c.type,...nativeCompetitionBadgeSnapshot(c)};"
        ),
        (
            "id:[m.comp.id,m.round,m.a,m.b].join('|'),title:m.a+'  ×  '+m.b,\n        subtitle:m.comp.name,tag:'Rodada '+m.round,detail:m.group||'Calendário da liga'",
            "id:[m.comp.id,m.round,m.a,m.b].join('|'),title:m.a+'  ×  '+m.b,\n        subtitle:m.comp.name,tag:'Rodada '+m.round,detail:m.group||'Calendário da liga',...nativeCompetitionBadgeSnapshot(m.comp),homeImageUrl:nativeClubBadgeSnapshot(m.a,m.comp.id).imageUrl,homeImageAsset:nativeClubBadgeSnapshot(m.a,m.comp.id).imageAsset,awayImageUrl:nativeClubBadgeSnapshot(m.b,m.comp.id).imageUrl,awayImageAsset:nativeClubBadgeSnapshot(m.b,m.comp.id).imageAsset"
        ),
        (
            "tag:item.competitions.length+' competições',detail:item.profile?'Perfil esportivo registrado':'Perfil esportivo pendente'\n      }));",
            "tag:item.competitions.length+' competições',detail:item.profile?'Perfil esportivo registrado':'Perfil esportivo pendente',...nativeClubBadgeSnapshot(item.name)\n      }));"
        ),
        (
            "return {id:item.name,title:item.name,subtitle:item.country+' • '+item.primaryLeague,tag:stars,detail:strengthBand(score),score};",
            "return {id:item.name,title:item.name,subtitle:item.country+' • '+item.primaryLeague,tag:stars,detail:strengthBand(score),score,...nativeClubBadgeSnapshot(item.name)};"
        ),
    ]
    for old, new in replacements:
        if new not in source:
            if source.count(old) != 1:
                # Some older rows may be absent by design; any missing target is a hard failure.
                raise SystemExit(f"Could not uniquely map crest metadata in {rel}: {old[:95]!r}")
            source = source.replace(old, new, 1)
    path.write_text(source, encoding="utf-8")

base = root / "android/app/src/main/java/com/futverse/app/presentation"
screen = base / "NativeCareerSectionScreen.kt"
source = screen.read_text(encoding="utf-8")

old_model = 'data class CareerSectionRowUi(val id:String,val title:String,val subtitle:String,val tag:String,val detail:String)\ndata class CareerSectionUi(val route:String,val title:String,val subtitle:String,val season:Int,val total:Int,val parentRoute:String,val items:List<CareerSectionRowUi>,val divisionCountry:String="",val divisionIndex:Int=-1,val divisionTotal:Int=1,val previousCompetitionId:String="",val nextCompetitionId:String="") {'
new_model = '''data class CareerSectionRowUi(
    val id:String,val title:String,val subtitle:String,val tag:String,val detail:String,
    val imageUrl:String="",val imageBackupUrl:String="",val imageAsset:String="",val imageLabel:String="",val imageKind:String="",
    val homeImageUrl:String="",val homeImageAsset:String="",val awayImageUrl:String="",val awayImageAsset:String=""
)
data class CareerSectionUi(
    val route:String,val title:String,val subtitle:String,val season:Int,val total:Int,val parentRoute:String,val items:List<CareerSectionRowUi>,
    val divisionCountry:String="",val divisionIndex:Int=-1,val divisionTotal:Int=1,val previousCompetitionId:String="",val nextCompetitionId:String="",
    val imageUrl:String="",val imageBackupUrl:String="",val imageAsset:String="",val imageLabel:String="",val imageKind:String=""
) {'''
if new_model not in source:
    if source.count(old_model) != 1: raise SystemExit("Unknown native career data model")
    source = source.replace(old_model, new_model, 1)

old_row_parse = 'CareerSectionRowUi(item.optString("id"),item.optString("title"),item.optString("subtitle"),item.optString("tag"),item.optString("detail"))'
new_row_parse = '''CareerSectionRowUi(
                    item.optString("id"),item.optString("title"),item.optString("subtitle"),item.optString("tag"),item.optString("detail"),
                    item.optString("imageUrl"),item.optString("imageBackupUrl"),item.optString("imageAsset"),item.optString("imageLabel"),item.optString("imageKind"),
                    item.optString("homeImageUrl"),item.optString("homeImageAsset"),item.optString("awayImageUrl"),item.optString("awayImageAsset")
                )'''
if new_row_parse not in source:
    if source.count(old_row_parse) != 1: raise SystemExit("Unknown native row JSON parser")
    source = source.replace(old_row_parse, new_row_parse, 1)

old_return = 'return CareerSectionUi(route,json.optString("title","Carreira"),json.optString("subtitle"),json.optInt("season",2027),json.optInt("total",items.size),json.optString("parentRoute"),items,json.optString("divisionCountry"),json.optInt("divisionIndex",-1),json.optInt("divisionTotal",1),json.optString("divisionPrevious"),json.optString("divisionNext"))'
new_return = '''return CareerSectionUi(
                route,json.optString("title","Carreira"),json.optString("subtitle"),json.optInt("season",2027),json.optInt("total",items.size),
                json.optString("parentRoute"),items,json.optString("divisionCountry"),json.optInt("divisionIndex",-1),json.optInt("divisionTotal",1),
                json.optString("divisionPrevious"),json.optString("divisionNext"),json.optString("imageUrl"),json.optString("imageBackupUrl"),
                json.optString("imageAsset"),json.optString("imageLabel"),json.optString("imageKind")
            )'''
if new_return not in source:
    if source.count(old_return) != 1: raise SystemExit("Unknown native section top-level JSON parser")
    source = source.replace(old_return, new_return, 1)

# Put a club/competition badge beside detail-page headings.
header_old = '''        Column(Modifier.weight(1f)) {
            Text(kicker,color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Black,letterSpacing=1.4.sp)'''
header_new = '''        if (data.imageUrl.isNotBlank() || data.imageAsset.isNotBlank() || data.imageLabel.isNotBlank()) {
            NativeCrestMark(data.imageUrl,data.imageBackupUrl,data.imageAsset,data.imageLabel,data.imageKind,Modifier.size(52.dp))
            Spacer(Modifier.width(12.dp))
        }
        Column(Modifier.weight(1f)) {
            Text(kicker,color=FutverseDesign.accent,fontSize=10.sp,fontWeight=FontWeight.Black,letterSpacing=1.4.sp)'''
if header_new not in source:
    if source.count(header_old) != 1: raise SystemExit("Unknown native career section header")
    source = source.replace(header_old, header_new, 1)

# Club rows in directory and global strength ranking.
dir_old = '''                    Text(regionFlag(row.subtitle),fontSize=22.sp)
                    Spacer(Modifier.width(10.dp))'''
dir_new = '''                    NativeCrestMark(row.imageUrl,row.imageBackupUrl,row.imageAsset,row.imageLabel.ifBlank { row.title },row.imageKind,Modifier.size(38.dp))
                    Spacer(Modifier.width(10.dp))'''
if dir_new not in source:
    if source.count(dir_old) != 1: raise SystemExit("Unknown club directory crest slot")
    source = source.replace(dir_old, dir_new, 1)

strength_old = '''                    Column(Modifier.weight(1f)){Text(row.title,color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Bold);Text(row.subtitle,color=FutverseDesign.textSecondary,fontSize=9.sp)}'''
strength_new = '''                    NativeCrestMark(row.imageUrl,row.imageBackupUrl,row.imageAsset,row.imageLabel.ifBlank { row.title },row.imageKind,Modifier.size(34.dp))
                    Spacer(Modifier.width(9.dp))
                    Column(Modifier.weight(1f)){Text(row.title,color=Color.White,fontSize=12.sp,fontWeight=FontWeight.Bold);Text(row.subtitle,color=FutverseDesign.textSecondary,fontSize=9.sp)}'''
if strength_new not in source:
    if source.count(strength_old) != 1: raise SystemExit("Unknown strength ranking crest slot")
    source = source.replace(strength_old, strength_new, 1)

# Club profile hero is supplied by CareerSectionUi.image* and uses NativePageHeader above.
# Preserve local club fallback artwork as a first-class image, not just a list abbreviation.
screen.write_text(source, encoding="utf-8")

# The competition experience generator creates this file after the career sections.
table = base / "NativeCompetitionStandingsTable.kt"
table_source = table.read_text(encoding="utf-8")
crest_old = '''      Surface(color=Color(0xFF294735),shape=RoundedCornerShape(50),modifier=Modifier.size(20.dp)){Box(contentAlignment=Alignment.Center){Text(item.title.substringAfter(". ",item.title).take(2).uppercase(),color=TableText,fontSize=7.sp,fontWeight=FontWeight.Black)}}'''
crest_new = '''      NativeCrestMark(item.imageUrl,item.imageBackupUrl,item.imageAsset,item.imageLabel.ifBlank { item.title.substringAfter(". ",item.title) },item.imageKind,Modifier.size(22.dp))'''
if crest_new not in table_source:
    if table_source.count(crest_old) != 1: raise SystemExit("Unknown competition standings monogram slot")
    table_source = table_source.replace(crest_old, crest_new, 1)
table.write_text(table_source, encoding="utf-8")

# Competition-choice cards are also generated by the competition-experience script.
choice_anchor = '''  Text(regionFlag(row.region),fontSize=23.sp);Spacer(Modifier.width(12.dp))'''
choice_new = '''  NativeCrestMark(row.imageUrl,row.imageBackupUrl,row.imageAsset,row.imageLabel.ifBlank { row.title },row.imageKind,Modifier.size(36.dp));Spacer(Modifier.width(12.dp))'''
if choice_new not in source:
    pass
# Patch the competition generator's template so all generated cards consume the new row fields.
generator = root / "scripts/apply-native-competition-experience.py"
if generator.exists():
    gen = generator.read_text(encoding="utf-8")
    if choice_new not in gen:
        if gen.count(choice_anchor) != 1: raise SystemExit("Unknown native competition-card crest slot in generator")
        gen = gen.replace(choice_anchor, choice_new, 1)
    generator.write_text(gen, encoding="utf-8")

# Native bitmap loader. Existing PNG files are already packaged under app/src/main/assets.
crest_file = base / "NativeCrestMark.kt"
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
    val cacheKey = listOf(imageUrl,backupUrl,assetPath).joinToString("|")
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
                setRequestProperty("User-Agent","Futverse-Android/1.0")
                setRequestProperty("Accept","image/png,image/*;q=0.9,*/*;q=0.5")
            }
            connection.connect()
            val length = connection.contentLengthLong
            if (length > 4L * 1024L * 1024L) return null
            connection.inputStream.use { BitmapFactory.decodeStream(it) }
        } catch (_: Exception) { null }
        finally { connection?.disconnect() }
    }

    val bitmap = openRemote(imageUrl) ?: openRemote(backupUrl) ?: openAsset(assetPath)
    if (bitmap != null) NativeCrestBitmapCache.put(cacheKey, bitmap)
    return bitmap
}

private fun crestInitials(label: String): String {
    val words = label.trim().split(Regex("[\\\\s-]+")).filter { it.isNotBlank() }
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
            else withContext(Dispatchers.IO) { fetchCrestBitmap(context,imageUrl,backupUrl,assetPath) }
    }
    val hash = label.hashCode().toUInt().toLong()
    val backgrounds = listOf(Color(0xFF173C2B),Color(0xFF173B68),Color(0xFF572B36),Color(0xFF244D5C),Color(0xFF503B76),Color(0xFF274C3A))
    val background = backgrounds[(hash % backgrounds.size).toInt()]
    val description = when {
        imageKind.contains("nonofficial") -> "Arte alternativa não oficial do Futverse para " + label
        imageKind.contains("source") -> "Emblema carregado do catálogo para " + label
        else -> "Identificação visual provisória de " + label
    }
    Box(
        modifier.clip(RoundedCornerShape(8.dp))
            .background(Color(0xFF0D2116))
            .border(1.dp,Color(0xFF345846),RoundedCornerShape(8.dp)),
        contentAlignment = Alignment.Center
    ) {
        if (bitmap != null) {
            Image(bitmap!!.asImageBitmap(),contentDescription=description,modifier=Modifier.fillMaxSize().padding(2.dp),contentScale=ContentScale.Fit)
        } else {
            Box(Modifier.fillMaxSize().padding(2.dp).clip(RoundedCornerShape(6.dp)).background(background),contentAlignment=Alignment.Center) {
                Text(crestInitials(label),color=Color.White,fontSize=8.sp,fontWeight=FontWeight.Black)
            }
        }
    }
}
''', encoding="utf-8")

print("Native badge metadata, Compose rendering and Android image loader integrated.")
