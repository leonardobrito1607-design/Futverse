#!/usr/bin/env python3
"""Add a strictly read-only legacy WebView save inventory API."""
from pathlib import Path
import sys
project = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
for rel in ("pwa/index.html", "android/app/src/main/assets/index.html"):
    path = project / rel
    source = path.read_text(encoding="utf-8")
    if "function inspectStorageReadOnly()" in source:
        print(f"Read-only save inventory already present: {rel}")
        continue
    anchor = "  function syncCurrentSave(state){"
    if source.count(anchor) != 1:
        raise SystemExit(f"Refusing unrecognized save shell in {rel}")
    function = r'''  /** Read-only inventory for native migration. Never writes, repairs, or deletes storage. */
  function inspectStorageReadOnly(){
    const keys=safeKeys(),meta=readMeta(),active=activeId(),records=[],knownIds=new Set();
    const candidates=keys.filter(key=>key===LEGACY_KEY||key.startsWith(SLOT_PREFIX));
    const systemKeys=new Set([LEGACY_KEY,META_KEY,ACTIVE_KEY,ENTER_KEY]);
    const unclassifiedKeys=keys.filter(key=>!systemKeys.has(key)&&!key.startsWith(SLOT_PREFIX)).map(key=>({key,characters:String(safeGet(key)||'').length}));
    for(const key of candidates){
      const id=key===LEGACY_KEY?'principal':key.slice(SLOT_PREFIX.length);
      knownIds.add(id);
      let raw=null,parsed=null,status='missing';
      try{raw=safeGet(key);if(raw===null||raw===undefined||raw==='')status='empty';else{try{parsed=JSON.parse(raw);status=parsed&&typeof parsed==='object'&&parsed.state&&typeof parsed.state==='object'?'valid':'invalid_shape';}catch(_){status='invalid_json';}}}
      catch(_){status='read_error';}
      const saved=meta[id]&&typeof meta[id]==='object'?meta[id]:{};
      records.push({id,key,status,characters:typeof raw==='string'?raw.length:0,name:String(saved.name||(id==='principal'?'Carreira principal':id)),season:Number(parsed?.state?.season)||null,matches:Number(parsed?.state?.matches)||0,savedAt:String(parsed?.savedAt||saved.updatedAt||''),isPrincipal:id==='principal',isActive:id===active});
    }
    const metadataOnly=Object.keys(meta).filter(id=>!knownIds.has(id)).map(id=>({id,name:String(meta[id]?.name||`Carreira ${id}`),updatedAt:String(meta[id]?.updatedAt||'')}));
    const validCount=records.filter(x=>x.status==='valid').length;
    return {schemaVersion:1,readOnly:true,activeId:active,storageAvailable:storageUsable,keysScanned:keys.length,records,metadataOnly,unclassifiedKeys,summary:{valid:validCount,invalid:records.length-validCount,metadataOnly:metadataOnly.length}};
  }
'''
    source = source.replace(anchor, function + anchor)
    old_api = "  const api={getActiveId:activeId,getStorageKey:()=>storageKey(activeId()),syncCurrentSave,allSlots,isCareerLaunched:()=>runtimeLaunched,storageAvailable:()=>storageUsable};"
    new_api = "  const api={getActiveId:activeId,getStorageKey:()=>storageKey(activeId()),syncCurrentSave,allSlots,inspectStorageReadOnly,isCareerLaunched:()=>runtimeLaunched,storageAvailable:()=>storageUsable};"
    if source.count(old_api) != 1:
        raise SystemExit(f"Refusing unrecognized FutverseShell API in {rel}")
    path.write_text(source.replace(old_api, new_api), encoding="utf-8")
    print(f"Added read-only save inventory API: {rel}")

kotlin = project / "android/app/src/main/java/com/futverse/app/data/LegacySaveInventory.kt"
kotlin.parent.mkdir(parents=True, exist_ok=True)
kotlin_source = r'''package com.futverse.app.data

import org.json.JSONArray
import org.json.JSONObject

data class LegacySaveRecord(
    val id: String, val storageKey: String, val status: String, val characters: Int,
    val name: String, val season: Int?, val matches: Int, val savedAt: String,
    val isPrincipal: Boolean, val isActive: Boolean
)
data class LegacySaveInventory(
    val schemaVersion: Int, val activeId: String, val storageAvailable: Boolean,
    val keysScanned: Int, val records: List<LegacySaveRecord>,
    val metadataOnlyIds: List<String>, val unclassifiedKeys: List<String>, val validCount: Int, val invalidCount: Int
) {
    val hasRecoverableData: Boolean get() = records.any { it.status == "valid" }
    val hasRecoveryWarnings: Boolean get() = invalidCount > 0 || metadataOnlyIds.isNotEmpty() || unclassifiedKeys.isNotEmpty()
    companion object {
        fun parse(json: String): LegacySaveInventory {
            val root = JSONObject(json)
            require(root.optBoolean("readOnly", false)) { "Inventário não foi marcado como somente leitura." }
            require(root.optInt("schemaVersion", -1) == 1) { "Versão de inventário não suportada." }
            val source = root.optJSONArray("records") ?: JSONArray()
            val records = buildList {
                for (i in 0 until source.length()) {
                    val item = source.optJSONObject(i) ?: continue
                    add(LegacySaveRecord(
                        id=item.optString("id"), storageKey=item.optString("key"),
                        status=item.optString("status", "unknown"), characters=item.optInt("characters"),
                        name=item.optString("name", "Carreira sem nome"),
                        season=if(item.isNull("season")) null else item.optInt("season"),
                        matches=item.optInt("matches"), savedAt=item.optString("savedAt"),
                        isPrincipal=item.optBoolean("isPrincipal"), isActive=item.optBoolean("isActive")
                    ))
                }
            }
            val orphanSource = root.optJSONArray("metadataOnly") ?: JSONArray()
            val orphans = buildList {
                for (i in 0 until orphanSource.length()) {
                    orphanSource.optJSONObject(i)?.optString("id")?.takeIf { it.isNotBlank() }?.let(::add)
                }
            }
            val unknownSource = root.optJSONArray("unclassifiedKeys") ?: JSONArray()
            val unknownKeys = buildList {
                for (i in 0 until unknownSource.length()) {
                    unknownSource.optJSONObject(i)?.optString("key")?.takeIf { it.isNotBlank() }?.let(::add)
                }
            }
            val summary = root.optJSONObject("summary") ?: JSONObject()
            return LegacySaveInventory(
                1, root.optString("activeId", "principal"), root.optBoolean("storageAvailable"),
                root.optInt("keysScanned"), records, orphans, unknownKeys,
                summary.optInt("valid", records.count { it.status == "valid" }),
                summary.optInt("invalid", records.count { it.status != "valid" })
            )
        }
    }
}
'''
if kotlin.exists():
    if kotlin.read_text(encoding="utf-8") != kotlin_source:
        raise SystemExit("Refusing to overwrite a different LegacySaveInventory.kt")
else:
    kotlin.write_text(kotlin_source, encoding="utf-8")

gateway = project / "android/app/src/main/java/com/futverse/app/data/LegacySaveInventoryGateway.kt"
gateway_source = r'''package com.futverse.app.data

import android.webkit.WebView
import org.json.JSONTokener

/**
 * Read-only adapter from the legacy WebView shell to native data models.
 * Must be called while the WebView is alive; evaluateJavascript delivers its callback on the UI thread.
 */
class LegacySaveInventoryGateway(private val webView: WebView) {
    fun inspect(callback: (Result<LegacySaveInventory>) -> Unit) {
        webView.post {
            if (webView.url == null) {
                callback(Result.failure(IllegalStateException("A tela legada ainda não está pronta.")))
                return@post
            }
            val script = """(function(){
                const shell = window.FutverseShell;
                if (!shell || typeof shell.inspectStorageReadOnly !== 'function') return null;
                return JSON.stringify(shell.inspectStorageReadOnly());
            })()"""
            webView.evaluateJavascript(script) { encoded ->
                try {
                    val raw = JSONTokener(encoded ?: "null").nextValue() as? String
                        ?: throw IllegalStateException("O inventário legado não está disponível.")
                    callback(Result.success(LegacySaveInventory.parse(raw)))
                } catch (error: Exception) {
                    callback(Result.failure(error))
                }
            }
        }
    }
}
'''
if gateway.exists():
    if gateway.read_text(encoding="utf-8") != gateway_source:
        raise SystemExit("Refusing to overwrite a different LegacySaveInventoryGateway.kt")
else:
    gateway.write_text(gateway_source, encoding="utf-8")
    print("Created read-only WebView-to-native inventory gateway.")


# Java-friendly callback boundary for the still-active legacy Activity.
gateway_source = r'''package com.futverse.app.data

import android.webkit.WebView
import org.json.JSONTokener

class LegacySaveInventoryGateway(private val webView: WebView) {
    fun interface Callback {
        fun onResult(inventory: LegacySaveInventory?, error: Throwable?)
    }

    fun inspect(callback: Callback) {
        val posted = webView.post {
            if (webView.url.isNullOrBlank()) {
                callback.onResult(null, IllegalStateException("A tela legada ainda não está pronta."))
                return@post
            }
            val script = """(function(){
                const shell = window.FutverseShell;
                if (!shell || typeof shell.inspectStorageReadOnly !== 'function') return null;
                return JSON.stringify(shell.inspectStorageReadOnly());
            })()"""
            webView.evaluateJavascript(script) { encoded ->
                try {
                    val raw = JSONTokener(encoded ?: "null").nextValue() as? String
                        ?: throw IllegalStateException("O inventário legado não está disponível.")
                    callback.onResult(LegacySaveInventory.parse(raw), null)
                } catch (error: Exception) {
                    callback.onResult(null, error)
                }
            }
        }
        if (!posted) callback.onResult(null, IllegalStateException("Não foi possível consultar a WebView."))
    }
}
'''
if gateway.read_text(encoding="utf-8") != gateway_source:
    gateway.write_text(gateway_source, encoding="utf-8")
    print("Updated Java-friendly read-only inventory gateway.")

activity = project / "android/app/src/main/java/com/futverse/app/MainActivity.java"
activity_source = activity.read_text(encoding="utf-8")
import_anchor = "import androidx.webkit.WebViewAssetLoader;\n"
imports = "import com.futverse.app.data.LegacySaveInventoryGateway;\n"
if imports not in activity_source:
    if activity_source.count(import_anchor) != 1:
        raise SystemExit("Unrecognized MainActivity import section.")
    activity_source = activity_source.replace(import_anchor, import_anchor + imports)
method_anchor = "    public final class FutverseBridge {\n"
method = """    /** Exposes a strictly read-only legacy save inventory to the native migration flow. */
    public void inspectLegacySaves(LegacySaveInventoryGateway.Callback callback) {
        runOnUiThread(() -> {
            WebView current = webView;
            if (current == null || !pageReady) {
                callback.onResult(null, new IllegalStateException("O Futverse ainda não terminou de carregar."));
                return;
            }
            new LegacySaveInventoryGateway(current).inspect(callback);
        });
    }

"""
if "public void inspectLegacySaves(" not in activity_source:
    if activity_source.count(method_anchor) != 1:
        raise SystemExit("Unrecognized MainActivity bridge insertion point.")
    activity_source = activity_source.replace(method_anchor, method + method_anchor)
activity.write_text(activity_source, encoding="utf-8")
