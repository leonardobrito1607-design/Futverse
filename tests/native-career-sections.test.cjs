const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = process.argv[2];
assert.ok(root, 'project root argument is required');
const html = fs.readFileSync(path.join(root, 'pwa/index.html'), 'utf8');
const androidHtml = fs.readFileSync(path.join(root, 'android/app/src/main/assets/index.html'), 'utf8');
const activity = fs.readFileSync(path.join(root, 'android/app/src/main/java/com/futverse/app/MainActivity.java'), 'utf8');
const host = fs.readFileSync(path.join(root, 'android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt'), 'utf8');
const screen = fs.readFileSync(path.join(root, 'android/app/src/main/java/com/futverse/app/presentation/NativeCareerSectionScreen.kt'), 'utf8');

function contract(source) {
  const actionStart = source.indexOf('  global.FutverseNativeCareer={snapshot:nativeCareerDashboardSnapshot');
  const renderStart = source.indexOf('  function render(){', actionStart);
  assert.ok(actionStart >= 0 && renderStart > actionStart, 'native section API must be present');
  const actionAndSectionApi = source.slice(actionStart, renderStart);
  assert.match(actionAndSectionApi, /function nativeCareerSectionSnapshot\(route/);
  assert.match(actionAndSectionApi, /onCareerSectionSnapshot/);
  assert.doesNotMatch(actionAndSectionApi, /navigate\(value\)/, 'native screen routing must not navigate the legacy UI');
  assert.match(actionAndSectionApi, /nativeCareerSectionSnapshot\(value,entity\|\|''\)/, 'search snapshots must be route-addressed, not tied to the legacy currentView');
  assert.doesNotMatch(actionAndSectionApi, /currentView/, 'native search cannot depend on the legacy visible route');
  return actionAndSectionApi;
}
const jsContract = contract(html);
const androidContract = contract(androidHtml);
assert.equal(jsContract, androidContract, 'Android assets and PWA must expose the same native contract');

const bridged = [];
const context = {
  state: { season: 2027, history: [{ id: 'm1', a: 'Santos', b: 'Palmeiras', h: 2, v: 1, comp: 'Brasileirão', season: 2027 }], livingWorld: { events: [{ title: 'Transferência confirmada', detail: 'Jogador registrado no mercado', season: 2027 }] }, standings: { brA: [{ name: 'Santos', p: 9, w: 7, d: 1, l: 1, gf: 18, ga: 4, pts: 22 }] }, cupResults: { liberta: { season: 2027, winner: 'Santos', groups: [{ name: 'Grupo A', standings: [{ name: 'Santos', p: 6, w: 2, d: 0, l: 0, gf: 5, ga: 1, pts: 6 }] }], rounds: [{ name: 'Final', matches: [{ a: 'Santos', b: 'River Plate', h: 2, v: 0, winner: 'Santos' }] }] } }, clubRecords: { Santos: { trophies: [{ season: 2027, competition: 'Libertadores' }], events: [{ season: 2027, type: 'promotion', title: 'Título continental', detail: 'Campeão da Libertadores' }] } }, profiles: { Santos: { strength: 93, momentum: 4, reputation: 90 } } },
  stats: () => ({ season: 2027, competitions: 3, matches: 126 }),
  DB: { clubStadiums: { Santos: 'Vila Belmiro' } },
  clubLogoIndex: {},
  clubLogoBackupIndex: {},
  clubLogoCompetitionOverrides: {},
  competitionLogoIndex: {},
  competitionLogoFallbackIndex: {},
  clubFallbackBadge: () => '',
  nativeOfflineBadgeHash: value => String(value || 'fallback'),
  standingsFor: comp => context.state.standings[comp.id] || [],
  clubDisplayStrength: (name, profile) => profile?.strength || 55,
  clubCycleLabel: profile => profile.momentum > 0 ? 'Ascensão' : 'Estável',
  competitions: [
    { id: 'brA', name: 'Brasileirão Série A', region: 'Brasil', type: 'league', teams: ['Santos', 'Palmeiras'] },
    { id: 'liberta', name: 'Libertadores', region: 'América do Sul', type: 'cup', teams: ['Santos', 'River Plate'] },
    { id: 'brB', name: 'Brasileirão Série B', region: 'Brasil', type: 'league', teams: ['Sport', 'Ceará'] }
  ],
  currentView: 'home',
  nativeCareerDashboardSnapshot: () => ({}),
  progressFor: comp => ({ label: comp.id === 'brA' ? '8/38 rodadas' : '0/38 rodadas' }),
  divisionGroupFor: comp => ({ country: 'Brasil', ids: ['brA','brB','brC','brD'] }),
  competitionDisplayName: comp => comp.name,
  nextFixturesPreview: () => [
    { comp: { id: 'brA', name: 'Brasileirão Série A' }, round: 9, a: 'Santos', b: 'Flamengo', group: '' },
    { comp: { id: 'brB', name: 'Brasileirão Série B' }, round: 2, a: 'Sport', b: 'Ceará', group: '' }
  ],
  globalClubDirectory: () => [
    { name: 'Santos', country: 'Brasil', primaryLeague: 'Brasileirão Série A', competitions: [{ id: 'brA' }], profile: { value: 93 } },
    { name: 'Palmeiras', country: 'Brasil', primaryLeague: 'Brasileirão Série A', competitions: [{ id: 'brA' }], profile: { value: 88 } },
    { name: 'Sport', country: 'Brasil', primaryLeague: 'Brasileirão Série B', competitions: [{ id: 'brB' }], profile: { value: 61 } }
  ],
  normalizeName: value => String(value || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(),
  zoneForPosition: (comp, position) => comp.id === 'brA' && position <= 4 ? 'zone-intl-primary' : '',
  clubDisplayStrength: (name, profile) => profile?.strength || profile?.value || 55,
  strengthBand: score => score >= 90 ? 'Elite' : score >= 80 ? 'Muito forte' : 'Competitivo',
  navigate: view => { context.currentView = view; },
  global: { FutverseLivingWorld: { getSquadBreakdown: () => ({ rating: 91.2, realCount: 12, generatedCount: 16 }) }, FutverseAndroid: { onCareerSectionSnapshot: (route, raw) => bridged.push({ route, data: JSON.parse(raw) }) } }
};
context.global.global = context.global;
vm.createContext(context);
vm.runInContext(jsContract, context, { timeout: 1000 });
const api = context.global.FutverseNativeCareer;

const competitions = api && (() => {
  context.competitions;
  return vm.runInContext('nativeCareerSectionSnapshot("competitions")', context);
})();
assert.equal(competitions.total, 3);
assert.equal(competitions.items.length, 4, 'competition list includes the country/navigation header plus three competitions');
assert.equal(competitions.items[0].title, 'Brasileirão Série A');
assert.equal(competitions.items[0].detail, '8/38 rodadas');

const filteredCompetitions = vm.runInContext('nativeCareerSectionSnapshot("competitions","libertadores")', context);
assert.equal(filteredCompetitions.total, 1);
assert.equal(filteredCompetitions.items[0].id, 'liberta');

assert.equal(competitions.items.find(item => item.id === 'liberta').detail, '1 fase • concluída');


for (const route of ['competitions','calendar','clubs','strength','news','statistics']) {
  const snapshot = vm.runInContext('nativeCareerSectionSnapshot("' + route + '")', context);
  assert.equal(snapshot.parentRoute, 'home', route + ' must return to the career dashboard');
}

const news = vm.runInContext('nativeCareerSectionSnapshot("news")', context);
assert.equal(news.total, 2, 'news feed must use only events present in the career data');
assert.equal(news.items[0].title, 'Santos vence Palmeiras');
assert.equal(news.items[0].tag, 'RESULTADO');
assert.match(news.items[0].detail, /2 × 1/);
assert.equal(news.items[1].title, 'Transferência confirmada');
assert.match(news.items[1].detail, /registrado no mercado/);

const calendar = vm.runInContext('nativeCareerSectionSnapshot("calendar")', context);
assert.equal(calendar.total, 2);
assert.equal(calendar.items[0].title, 'Santos  ×  Flamengo');

const clubs = vm.runInContext('nativeCareerSectionSnapshot("clubs","santos")', context);
assert.equal(clubs.total, 1);
assert.equal(clubs.items[0].title, 'Santos');

const strength = vm.runInContext('nativeCareerSectionSnapshot("strength")', context);
assert.equal(strength.items[0].title, 'Santos', 'strength ranking must sort on the true combined squad rating');
assert.match(strength.items[0].tag, /★/);
assert.equal(strength.items[0].detail, 'Elite');

assert.equal(api.action('navigate', 'clubs'), true);
assert.equal(context.currentView, 'home', 'native navigation must not mutate the legacy UI route');
assert.equal(bridged.at(-1).route, 'clubs');
assert.equal(bridged.at(-1).data.total, 3);
assert.equal(api.action('search-section', 'clubs', 'sport'), true);
assert.equal(bridged.at(-1).data.total, 1);
assert.equal(bridged.at(-1).data.items[0].title, 'Sport');
assert.equal(api.action('navigate', 'home'), true);
assert.equal(context.currentView, 'home');
assert.equal(api.action('navigate', 'integrity'), false, 'unsupported legacy routes must not enter native navigation');
assert.equal(api.action('navigate', 'statistics'), true);
assert.equal(bridged.at(-1).route, 'statistics');
assert.equal(bridged.at(-1).data.title, 'Estatísticas');
assert.equal(context.currentView, 'home', 'native statistics must not mutate the legacy UI route');
assert.equal(api.action('navigate', 'unknown'), false);

const leagueDetail = vm.runInContext('nativeCareerSectionSnapshot("competition-detail","","brA")', context);
assert.equal(leagueDetail.parentRoute, 'competitions');
assert.equal(leagueDetail.divisionCountry, 'Brasil');
assert.equal(leagueDetail.divisionIndex, 0);
assert.equal(leagueDetail.divisionTotal, 2);
assert.equal(leagueDetail.divisionPrevious, '');
assert.equal(leagueDetail.divisionNext, 'brB');
assert.equal(leagueDetail.items[0].title, '1. Santos');
assert.equal(leagueDetail.items[0].tag, '22 pts');
assert.match(leagueDetail.items[0].subtitle, /7 V/);
const cupDetail = vm.runInContext('nativeCareerSectionSnapshot("competition-detail","","liberta")', context);
assert.equal(cupDetail.items[0].title, 'Campeão da temporada');

assert.equal(cupDetail.items[1].title, 'Grupo A');
assert.equal(cupDetail.items[2].title, '1. Santos');
assert.equal(cupDetail.items[2].tag, '6 pts');
assert.match(cupDetail.items[3].title, /Santos.*2 × 0.*River Plate/);

const clubDetail = vm.runInContext('nativeCareerSectionSnapshot("club-detail","","Santos")', context);
assert.equal(clubDetail.parentRoute, 'clubs');
assert.equal(clubDetail.items.find(item => item.id === 'stadium').subtitle, 'Vila Belmiro');
assert.equal(clubDetail.items.find(item => item.id === 'trophy-0').subtitle, 'Temporada 2027');
assert.equal(clubDetail.items.find(item => item.id === 'strength').tag, '★★★★★');

const unverifiedClub = vm.runInContext('nativeCareerSectionSnapshot("club-detail","","Palmeiras")', context);
assert.equal(unverifiedClub.items.find(item => item.id === 'stadium').subtitle, 'Não confirmado no cadastro');
assert.match(unverifiedClub.items.find(item => item.id === 'stadium').detail, /não confirma/);
assert.match(unverifiedClub.items.find(item => item.id === 'no-trophies').detail, /não inventa títulos históricos/);

assert.equal(api.action('open-detail', 'clubs', 'Santos'), true);
assert.equal(bridged.at(-1).route, 'club-detail');
assert.equal(bridged.at(-1).data.title, 'Santos');
assert.equal(api.action('open-detail', 'strength', 'Santos'), true);
assert.equal(bridged.at(-1).route, 'club-detail');
assert.equal(bridged.at(-1).data.parentRoute, 'strength');
assert.equal(api.action('open-detail', 'competitions', 'brA'), true);
assert.equal(bridged.at(-1).route, 'competition-detail');


assert.match(host, /"career-section" ->/);
assert.match(host, /showCareerSection\(route: String, json: String\)/);
assert.match(host, /if \(screen == "career-section"\) \{\s*val section = careerSection[\s\S]*?actions\.onCareerDashboardAction\("navigate", section\.parentRoute\)/, "Android Back from a detail must return to its parent section");
assert.match(host, /NativeCareerSectionScreen/);
assert.match(activity, /onCareerSectionSnapshot\(String route, String json\)/);
assert.match(activity, /showCareerSection\(route, json\)/);
assert.match(activity, /search-section/);
assert.match(screen, /fun NativeCareerSectionScreen/);
assert.match(screen, /FutverseDesign\.background/);
assert.match(screen, /FutverseDesign\.surface/);
assert.match(screen, /FutverseDesign\.accent/);
assert.match(screen, /LazyColumn/);
assert.match(screen, /LazyRow/);
assert.match(screen, /onNavigate\("competitions"\)/);
assert.match(screen, /"news" -> NativeNewsCenterPage\(data,onBack\)/);
assert.match(screen, /onOpen\("competitions",row\.id\)/);
assert.match(screen, /VISÃO GERAL/);
assert.match(screen, /news/);
assert.match(screen, /newsCategory/);
assert.match(screen, /MUNDO VIVO/);
assert.match(screen, /visibleItems/);
assert.match(screen, /Nenhuma notícia nesta categoria/);
assert.ok(screen.includes('Text("TEMPORADA ${data.season}"'), "season header must interpolate the current season");
assert.ok(screen.includes('Text("${data.total} registros disponíveis"'), "section count must display its live total");
assert.ok(screen.includes('Text("${data.items.size} exibidos"'), "visible count must display its live total");
assert.ok(screen.includes('Text(category,color=Color.White'), "news filter must display MUNDO VIVO exactly");
assert.ok(!screen.includes('MERCADO'), "news filter must not relabel MUNDO VIVO as MERCADO");

assert.match(screen, /onOpen:\(String,String\)->Unit/);
assert.match(screen, /if\(data\.divisionTotal>1\)/);
assert.match(screen, /onOpen\("competitions",data\.previousCompetitionId\)/);
assert.match(screen, /onOpen\("competitions",data\.nextCompetitionId\)/);
assert.match(screen, /Modifier.clickable/);
assert.match(host, /onOpen = \{ parent, id/);
assert.match(activity, /open-detail/);
assert.match(activity, /competition-detail/);

const syntheticDirectory = Array.from({ length: 1645 }, (_, index) => ({
  name: 'Clube ' + String(index + 1).padStart(4, '0'),
  country: index % 2 ? 'Brasil' : 'Inglaterra',
  primaryLeague: index % 2 ? 'Brasileirão' : 'Premier League',
  competitions: [{ id: 'league_' + (index % 80) }],
  profile: { value: 55 + (index % 45) }
}));
context.globalClubDirectory = () => syntheticDirectory;
const perfStarted = process.hrtime.bigint();
const fullDirectorySnapshot = vm.runInContext('nativeCareerSectionSnapshot("clubs")', context);
const fullStrengthSnapshot = vm.runInContext('nativeCareerSectionSnapshot("strength")', context);
const perfElapsedMs = Number(process.hrtime.bigint() - perfStarted) / 1e6;
assert.equal(fullDirectorySnapshot.total, 1645);
assert.equal(fullDirectorySnapshot.items.length, 120, 'large directory payload must stay bounded');
assert.equal(fullStrengthSnapshot.total, 1645);
assert.equal(fullStrengthSnapshot.items.length, 120, 'large strength payload must stay bounded');
assert.equal(fullStrengthSnapshot.items[0].score, 99, 'ranking must retain real score ordering');
assert.ok(Buffer.byteLength(JSON.stringify(fullDirectorySnapshot), 'utf8') < 250000);
assert.ok(Buffer.byteLength(JSON.stringify(fullStrengthSnapshot), 'utf8') < 250000);
assert.ok(perfElapsedMs < 2000, '1,645-club native snapshots should remain responsive in the CI harness');
const lastClubSearch = vm.runInContext('nativeCareerSectionSnapshot("clubs","clube 1645")', context);
assert.equal(lastClubSearch.total, 1);
assert.equal(lastClubSearch.items[0].title, 'Clube 1645');
console.log('Native career sections data contracts, search, routing and Compose handoff tests passed.');
