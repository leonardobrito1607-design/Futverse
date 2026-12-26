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
export_functions = "  const exportSaveRaw=id=>{const key=storageKey(id);const raw=safeGet(key);return typeof raw==='string'&&raw&&readData(key)?raw:null;};\\n  const exportStorageSnapshot=()=>{if(!storageUsable)return null;const keys=safeKeys();return JSON.stringify({schema:'futverse-storage-snapshot',version:1,createdAt:new Date().toISOString(),entries:keys.map(key=>({key,value:safeGet(key)}))});};\\n"
if api_full not in s:
    if s.count(api_base) == 1:
        s = s.replace(api_base, export_functions + api_full)
    elif s.count(api_per_save) == 1:
        s = s.replace(api_per_save, "  const exportStorageSnapshot=()=>{if(!storageUsable)return null;const keys=safeKeys();return JSON.stringify({schema:'futverse-storage-snapshot',version:1,createdAt:new Date().toISOString(),entries:keys.map(key=>({key,value:safeGet(key)}))});};\\n" + api_full)
    else:
        raise SystemExit("Unrecognized FutverseShell API for complete backup")
html.write_text(s, encoding="utf-8")
screen = project / "android/app/src/main/java/com/futverse/app/presentation/NativeSaveSelectionScreen.kt"
s = screen.read_text(encoding="utf-8")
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
if "fun onExportAllData()" not in s:
    s = s.replace("    fun onExportSave(id: String)\n    fun onCreateCareer()", "    fun onExportSave(id: String)\n    fun onExportAllData()\n    fun onCreateCareer()")
if "onExportAllData = actions::onExportAllData" not in s:
    s = s.replace("                            onExportSave = actions::onExportSave,\n                            onCreateCareer", "                            onExportSave = actions::onExportSave,\n                            onExportAllData = actions::onExportAllData,\n                            onCreateCareer")
host.write_text(s, encoding="utf-8")
activity = project / "android/app/src/main/java/com/futverse/app/MainActivity.java"
s = activity.read_text(encoding="utf-8")
if "@Override public void onExportAllData()" not in s:
    s = s.replace("                @Override public void onExportSave(String id) { exportLegacySave(id); }", "                @Override public void onExportSave(String id) { exportLegacySave(id); }\n                @Override public void onExportAllData() { exportAllLegacyData(); }")
if "private void exportAllLegacyData()" not in s:
    anchor = "    private void exportLegacySave(String id) {"
    method = '''    private void exportAllLegacyData() {
        WebView current = webView;
        if (current == null || !pageReady) return;
        String js = "(function(){var s=window.FutverseShell;if(!s||typeof s.exportStorageSnapshot!=='function')return false;var raw=s.exportStorageSnapshot();if(typeof raw!=='string')return false;window.FutverseAndroid.saveTextFile('futverse-storage-backup.json','application/json',raw);return true;})()";
        current.evaluateJavascript(js, result -> {
            if ("false".equals(result)) Toast.makeText(this, "Não foi possível preparar o backup completo.", Toast.LENGTH_LONG).show();
        });
    }

'''
    if s.count(anchor) != 1: raise SystemExit("Unrecognized MainActivity complete-backup insertion point")
    s = s.replace(anchor, method + anchor)
activity.write_text(s, encoding="utf-8")
print("Native per-career and complete local-storage backups installed.")
