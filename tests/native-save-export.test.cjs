const fs=require('fs'),path=require('path'),root=process.argv[2];
const html=fs.readFileSync(path.join(root,'pwa/index.html'),'utf8');
const match=html.match(/const exportSaveRaw=id=>\{([\s\S]*?)\};\n  const exportStorageSnapshot=/);
if(!match) throw Error('Raw save export API missing');
const raw=' { "formatVersion":19, "state":{"season":2027} } ';
const api=new Function('storageKey','safeGet','readData','return id=>{'+match[1]+'};')(id=>id==='principal'?'footballUniverse2027':'futverseCareerSlotV1_'+id,key=>key==='footballUniverse2027'?raw:null,key=>key==='footballUniverse2027'?{state:{season:2027}}:null);
if(api('principal')!==raw) throw Error('Backup must preserve the exact original JSON string');
if(api('missing')!==null) throw Error('Missing save must not export');
const invalid=new Function('storageKey','safeGet','readData','return id=>{'+match[1]+'};')(id=>'footballUniverse2027',()=>'{broken',()=>null);
if(invalid('principal')!==null) throw Error('Invalid save must not be presented as a validated backup');
const snapshotMatch=html.match(/const exportStorageSnapshot=\(\)=>\{([\s\S]*?)\};[\s\S]*?const api=/);
if(!snapshotMatch) throw Error('Complete storage snapshot API missing');
const entries=[['footballUniverse2027',raw],['futverseCareerSlotsMetaV1','{"principal":{"name":"Main"}}'],['unknown-plugin-key','opaque-value']];
const makeSnapshot=new Function('storageUsable','safeKeys','safeGet','return ()=>{'+snapshotMatch[1]+'};');
const snapshot=JSON.parse(makeSnapshot(true,()=>entries.map(x=>x[0]),key=>entries.find(x=>x[0]===key)?.[1]??null)());
if(snapshot.schema!=='futverse-storage-snapshot'||snapshot.version!==1) throw Error('Complete backup schema missing');
for(const [key,value] of entries) if(!snapshot.entries.some(x=>x.key===key&&x.value===value)) throw Error('Complete backup omitted or changed '+key);
if(makeSnapshot(false,()=>[],()=>null)()!==null) throw Error('Unavailable storage must not create an empty false backup');
if(makeSnapshot(true,()=>['partial-key'],()=>null)()!==null) throw Error('Read failure must not create an incomplete snapshot');
const screen=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeSaveSelectionScreen.kt'),'utf8');
const host=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt'),'utf8');
const activity=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/MainActivity.java'),'utf8');
for(const [ok,msg] of [
 [screen.includes('onExportSave: (String) -> Unit')&&screen.includes('onExportSave(save.id)'),'Save card must expose backup action'],
 [screen.includes('onExportAllData: () -> Unit')&&screen.includes('onClick = onExportAllData'),'Save list must expose complete backup action'],
 [host.includes('onExportSave = actions::onExportSave')&&host.includes('onExportAllData = actions::onExportAllData'),'Compose host must wire backup callbacks'],
 [activity.includes('exportLegacySave(id)')&&activity.includes('FutverseAndroid.saveTextFile'),'Android must hand per-career JSON to document picker'],
 [activity.includes('exportAllLegacyData()')&&activity.includes('futverse-storage-backup.json'),'Android must hand full snapshot to document picker'],
 [html.includes('inspectStorageReadOnly,exportStorageSnapshot,exportSaveRaw,openSave'),'Both export APIs must be exposed on FutverseShell'],
 [activity.split('@Override public void onExportSave(String id)').length===2&&activity.split('@Override public void onExportAllData()').length===2,'Backup callbacks must be added exactly once']
]) if(!ok) throw Error(msg);
console.log('PASS: per-save and complete storage backups preserve source values without mutating local storage.');
