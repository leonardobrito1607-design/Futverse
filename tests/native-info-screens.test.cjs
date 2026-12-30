const fs=require('fs'),path=require('path'),root=process.argv[2];
const host=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt'),'utf8');
const screens=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeInfoScreens.kt'),'utf8');
const activity=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/MainActivity.java'),'utf8');
const settingsLine=host.split(String.fromCharCode(10)).find(line=>line.includes('NativeSettingsScreen'))||'NO_NATIVE_SETTINGS_CALL';
if(!host.includes('onIntegrity: () => Unit')&&!host.includes('onIntegrity')) console.log('DEBUG_SETTINGS_LINE='+settingsLine);
for(const [ok,msg] of [
 [host.includes('"settings" -> NativeSettingsScreen(onBack = ::showLauncher)'),'Settings must render natively'],
 [host.includes('"about" -> NativeAboutScreen(onBack = ::showLauncher)'),'About must render natively'],
 [host.includes('onSettings = { screen = "settings" }')&&host.includes('onAbout = { screen = "about" }'),'Launcher actions must navigate to native screens'],
 [screens.includes('fun NativeSettingsScreen(')&&screens.includes('fun NativeAboutScreen('),'Native screen composables missing'],
 [screens.includes('VERSÃO 1.0 ALPHA')&&!screens.includes('RECONSTRUÇÃO NATIVA EM DESENVOLVIMENTO'),'About screen must identify the intended Alpha release accurately'],
 [screens.includes('football-logos.cc')&&screens.includes('TheSportsDB')&&screens.includes('Wikimedia Commons'),'About screen must visibly attribute the third-party crest sources'],
 [screens.includes('LocalUriHandler')&&screens.includes('https://football-logos.cc'),'About screen must provide a clickable link to the primary crest source'],
 [screens.includes('Paisagem fixa')&&screens.includes('Tela imersiva'),'Settings must accurately describe Android behavior'],
 [!screens.includes('ABRIR CENTRAL DE INTEGRIDADE')&&!host.includes('"integrity"'),'Settings must not expose a diagnostics destination that is not implemented natively'],
 [!activity.includes('onSettings() { showLegacyMenuAction("settings"); }')&&!activity.includes('onAbout() { showLegacyMenuAction("about"); }'),'About/settings should not be routed through the legacy menu'],
 [host.includes('fun handleSystemBack(): Boolean'),'Native screens must handle Android system back'],
 [activity.includes('nativeShell.handleSystemBack()'),'Activity must delegate system back to native shell']
]) if(!ok) throw Error(msg);
console.log('PASS: native Settings/About screens and Compose-only launcher navigation; unavailable diagnostics entry remains hidden.');
