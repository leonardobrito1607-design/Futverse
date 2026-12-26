#!/usr/bin/env python3
"""Add a byte-preserving backup action for each validated native save slot."""
from pathlib import Path
import sys
project = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
html = project / "pwa/index.html"
s = html.read_text(encoding="utf-8")
old_api = "  const api={getActiveId:activeId,getStorageKey:()=>storageKey(activeId()),syncCurrentSave,allSlots,inspectStorageReadOnly,openSave,createCareer,isCareerLaunched:()=>runtimeLaunched,storageAvailable:()=>storageUsable};"
new_api = "  const exportSaveRaw=id=>{const key=storageKey(id);const raw=safeGet(key);return typeof raw==='string'&&raw&&readData(key)?raw:null;};\n" + old_api.replace("inspectStorageReadOnly,openSave", "inspectStorageReadOnly,exportSaveRaw,openSave")
if new_api not in s:
    if s.count(old_api) != 1: raise SystemExit("Unrecognized FutverseShell API for save export")
    s = s.replace(old_api, new_api)
html.write_text(s, encoding="utf-8")
screen = project / "android/app/src/main/java/com/futverse/app/presentation/NativeSaveSelectionScreen.kt"
s = screen.read_text(encoding="utf-8")
s = s.replace("    onOpenSave: (String) -> Unit,\n    onCreateCareer: () -> Unit,", "    onOpenSave: (String) -> Unit,\n    onExportSave: (String) -> Unit,\n    onCreateCareer: () -> Unit,")
old_button = '                        Button(onClick = { onOpenSave(save.id) }) { Text("ABRIR", fontWeight = FontWeight.ExtraBold) }'
new_button = '''                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            OutlinedButton(onClick = { onExportSave(save.id) }) { Text("BACKUP") }
                            Button(onClick = { onOpenSave(save.id) }) { Text("ABRIR", fontWeight = FontWeight.ExtraBold) }
                        }'''
if new_button not in s:
    if s.count(old_button) != 1: raise SystemExit("Unrecognized save card action row")
    s = s.replace(old_button, new_button)
screen.write_text(s, encoding="utf-8")
host = project / "android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt"
s = host.read_text(encoding="utf-8")
s = s.replace("    fun onOpenSave(id: String)\n    fun onCreateCareer()", "    fun onOpenSave(id: String)\n    fun onExportSave(id: String)\n    fun onCreateCareer()")
s = s.replace("                            onOpenSave = actions::onOpenSave,\n                            onCreateCareer", "                            onOpenSave = actions::onOpenSave,\n                            onExportSave = actions::onExportSave,\n                            onCreateCareer")
host.write_text(s, encoding="utf-8")
activity = project / "android/app/src/main/java/com/futverse/app/MainActivity.java"
s = activity.read_text(encoding="utf-8")
if "@Override public void onExportSave(String id)" not in s:
    s = s.replace('                @Override public void onOpenSave(String id) { runLegacyShellAction("openSave", id); }', '                @Override public void onOpenSave(String id) { runLegacyShellAction("openSave", id); }\n                @Override public void onExportSave(String id) { exportLegacySave(id); }')
if "private void exportLegacySave(String id)" not in s:
    anchor = "    private void runLegacyShellAction(String action, String id) {"
    method = '''    private void exportLegacySave(String id) {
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
    if s.count(anchor) != 1: raise SystemExit("Unrecognized MainActivity bridge insertion point")
    s = s.replace(anchor, method + anchor)
activity.write_text(s, encoding="utf-8")
print("Native per-career raw JSON backup action installed.")
