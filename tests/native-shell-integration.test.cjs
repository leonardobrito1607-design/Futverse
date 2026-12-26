const fs=require('fs'),path=require('path'),root=process.argv[2];
const a=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/MainActivity.java'),'utf8');
const h=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt'),'utf8');
for(const [ok,msg] of [[a.includes('new NativeShellHostView(this, new NativeShellActions()'),'Activity must host Compose shell'],[a.includes('inspectLegacySaves((inventory, error)'),'Play must inspect real saves'],[a.includes('NativeSaveInventoryMapperKt.toNativeSaveInventoryUiState(inventory)'),'Java must call Kotlin mapper facade'],[a.includes('runLegacyShellAction("openSave", id)'),'Open must use validated bridge'],[h.includes('NativeSaveSelectionScreen(')&&h.includes('NativeLauncherScreen('),'Host must render launcher and saves']]) if(!ok) throw Error(msg);
const p=fs.readFileSync(path.join(root,'pwa/index.html'),'utf8'),x=fs.readFileSync(path.join(root,'android/app/src/main/assets/index.html'),'utf8');
for(const s of [p,x]) if(!s.includes('inspectStorageReadOnly,openSave,createCareer')) throw Error('Shell API missing validated actions');
if((a.match(/view\\.setAlpha\\(0f\\); nativeShell\\.showLauncher\\(\\);/g)||[]).length!==1) throw Error('Launcher ready hook duplicated');
console.log('PASS: native Compose launcher, real read-only save inventory and validated career actions are wired.');
