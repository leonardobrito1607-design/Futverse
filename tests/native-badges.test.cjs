const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const root = process.argv[2];
assert.ok(root, 'project root is required');
const pwa = fs.readFileSync(path.join(root,'pwa/index.html'),'utf8');
const android = fs.readFileSync(path.join(root,'android/app/src/main/assets/index.html'),'utf8');
const start = pwa.indexOf('  function nativeClubBadgeSnapshot(');
const end = pwa.indexOf('  function nativeCareerSectionSnapshot(', start);
assert.ok(start >= 0 && end > start, 'native crest bridge helpers must exist');
const helpers = pwa.slice(start,end);
assert.equal(android.slice(android.indexOf('  function nativeClubBadgeSnapshot('),android.indexOf('  function nativeCareerSectionSnapshot(')),helpers,'PWA and Android must share identical badge mapping helpers');

const context = {
  normalizeName: value => String(value || '').normalize('NFD').toLowerCase().replace(/[^a-z0-9]/g,''),
  nativeOfflineBadgeHash: value => { let h=2166136261; for (const ch of String(value || '')) { h ^= ch.codePointAt(0); h = Math.imul(h,16777619); } return (h >>> 0).toString(16).padStart(8,'0'); },
  clubLogoCompetitionOverrides: {},
  clubLogoIndex: { santos:'https://logos.example/santos.png', palmeiras:'https://logos.example/palmeiras.png' },
  clubLogoBackupIndex: { santos:'https://backup.example/santos.png', flamengo:'https://backup.example/flamengo.png' },
  clubFallbackBadge: name => name==='Unmapped Lower Division Club' ? 'club-fallbacks/abcdef12.png' : 'data:image/svg+xml;placeholder',
  competitionLogoIndex: { brA:'https://logos.example/brasileirao.png', liberta:'https://logos.example/libertadores.png' },
  competitionLogoFallbackIndex: { state_sp:'state-emblems/state_sp.png', copax:'data:image/svg+xml;placeholder' }
};
const catalogRoot = process.env.GITHUB_WORKSPACE || process.cwd();
const crestCatalog = JSON.parse(fs.readFileSync(path.join(catalogRoot,'assets/football-logo-catalog.json'),'utf8'));
const ambiguousCatalogNames = new Set(['liverpool','nacional','inter','portuguesa','racing','united','real','barcelona','riverplate','america','deportivo','universidad','central','atletico','vitoria','santos','botafogo','sport','athletic']);
context.externalClubLogoCatalog = {};
for (const item of crestCatalog.items || []) {
  const key = String(item.name || '').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/[^a-z0-9]/g,'').toLowerCase();
  if (key && !ambiguousCatalogNames.has(key) && String(item.url || '').startsWith('https://') && !context.externalClubLogoCatalog[key]) {
    context.externalClubLogoCatalog[key] = item.url;
  }
}
vm.createContext(context);
vm.runInContext(helpers,context,{timeout:1000});
const globalCatalogStats = {
  count: Object.keys(context.externalClubLogoCatalog).length,
  hasLiverpool: Object.prototype.hasOwnProperty.call(context.externalClubLogoCatalog,'liverpool'),
  hasNacional: Object.prototype.hasOwnProperty.call(context.externalClubLogoCatalog,'nacional')
};
assert.ok(globalCatalogStats.count>2000,'global crest catalog should include more than 2,000 unambiguous names');
assert.equal(globalCatalogStats.hasLiverpool,false,'ambiguous Liverpool names must never be auto-mapped');
assert.equal(globalCatalogStats.hasNacional,false,'ambiguous Nacional names must never be auto-mapped');
const santos=context.nativeClubBadgeSnapshot('Santos','brA');
assert.equal(santos.imageUrl,'https://logos.example/santos.png');
assert.equal(santos.imageBackupUrl,'https://backup.example/santos.png');
assert.equal(santos.imageKind,'club-image-source');
const palmeiras=context.nativeClubBadgeSnapshot('Palmeiras');
assert.equal(palmeiras.imageUrl,'https://logos.example/palmeiras.png');
const verifiedExternalCrests={
  'Slovan Bratislava':'https://assets.football-logos.cc/logos/slovakia/256x256/s-bratislava.dd35f4ab.png',
  'Sabah':'https://assets.football-logos.cc/logos/azerbaijan/256x256/sabah.020bde4e.png',
  'Ferencváros':'https://assets.football-logos.cc/logos/hungary/256x256/ferencvaros.750030f0.png',
  'Dinamo Zagreb':'https://assets.football-logos.cc/logos/croatia/256x256/dinamo-zagreb.3e622a37.png',
  "Hapoel Be'er Sheva":'https://assets.football-logos.cc/logos/israel/256x256/hapoel-beer-sheva.fd4d9b31.png'
};
for(const [club,url] of Object.entries(verifiedExternalCrests)){
  assert.equal(context.nativeClubBadgeSnapshot(club).imageUrl,url,'verified crest must map to its exact club: '+club);
}
assert.equal(context.nativeClubBadgeSnapshot('Liverpool').imageUrl,'https://assets.football-logos.cc/logos/england/256x256/liverpool.99c48ae3.png');
assert.equal(context.nativeClubBadgeSnapshot('Liverpool (Uruguai)').imageUrl,'https://assets.football-logos.cc/logos/uruguay/256x256/liverpool.63811610.png');
const brazilianCrestChecks={
  'Amazonas':'https://assets.football-logos.cc/logos/brazil/256x256/amazonas.c47d0b8c.png',
  'Athletico-PR':'https://assets.football-logos.cc/logos/brazil/256x256/athletico-paranaense.15469cc7.png',
  'Atlético-GO':'https://assets.football-logos.cc/logos/brazil/256x256/atletico-goianiense.4eadd950.png',
  'Atlético-MG':'https://assets.football-logos.cc/logos/brazil/256x256/atletico-mineiro.c5c81922.png',
  'Botafogo-SP':'https://assets.football-logos.cc/logos/brazil/256x256/botafogo-sp.50f2da52.png',
  'Clube do Remo':'https://assets.football-logos.cc/logos/brazil/256x256/clube-do-remo.b65728ef.png',
  'Novorizontino':'https://assets.football-logos.cc/logos/brazil/256x256/novorizontino.689cca10.png',
  'Paysandu':'https://assets.football-logos.cc/logos/brazil/256x256/paysandu.d4c75168.png',
  'Sport':'https://assets.football-logos.cc/logos/brazil/256x256/sport-recife.42103cc4.png',
  'Vila Nova':'https://assets.football-logos.cc/logos/brazil/256x256/vila-nova.cbb31747.png'
};
for(const [club,url] of Object.entries(brazilianCrestChecks)){
  assert.equal(context.nativeClubBadgeSnapshot(club).imageUrl,url,'Brazilian club crest must map to the exact club: '+club);
}
const globalCatalogChecks={
  'Aston Villa':'https://assets.football-logos.cc/logos/england/256x256/aston-villa.07a2646c.png',
  'Real Madrid':'https://assets.football-logos.cc/logos/spain/256x256/real-madrid.5ce15611.png',
  'Benfica':'https://assets.football-logos.cc/logos/portugal/256x256/benfica.3e4d3034.png',
  'Bayern München':'https://assets.football-logos.cc/logos/germany/256x256/bayern-munchen.6c38f13a.png'
};
for(const [club,url] of Object.entries(globalCatalogChecks)){
  assert.equal(context.nativeClubBadgeSnapshot(club).imageUrl,url,'unique global catalog crest must map to the exact club: '+club);
}
const sport=context.nativeClubBadgeSnapshot('Unmapped Lower Division Club');
assert.equal(sport.imageAsset,'club-fallbacks/abcdef12.png');
assert.equal(sport.imageKind,'futverse-nonofficial-club-art');
const liga=context.nativeCompetitionBadgeSnapshot({id:'brA',name:'Brasileirão Série A'});
assert.equal(liga.imageUrl,'https://logos.example/brasileirao.png');
const ucl=context.nativeCompetitionBadgeSnapshot({id:'ucl',name:'UEFA Champions League'});
assert.equal(ucl.imageUrl,'https://assets.football-logos.cc/logos/tournaments/256x256/uefa-champions-league.9cf50c73.png');
const uel=context.nativeCompetitionBadgeSnapshot({id:'uel',name:'UEFA Europa League'});
assert.equal(uel.imageUrl,'https://assets.football-logos.cc/logos/tournaments/256x256/uefa-europa-league.b9b0820b.png');
const uecl=context.nativeCompetitionBadgeSnapshot({id:'uecl',name:'UEFA Conference League'});
assert.equal(uecl.imageUrl,'https://assets.football-logos.cc/logos/tournaments/256x256/uefa-conference-league.da91e9a1.png');
const cwc=context.nativeCompetitionBadgeSnapshot({id:'fifa_cwc',name:'FIFA Club World Cup'});
assert.equal(cwc.imageUrl,'https://assets.football-logos.cc/logos/tournaments/256x256/fifa-club-world-cup.3496d669.png');
const gauchao=context.nativeCompetitionBadgeSnapshot({id:'state_rs',name:'Gauchão 2027'});
const alagoano=context.nativeCompetitionBadgeSnapshot({id:'state_al',name:'Campeonato Alagoano 2027'});
assert.equal(alagoano.imageUrl,'https://upload.wikimedia.org/wikipedia/commons/7/7f/Alagoano2027.png');
const paraibano=context.nativeCompetitionBadgeSnapshot({id:'state_pb',name:'Campeonato Paraibano 2027'});
assert.equal(paraibano.imageUrl,'https://upload.wikimedia.org/wikipedia/commons/1/1f/Logo_do_Campeonato_Paraibano_%282027-%29.png');
const capixabao=context.nativeCompetitionBadgeSnapshot({id:'state_es',name:'Capixabão 2025'});
assert.equal(capixabao.imageUrl,'https://commons.wikimedia.org/wiki/Special:FilePath/Logotipo_Capixab%C3%A3o.png');
const sulmatogrossense=context.nativeCompetitionBadgeSnapshot({id:'state_ms',name:'Sul-Mato-Grossense Série A 2026'});
assert.equal(sulmatogrossense.imageUrl,'https://upload.wikimedia.org/wikipedia/commons/1/1c/Logomarca_S%C3%A9rie_A_2026.png');
assert.equal(gauchao.imageUrl,'https://assets.football-logos.cc/logos/brazil/256x256/campeonato-gaucho.f9257137.png');
assert.equal(cwc.imageUrl,'https://assets.football-logos.cc/logos/tournaments/256x256/fifa-club-world-cup.3496d669.png');
const serieB=context.nativeCompetitionBadgeSnapshot({id:'brB',name:'Brasileirão Série B'});
assert.equal(serieB.imageUrl,'https://assets.football-logos.cc/logos/brazil/256x256/brazilian-serie-b.d3b0aafc.png');
const copaBrasil=context.nativeCompetitionBadgeSnapshot({id:'copa_brasil',name:'Copa do Brasil'});
assert.equal(copaBrasil.imageUrl,'https://assets.football-logos.cc/logos/brazil/256x256/copa-do-brasil.7306a59b.png');
const estadual=context.nativeCompetitionBadgeSnapshot({id:'state_sp',name:'Paulistão A1'});
assert.equal(estadual.imageAsset,'state-emblems/state_sp.png');
assert.equal(estadual.imageKind,'futverse-nonofficial-state-art');

const screen=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeCareerSectionScreen.kt'),'utf8');
const table=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeCompetitionStandingsTable.kt'),'utf8');
const crest=fs.readFileSync(path.join(root,'android/app/src/main/java/com/futverse/app/presentation/NativeCrestMark.kt'),'utf8');
for(const marker of ['imageUrl:String','imageBackupUrl:String','imageAsset:String','imageKind:String','item.optString("imageUrl")','json.optString("imageLabel")','NativeCrestMark(data.imageUrl','NativeCrestMark(row.imageUrl','FUTVERSE  /  UNIVERSO DE CLUBES','FUTVERSE  /  RANKING GLOBAL']) {
  assert.ok(screen.includes(marker), 'native screen must support crest field or view: '+marker);
}
assert.match(table,/NativeCrestMark\(item\.imageUrl/,'league standings must display club marks');
assert.match(screen,/NativeCrestMark\(row\.imageUrl/,'native lists must display club and competition marks');
for(const marker of ['HttpURLConnection','https://','context.assets.open(path)','ContentScale.Fit','Arte alternativa não oficial']) assert.ok(crest.includes(marker),'native image loader missing '+marker);

const registry=JSON.parse(fs.readFileSync(path.join(root,'pwa/local-fallback-art-registry.json'),'utf8'));
assert.equal(registry.official,false,'original local art must never be represented as official badges');
assert.equal(registry.clubFallbackCount,443);
assert.equal(registry.stateFallbackCount,30);
const clubFiles=fs.readdirSync(path.join(root,'android/app/src/main/assets/club-fallbacks')).filter(x=>x.endsWith('.png'));
const stateFiles=fs.readdirSync(path.join(root,'android/app/src/main/assets/state-emblems')).filter(x=>x.endsWith('.png'));
assert.equal(clubFiles.length,443,'all original club fallback PNGs must be included in Android assets');
assert.equal(stateFiles.length,30,'all original state fallback PNGs must be included in Android assets');
const offlineRegistry=JSON.parse(fs.readFileSync(path.join(root,'pwa/native-offline-badge-registry.json'),'utf8'));
assert.equal(offlineRegistry.official,false,'generated offline fallbacks must remain explicitly non-official');
assert.equal(offlineRegistry.clubCount,1648,'every distinct club in the competition database must have an offline fallback');
assert.equal(offlineRegistry.competitionCount,145,'every registered competition must have an offline fallback');
const offlineClubs=fs.readdirSync(path.join(root,'android/app/src/main/assets/club-offline-fallbacks')).filter(x=>x.endsWith('.png'));
const offlineCompetitions=fs.readdirSync(path.join(root,'android/app/src/main/assets/competition-offline-fallbacks')).filter(x=>x.endsWith('.png'));
assert.equal(offlineClubs.length,1648,'every club offline badge must be packaged');
assert.equal(offlineCompetitions.length,145,'every competition offline badge must be packaged');
assert.ok(helpers.includes('club-offline-fallbacks/'),'native club bridge must provide a generated offline fallback');
assert.ok(helpers.includes('competition-offline-fallbacks/'),'native competition bridge must provide a generated offline fallback');
console.log('Native badge integration passed: source, backup, local fallback, directory, profile, strength, competitions and standings.');
