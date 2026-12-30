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
  clubFallbackBadge: name => name==='Sport' ? 'club-fallbacks/abcdef12.png' : 'data:image/svg+xml;placeholder',
  competitionLogoIndex: { brA:'https://logos.example/brasileirao.png', liberta:'https://logos.example/libertadores.png' },
  competitionLogoFallbackIndex: { state_sp:'state-emblems/state_sp.png', copax:'data:image/svg+xml;placeholder' }
};
vm.createContext(context);
vm.runInContext(helpers,context,{timeout:1000});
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
const sport=context.nativeClubBadgeSnapshot('Sport');
assert.equal(sport.imageAsset,'club-fallbacks/abcdef12.png');
assert.equal(sport.imageKind,'futverse-nonofficial-club-art');
const liga=context.nativeCompetitionBadgeSnapshot({id:'brA',name:'Brasileirão Série A'});
assert.equal(liga.imageUrl,'https://logos.example/brasileirao.png');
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
