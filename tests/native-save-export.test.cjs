const fs=require('fs'),path=require('path'),root=process.argv[2];
const html=fs.readFileSync(path.join(root,'pwa/index.html'),'utf8');
const match=html.match(/const exportSaveRaw=id=>\{([\s\S]*?)\};\n  const api=/);
if(!match) throw Error('Raw save export API missing');
const raw=' { "formatVersion":19, "state":{"season":2027} } ';
const api=new Function('storageKey','safeGet','readData',`return id=>{ ${match[1]} };`)(id=>id==='principal'?'footballUniverse2027':'futverseCareerSlotV1_'+id,key=>key==='footballUniverse2027'?raw:null,key=>key==='footballUniverse2027'?{state:{season:2027}}:null);
if(api('principal')!==raw) throw Error('Backup must preserve the exact original JSON string');
if(api('missing')!==null) throw Error('Missing save must not export');
const invalid=new Function('storageKey','safeGet','readData',`return id=>{ ${match[1]} };`)(id=>'footballUniverse2027',()=>'{broken',()=>null);
if(invalid('principal')!==null) throw Error('Invalid save must not be presented as a validated backup');
const screen=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeSaveSelectionScreen.kt'),'utf8');
const host=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt'),'utf8');
const activity=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/MainActivity.java'),'utf8');
for(const [ok,msg] of [
 [screen.includes('onExportSave: (String) -> Unit')&&screen.includes('onExportSave(save.id)'),'Save card must expose backup action'],
 [host.includes('onExportSave = actions::onExportSave'),'Compose host must wire backup callback'],
 [activity.includes('exportLegacySave(id)')&&activity.includes('FutverseAndroid.saveTextFile'),'Android must hand raw JSON to document picker'],
 [activity.split('@Override public void onExportSave(String id)').length===2,'Backup callback must be added exactly once'],
 [html.includes('inspectStorageReadOnly,exportSaveRaw,openSave'),'Export API must be exposed on FutverseShell']
]) if(!ok) throw Error(msg);
console.log('PASS: per-save backup exports exact validated JSON without mutating local storage.');
