#!/usr/bin/env python3
"""Wire guarded snapshot restoration to Android SAF and native confirmation."""
from pathlib import Path
import sys
p=Path(sys.argv[1] if len(sys.argv)>1 else ".")
ap=p/"android/app/src/main/java/com/futverse/app/MainActivity.java"
hp=p/"android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt"
sp=p/"android/app/src/main/java/com/futverse/app/presentation/NativeSaveSelectionScreen.kt"
a=ap.read_text(encoding="utf-8"); h=hp.read_text(encoding="utf-8"); s=sp.read_text(encoding="utf-8")
# Compose action.
if "fun onRestoreSnapshot()" not in h: h=h.replace("    fun onExportAllData()\n","    fun onExportAllData()\n    fun onRestoreSnapshot()\n")
if "onRestoreSnapshot = actions::onRestoreSnapshot" not in h: h=h.replace("                            onExportAllData = actions::onExportAllData,\n","                            onExportAllData = actions::onExportAllData,\n                            onRestoreSnapshot = actions::onRestoreSnapshot,\n")
if "onRestoreSnapshot: () -> Unit" not in s: s=s.replace("    onExportAllData: () -> Unit,\n","    onExportAllData: () -> Unit,\n    onRestoreSnapshot: () -> Unit,\n")
if 'Text("RESTAURAR BACKUP")' not in s:
    s=s.replace('            OutlinedButton(onClick = onExportAllData) { Text("BACKUP COMPLETO") }','            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {\n                OutlinedButton(onClick = onExportAllData) { Text("BACKUP COMPLETO") }\n                OutlinedButton(onClick = onRestoreSnapshot) { Text("RESTAURAR BACKUP") }\n            }')
# Java imports and fields.
if "import android.app.AlertDialog;" not in a: a=a.replace("import android.app.Activity;\n","import android.app.Activity;\nimport android.app.AlertDialog;\n")
if "import java.io.ByteArrayOutputStream;" not in a: a=a.replace("import java.io.OutputStream;\n","import java.io.OutputStream;\nimport java.io.ByteArrayOutputStream;\nimport java.io.InputStream;\n")
if "REQUEST_RESTORE_JSON" not in a: a=a.replace("    private static final int REQUEST_CREATE_JSON = 4102;\n","    private static final int REQUEST_CREATE_JSON = 4102;\n    private static final int REQUEST_RESTORE_JSON = 4103;\n    private static final int MAX_RESTORE_BYTES = 64 * 1024 * 1024;\n")
if "private String pendingRestoreContents;" not in a: a=a.replace("    private String pendingExportContents;\n","    private String pendingExportContents;\n    private String pendingRestoreContents;\n    private boolean pendingRestoreAfterBackup = false;\n")
if "@Override public void onRestoreSnapshot()" not in a:
    anchor='                @Override public void onExportAllData() { exportAllLegacyData(); }\n'
    if a.count(anchor)!=1: raise SystemExit("Unrecognized native actions insertion point")
    a=a.replace(anchor,anchor+'                @Override public void onRestoreSnapshot() { chooseSnapshotToRestore(); }\n')
# JavaScript bridge stores large JSON natively; it is not embedded into evaluateJavascript source.
if "getPendingRestoreSnapshot()" not in a:
    anchor="        @JavascriptInterface\n        public String getAppVersion() {"
    bridge="""        @JavascriptInterface
        public String getPendingRestoreSnapshot() { return pendingRestoreContents; }

        @JavascriptInterface
        public void onSnapshotRestoreCompleted(boolean success, String message) {
            runOnUiThread(() -> {
                pendingRestoreContents = null;
                pendingRestoreAfterBackup = false;
                Toast.makeText(MainActivity.this, message == null ? (success ? "Backup restaurado." : "Não foi possível restaurar o backup.") : message, Toast.LENGTH_LONG).show();
                if (success && nativeShell != null) inspectLegacySaves((inventory, error) -> {
                    if (error == null && inventory != null) nativeShell.showSaves(NativeSaveInventoryMapperKt.toNativeSaveInventoryUiState(inventory));
                });
            });
        }

"""
    if a.count(anchor)!=1: raise SystemExit("Unrecognized bridge insertion point")
    a=a.replace(anchor,bridge+anchor)
if "private void chooseSnapshotToRestore()" not in a:
    anchor="    private void exportLegacySave(String id) {"
    methods=r'''    private void chooseSnapshotToRestore() {
        if (webView == null || !pageReady || pendingRestoreContents != null) {
            Toast.makeText(this, "A restauração não está disponível neste momento.", Toast.LENGTH_LONG).show(); return;
        }
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE); intent.setType("application/json");
        intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        try { startActivityForResult(intent, REQUEST_RESTORE_JSON); }
        catch (ActivityNotFoundException exception) { Toast.makeText(this, "Não foi possível abrir o seletor de backups.", Toast.LENGTH_LONG).show(); }
    }

    private String readRestoreDocument(Uri uri) throws Exception {
        try (InputStream input=getContentResolver().openInputStream(uri); ByteArrayOutputStream output=new ByteArrayOutputStream()) {
            if (input==null) throw new IllegalStateException("Não foi possível ler o arquivo selecionado.");
            byte[] buffer=new byte[8192]; int total=0,count;
            while ((count=input.read(buffer))!=-1) {
                total+=count;
                if (total>MAX_RESTORE_BYTES) throw new IllegalArgumentException("O backup ultrapassa o limite de 64 MB.");
                output.write(buffer,0,count);
            }
            return StandardCharsets.UTF_8.newDecoder().onMalformedInput(java.nio.charset.CodingErrorAction.REPORT)
                .onUnmappableCharacter(java.nio.charset.CodingErrorAction.REPORT)
                .decode(java.nio.ByteBuffer.wrap(output.toByteArray())).toString();
        }
    }

    private void previewSnapshotRestore(String raw) {
        pendingRestoreContents=raw; WebView current=webView;
        if (current==null || !pageReady) { pendingRestoreContents=null; return; }
        current.evaluateJavascript("(function(){var s=window.FutverseShell;if(!s||typeof s.previewStorageSnapshot!=='function')return null;return JSON.stringify(s.previewStorageSnapshot(window.FutverseAndroid.getPendingRestoreSnapshot()));})()", result -> {
            if (result==null || "null".equals(result) || "false".equals(result)) {
                pendingRestoreContents=null; Toast.makeText(this,"Este arquivo não é um backup completo válido do Futverse.",Toast.LENGTH_LONG).show(); return;
            }
            try {
                Object decoded=new org.json.JSONTokener(result).nextValue();
                if (!(decoded instanceof String)) throw new IllegalArgumentException("Prévia inválida.");
                org.json.JSONObject preview=new org.json.JSONObject((String)decoded);
                if (!preview.optBoolean("ok",false)) throw new IllegalArgumentException(preview.optString("message","Backup inválido."));
                org.json.JSONObject counts=preview.optJSONObject("summary");
                if (counts==null) throw new IllegalArgumentException("A prévia do backup está incompleta.");
                String createdAt=counts.optString("createdAt","Data não informada");
                long rawBytes=counts.optLong("rawBytes",-1L);
                String fileSize=rawBytes>=0?String.format(java.util.Locale.getDefault(),"%.2f MB",rawBytes/(1024.0*1024.0)):"Tamanho não informado";
                String summary="Arquivo validado.\n"+
                    "Criado em: "+createdAt+"\n"+
                    "Tamanho: "+fileSize+"\n\n"+
                    "Chaves: "+counts.optInt("entryCount")+"\n"+
                    "Carreiras: "+counts.optInt("saveKeyCount")+"\n"+
                    "Metadados: "+counts.optInt("metadataKeyCount")+"\n"+
                    "Chaves não classificadas: "+counts.optInt("unknownKeyCount")+"\n\n"+
                    "A restauração substituirá todos os dados locais do Futverse. Antes disso, será solicitado um backup emergencial do estado atual. Se o backup emergencial for cancelado ou falhar, nada será restaurado.";
                new AlertDialog.Builder(this).setTitle("Prévia do backup").setMessage(summary)
                    .setNegativeButton("CANCELAR",(dialog,which)->pendingRestoreContents=null)
                    .setPositiveButton("CONTINUAR",(dialog,which)->requestEmergencyBackup())
                    .setOnCancelListener(dialog->pendingRestoreContents=null).show();
            } catch(Exception exception) {
                pendingRestoreContents=null; Toast.makeText(this,"Backup recusado: "+exception.getMessage(),Toast.LENGTH_LONG).show();
            }
        });
    }

    private void requestEmergencyBackup() {
        WebView current=webView;
        if (current==null || !pageReady || pendingRestoreContents==null) { pendingRestoreContents=null; return; }
        pendingRestoreAfterBackup=true;
        current.evaluateJavascript("(function(){var s=window.FutverseShell;if(!s||typeof s.exportStorageSnapshot!=='function')return false;var raw=s.exportStorageSnapshot();if(typeof raw!=='string')return false;window.FutverseAndroid.saveTextFile('futverse-emergency-before-restore.json','application/json',raw);return true;})()", result -> {
            if ("false".equals(result)) {
                pendingRestoreAfterBackup=false; pendingRestoreContents=null;
                Toast.makeText(this,"Não foi possível preparar o backup emergencial. A restauração foi cancelada.",Toast.LENGTH_LONG).show();
            }
        });
    }

    private void executePendingSnapshotRestore() {
        WebView current=webView;
        if (current==null || !pageReady || pendingRestoreContents==null) { pendingRestoreContents=null; pendingRestoreAfterBackup=false; return; }
        current.evaluateJavascript("(function(){try{var s=window.FutverseShell;if(!s||typeof s.restoreStorageSnapshot!=='function'){window.FutverseAndroid.onSnapshotRestoreCompleted(false,'Mecanismo de restauração indisponível.');return;}Promise.resolve(s.restoreStorageSnapshot(window.FutverseAndroid.getPendingRestoreSnapshot(),async()=>true,true)).then(r=>window.FutverseAndroid.onSnapshotRestoreCompleted(!!(r&&r.ok),r&&r.message?r.message:(r&&r.ok?'Backup restaurado com sucesso.':'Falha na restauração.'))).catch(e=>window.FutverseAndroid.onSnapshotRestoreCompleted(false,'Falha na restauração: '+String(e)));}catch(e){window.FutverseAndroid.onSnapshotRestoreCompleted(false,'Falha ao iniciar a restauração: '+String(e));}})()",null);
    }

'''
    if a.count(anchor)!=1: raise SystemExit("Unrecognized MainActivity restore method insertion point")
    a=a.replace(anchor,methods+anchor)
if "if (requestCode == REQUEST_RESTORE_JSON)" not in a:
    anchor="        if (requestCode == REQUEST_OPEN_JSON) {"
    block="""        if (requestCode == REQUEST_RESTORE_JSON) {
            Uri uri=(resultCode==RESULT_OK && data!=null)?data.getData():null;
            if (uri==null) return;
            try { previewSnapshotRestore(readRestoreDocument(uri)); }
            catch(Exception exception) { pendingRestoreContents=null; Toast.makeText(this,"Não foi possível ler o backup: "+exception.getMessage(),Toast.LENGTH_LONG).show(); }
            return;
        }
"""
    if a.count(anchor)!=1: raise SystemExit("Unrecognized onActivityResult insertion point")
    a=a.replace(anchor,block+anchor)
old='''            if (uri == null || contents == null) return;
            try (OutputStream output = getContentResolver().openOutputStream(uri, "w")) {
                if (output == null) throw new IllegalStateException("Não foi possível abrir o destino do backup.");
                output.write(contents.getBytes(StandardCharsets.UTF_8));
                output.flush();
                Toast.makeText(this, "Backup do Futverse exportado com sucesso.", Toast.LENGTH_LONG).show();
            } catch (Exception exception) {
                Toast.makeText(this, "Falha ao salvar o backup: " + exception.getMessage(), Toast.LENGTH_LONG).show();
            }
'''
new='''            if (uri == null || contents == null) {
                if (pendingRestoreAfterBackup) { pendingRestoreAfterBackup=false; pendingRestoreContents=null; Toast.makeText(this,"Backup emergencial cancelado. Nenhum dado foi restaurado.",Toast.LENGTH_LONG).show(); }
                return;
            }
            boolean emergencyBackup=pendingRestoreAfterBackup;
            try (OutputStream output=getContentResolver().openOutputStream(uri,"w")) {
                if (output==null) throw new IllegalStateException("Não foi possível abrir o destino do backup.");
                output.write(contents.getBytes(StandardCharsets.UTF_8)); output.flush();
            } catch(Exception exception) {
                if (emergencyBackup) { pendingRestoreAfterBackup=false; pendingRestoreContents=null; }
                Toast.makeText(this,"Falha ao salvar o backup: "+exception.getMessage()+(emergencyBackup?". Restauração cancelada.":""),Toast.LENGTH_LONG).show();
                return;
            }
            if (emergencyBackup) { Toast.makeText(this,"Backup emergencial salvo. Iniciando restauração segura.",Toast.LENGTH_SHORT).show(); executePendingSnapshotRestore(); }
            else Toast.makeText(this,"Backup do Futverse exportado com sucesso.",Toast.LENGTH_LONG).show();
'''
if old in a: a=a.replace(old,new)
elif "Backup emergencial salvo. Iniciando restauração segura." not in a: raise SystemExit("Unrecognized SAF export completion block")
ap.write_text(a,encoding="utf-8"); hp.write_text(h,encoding="utf-8"); sp.write_text(s,encoding="utf-8")
print("Integrated bounded Android SAF snapshot restore and mandatory emergency backup.")
