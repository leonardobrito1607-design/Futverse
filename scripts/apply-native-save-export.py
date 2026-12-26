#!/usr/bin/env python3
"""Add byte-preserving per-career and complete local-storage backup actions."""
from pathlib import Path
import sys
project = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
html = project / "pwa/index.html"
s = html.read_text(encoding="utf-8")
api_base = "  const api={getActiveId:activeId,getStorageKey:()=>storageKey(activeId()),syncCurrentSave,allSlots,inspectStorageReadOnly,openSave,createCareer,isCareerLaunched:()=>runtimeLaunched,storageAvailable:()=>storageUsable};"
api_per_save = api_base.replace("inspectStorageReadOnly,openSave", "inspectStorageReadOnly,exportSaveRaw,openSave")
api_full = api_base.replace("inspectStorageReadOnly,openSave", "inspectStorageReadOnly,exportStorageSnapshot,exportSaveRaw,openSave")
export_functions = "  const exportSaveRaw=id=>{const key=storageKey(id);const raw=safeGet(key);return typeof raw==='string'&&raw&&readData(key)?raw:null;};\n  const exportStorageSnapshot=()=>{if(!storageUsable)return null;const keys=safeKeys();const entries=keys.map(key=>({key,value:safeGet(key)}));if(!storageUsable||entries.some(item=>typeof item.value!=='string'))return null;return JSON.stringify({schema:'futverse-storage-snapshot',version:1,createdAt:new Date().toISOString(),entries});};\n"
if api_full not in s:
    if s.count(api_base) == 1:
        s = s.replace(api_base, export_functions + api_full)
    elif s.count(api_per_save) == 1:
        snapshot_function = "  const exportStorageSnapshot=()=>{if(!storageUsable)return null;const keys=safeKeys();const entries=keys.map(key=>({key,value:safeGet(key)}));if(!storageUsable||entries.some(item=>typeof item.value!=='string'))return null;return JSON.stringify({schema:'futverse-storage-snapshot',version:1,createdAt:new Date().toISOString(),entries});};\n"
        s = s.replace(api_per_save, snapshot_function + api_full)
    else:
        raise SystemExit("Unrecognized FutverseShell API for complete backup")
html.write_text(s, encoding="utf-8")

screen = project / "android/app/src/main/java/com/futverse/app/presentation/NativeSaveSelectionScreen.kt"
s = screen.read_text(encoding="utf-8")
if "onExportSave: (String) -> Unit" not in s:
    s = s.replace("    onOpenSave: (String) -> Unit,\n    onCreateCareer: () -> Unit,", "    onOpenSave: (String) -> Unit,\n    onExportSave: (String) -> Unit,\n    onCreateCareer: () -> Unit,")
old_button = '                        Button(onClick = { onOpenSave(save.id) }) { Text("ABRIR", fontWeight = FontWeight.ExtraBold) }'
new_button = '''                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            OutlinedButton(onClick = { onExportSave(save.id) }) { Text("BACKUP") }
                            Button(onClick = { onOpenSave(save.id) }) { Text("ABRIR", fontWeight = FontWeight.ExtraBold) }
                        }'''
if new_button not in s:
    if s.count(old_button) != 1: raise SystemExit("Unrecognized save card action row")
    s = s.replace(old_button, new_button)
if "onExportAllData: () -> Unit" not in s:
    s = s.replace("    onExportSave: (String) -> Unit,\n    onCreateCareer: () -> Unit,", "    onExportSave: (String) -> Unit,\n    onExportAllData: () -> Unit,\n    onCreateCareer: () -> Unit,")
old_footer = '''        Spacer(Modifier.height(12.dp))
        Button(onClick = onCreateCareer, modifier = Modifier.align(Alignment.End)) {
            Text("＋  NOVA CARREIRA", fontWeight = FontWeight.ExtraBold)
        }'''
new_footer = '''        Spacer(Modifier.height(12.dp))
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            OutlinedButton(onClick = onExportAllData) { Text("BACKUP COMPLETO") }
            Button(onClick = onCreateCareer) { Text("＋  NOVA CARREIRA", fontWeight = FontWeight.ExtraBold) }
        }'''
if new_footer not in s:
    if s.count(old_footer) != 1: raise SystemExit("Unrecognized native save-selection footer")
    s = s.replace(old_footer, new_footer)
screen.write_text(s, encoding="utf-8")

host = project / "android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt"
s = host.read_text(encoding="utf-8")
if "fun onExportSave(id: String)" not in s:
    s = s.replace("    fun onOpenSave(id: String)\n    fun onCreateCareer()", "    fun onOpenSave(id: String)\n    fun onExportSave(id: String)\n    fun onCreateCareer()")
if "fun onExportAllData()" not in s:
    s = s.replace("    fun onExportSave(id: String)\n    fun onCreateCareer()", "    fun onExportSave(id: String)\n    fun onExportAllData()\n    fun onCreateCareer()")
if "onExportSave = actions::onExportSave" not in s:
    s = s.replace("                            onOpenSave = actions::onOpenSave,\n                            onCreateCareer", "                            onOpenSave = actions::onOpenSave,\n                            onExportSave = actions::onExportSave,\n                            onCreateCareer")
if "onExportAllData = actions::onExportAllData" not in s:
    s = s.replace("                            onExportSave = actions::onExportSave,\n                            onCreateCareer", "                            onExportSave = actions::onExportSave,\n                            onExportAllData = actions::onExportAllData,\n                            onCreateCareer")
host.write_text(s, encoding="utf-8")

activity = project / "android/app/src/main/java/com/futverse/app/MainActivity.java"
s = activity.read_text(encoding="utf-8")
if "@Override public void onExportSave(String id)" not in s:
    s = s.replace('                @Override public void onOpenSave(String id) { runLegacyShellAction("openSave", id); }', '                @Override public void onOpenSave(String id) { runLegacyShellAction("openSave", id); }\n                @Override public void onExportSave(String id) { exportLegacySave(id); }')
if "@Override public void onExportAllData()" not in s:
    s = s.replace("                @Override public void onExportSave(String id) { exportLegacySave(id); }", "                @Override public void onExportSave(String id) { exportLegacySave(id); }\n                @Override public void onExportAllData() { exportAllLegacyData(); }")
anchor = "    private void runLegacyShellAction(String action, String id) {"
methods = ""
if "private void exportLegacySave(String id)" not in s:
    methods += '''    private void exportLegacySave(String id) {
        WebView current = webView;
        if (current == null || !pageReady || id == null) return;
        String safeId = id.replaceAll("[^A-Za-z0-9_-]", "_");
        String fileName = "futverse-backup-" + safeId + ".json";
        String js = "(function(){var s=window.FutverseShell;if(!s||typeof s.exportSaveRaw!=='function')return false;var raw=s.exportSaveRaw(" + org.json.JSONObject.quote(id) + ");if(typeof raw!=='string')return false;window.FutverseAndroid.saveTextFile(" + org.json.JSONObject.quote(fileName) + ",'application/json',raw);return true;})()";
        current.evaluateJavascript(js, result -> {
            if ("false".equals(result)) Toast.makeText(this, "Não foi possível preparar o backup desta carreira.", Toast.LENGTH_LONG).show();
        });
    }

'''
if "private void exportAllLegacyData()" not in s:
    methods += '''    private void exportAllLegacyData() {
        WebView current = webView;
        if (current == null || !pageReady) return;
        String js = "(function(){var s=window.FutverseShell;if(!s||typeof s.exportStorageSnapshot!=='function')return false;var raw=s.exportStorageSnapshot();if(typeof raw!=='string')return false;window.FutverseAndroid.saveTextFile('futverse-storage-backup.json','application/json',raw);return true;})()";
        current.evaluateJavascript(js, result -> {
            if ("false".equals(result)) Toast.makeText(this, "Não foi possível preparar o backup completo.", Toast.LENGTH_LONG).show();
        });
    }

'''
if methods:
    if anchor not in s: raise SystemExit("Unrecognized MainActivity backup method insertion point")
    s = s.replace(anchor, methods + anchor, 1)
activity.write_text(s, encoding="utf-8")
print("Native per-career and complete local-storage backups installed.")
