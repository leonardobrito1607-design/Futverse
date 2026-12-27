const fs=require('fs'),path=require('path'),root=process.argv[2];
const host=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt'),'utf8');
const screens=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeInfoScreens.kt'),'utf8');
const activity=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/MainActivity.java'),'utf8');
const settingsLine=host.split(String.fromCharCode(10)).find(line=>line.includes('NativeSettingsScreen'))||'NO_NATIVE_SETTINGS_CALL';
if(!host.includes('onIntegrity: () => Unit')&&!host.includes('onIntegrity')) console.log('DEBUG_SETTINGS_LINE='+settingsLine);
for(const [ok,msg] of [
 [host.includes('"settings" -> NativeSettingsScreen(onBack = ::showLauncher, onIntegrity = { actions.onCareerDashboardAction("navigate", "integrity") })'),'Settings must render natively'],
 [host.includes('"about" -> NativeAboutScreen(onBack = ::showLauncher)'),'About must render natively'],
 [host.includes('onSettings = { screen = "settings" }')&&host.includes('onAbout = { screen = "about" }'),'Launcher actions must navigate to native screens'],
 [screens.includes('fun NativeSettingsScreen(')&&screens.includes('fun NativeAboutScreen('),'Native screen composables missing'],
 [screens.includes('Paisagem fixa')&&screens.includes('Tela imersiva'),'Settings must accurately describe Android behavior'],
 [screens.includes('onIntegrity: () -> Unit')&&screens.includes('ABRIR CENTRAL DE INTEGRIDADE'),'Settings must expose the Integridade entry'],
 [host.includes('onCareerDashboardAction("navigate", "integrity")'),'Integridade must route through the native bridge'],
 [activity.includes('"integrity".equals(value)'),'Activity must reveal the simulator diagnostics screen'],
 [fs.readFileSync(path.join(root,'pwa/index.html'),'utf8').includes("['home','integrity'].includes(value)"),'PWA bridge must expose the existing Integridade diagnostics view'],
 [!activity.includes('onSettings() { showLegacyMenuAction("settings"); }')&&!activity.includes('onAbout() { showLegacyMenuAction("about"); }'),'About/settings should not be routed through the legacy menu'],
 [host.includes('fun handleSystemBack(): Boolean'),'Native screens must handle Android system back'],
 [activity.includes('nativeShell.handleSystemBack()'),'Activity must delegate system back to native shell']
]) if(!ok) throw Error(msg);
console.log('PASS: native Settings/About screens and Compose-only launcher navigation.');
