const fs=require('fs'),path=require('path'),root=process.argv[2];
const a=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/MainActivity.java'),'utf8');
const h=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt'),'utf8');
for(const [ok,msg] of [[a.includes('new NativeShellHostView(this, new NativeShellActions()'),'Activity must host Compose shell'],[a.includes('inspectLegacySaves((inventory, error)'),'Play must inspect real saves'],[a.includes('NativeSaveInventoryMapperKt.toNativeSaveInventoryUiState(inventory)'),'Java must call Kotlin mapper facade'],[a.includes('runLegacyShellAction("openSave", id)'),'Open must use validated bridge'],[h.includes('NativeSaveSelectionScreen(')&&h.includes('NativeLauncherScreen('),'Host must render launcher and saves'],[a.includes('extends ComponentActivity')&&a.includes('import androidx.activity.ComponentActivity;'),'MainActivity must provide the AndroidX view-tree lifecycle'],[!h.includes('ViewTreeLifecycleOwner')&&!h.includes('LifecycleOwner'),'Compose host must inherit Activity lifecycle instead of duplicating it'],[h.includes('addView(composeView, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))'),'ComposeView must be attached to the Activity view hierarchy']]) if(!ok) throw Error(msg);
const p=fs.readFileSync(path.join(root,'pwa/index.html'),'utf8'),x=fs.readFileSync(path.join(root,'android/app/src/main/assets/index.html'),'utf8');
for(const s of [p,x]) if(!s.includes('inspectStorageReadOnly,exportStorageSnapshot,exportSaveRaw,openSave,createCareer')) throw Error('Shell API missing validated actions');
if(!a.includes('nativeShell.showLauncher()')) throw Error('Launcher ready hook missing');

for (const [ok,msg] of [
  [a.includes("next.setAlpha(0f);"),"Legacy WebView must be transparent before the first frame"],
  [a.includes("next.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS);"),"Hidden WebView must not expose duplicate accessibility nodes"],
  [a.includes("nativeShell.showLauncher();"),"Native shell must be shown before the legacy document is ready"],
  [a.includes("current.setAlpha(0f);"),"Legacy engine actions must execute behind the native shell"],
  [!a.includes("nativeShell.setVisibility(View.GONE)"),"Legacy actions must never hide the native shell"],
  [!a.includes("current.setAlpha(1f)"),"Legacy actions must never reveal the legacy UI"],\n  [!a.includes("nativeShell.setVisibility(View.GONE)"),"No native action may hide Compose to show the old UI"]
]) if(!ok) throw Error(msg);

console.log('PASS: native Compose launcher, real read-only save inventory and validated career actions are wired.');
