const fs=require('node:fs'),path=require('node:path'),root=process.argv[2]||'.';
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const version=read('VERSION.txt'),readme=read('README.md'),leia=read('LEIA-ME-PTBR.txt');
const html=read('pwa/index.html'),manifest=JSON.parse(read('pwa/manifest.webmanifest')),nativeManifest=JSON.parse(read('android/app/src/main/assets/manifest.webmanifest'));
const gradle=read('android/app/build.gradle.kts'),core=read('tests/core-regression.test.cjs');
const sw=read('pwa/service-worker.js');
const checks=[
 ['engine lineage separately identified',version.includes('engine/data lineage V17.0.0')],
 ['Android package version matches Gradle',version.includes('Android versionName 1.0 Alpha')&&version.includes('Android versionCode 10')&&gradle.includes('versionCode = 10')&&gradle.includes('versionName = "1.0 Alpha"')],
 ['save format retained',version.includes('Save format 19')],
 ['visible package label synchronized',html.includes('APP 1.0 ALPHA</div>')&&!html.includes('APP 1.5.0</div>')],
 ['diagnostic package version synchronized',html.includes("appVersion:'1.0 Alpha'")&&core.includes("getInterfaceDiagnostics().appVersion,'1.0 Alpha'")],
 ['PWA manifest version synchronized',manifest.version==='1.0.0-alpha'&&nativeManifest.version==='1.0.0-alpha'],
 ['PWA cache key advanced',sw.includes("const CACHE_NAME = 'futverse-pwa-v14';")],
 ['README describes mixed Compose/WebView architecture',readme.includes('Jetpack Compose')&&readme.includes('WebView/PWA')&&readme.includes('migração integral')],
 ['README avoids offline guarantee',readme.includes('não foi certificado')&&!/PWA offline\./i.test(readme.slice(0,400))],
 ['real roster coverage accurately disclosed',readme.includes('172 observações')&&readme.includes('não há cobertura global de elencos reais verificada')],
 ['club inventory aliases explicitly disclosed',readme.includes('1.645 nomes')&&readme.includes('1.643')&&readme.includes('2 grupos de aliases')],
 ['PT-BR readme warns about debug signing and backup',leia.includes('assinaturas diferentes')&&leia.includes('backup JSON')],
 ['native package and data lineage are not conflated',readme.includes('V17.0.0')&&readme.includes('1.0 Alpha')&&leia.includes('versionCode: 10')],
 ['old README preserved as historical reference',fs.existsSync(path.join(root,'docs/historical/README-V16.1.1-HISTORICAL.md'))&&read('docs/historical/README-V16.1.1-HISTORICAL.md').includes('127/128')&&read('docs/historical/README-V16.1.1-HISTORICAL.md').includes('5 MiB')],
 ['old PT-BR readme preserved as historical reference',fs.existsSync(path.join(root,'docs/historical/LEIA-ME-V16.1.1-HISTORICAL.txt'))&&read('docs/historical/LEIA-ME-V16.1.1-HISTORICAL.txt').includes('V16.1.1')&&read('docs/historical/LEIA-ME-V16.1.1-HISTORICAL.txt').includes('1.4.2')]
];
let failed=0;
for(const [label,ok] of checks){console.log((ok?'PASS ':'FAIL ')+label);if(!ok)failed++;}
console.log((checks.length-failed)+'/'+checks.length+' release metadata checks passed.');
if(failed)process.exit(1);
