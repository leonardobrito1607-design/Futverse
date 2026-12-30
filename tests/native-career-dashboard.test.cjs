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
const screen = fs.readFileSync(path.join(root, 'android/app/src/main/java/com/futverse/app/presentation/NativeCareerDashboardScreen.kt'), 'utf8');

for (const source of [html, androidHtml]) {
  assert.match(source, /nativeCareerDashboardSnapshot/);
  assert.ok(source.includes('onCareerDashboardSnapshot(JSON.stringify(nativeCareerDashboardSnapshot()))'));
  assert.ok(source.includes('global.FutverseNativeCareer'));
}
const start = html.indexOf('  function nativeCareerDashboardSnapshot(){');
const end = html.indexOf('  function render(){', start);
assert.ok(start >= 0 && end > start, 'dashboard data contract must be present in the PWA source');
const contract = html.slice(start, end);
const actions = [];
const sectionActions = [];
const dashboardActions = [];
const context = {
  state: {
    season: 2027,
    history: [
      { a: 'Santos', b: 'Palmeiras', h: 2, v: 1, comp: 'Brasileirão', round: 8 },
      { a: 'Santos', b: 'Corinthians', h: 1, v: 1, comp: 'Paulistão', round: 4 }
    ],
    cupResults: {
      copa: { season: 2027, rounds: [{ id: 1 }] },
      completed: { season: 2027, winner: 'Santos' }
    },
    livingWorld: {
      managers: { santos: {}, palmeiras: {} },
      players: [{ name: 'Promessa A' }, { name: 'Promessa B' }, { name: 'Promessa C' }],
      totals: { transfers: 17 }
    }
  },
  competitions: [
    { id: 'league', name: 'Brasileirão', type: 'league', kind: 'domestic' },
    { id: 'copa', name: 'Copa do Brasil', type: 'cup', kind: 'domestic' },
    { id: 'completed', name: 'Copa encerrada', type: 'cup', kind: 'domestic' },
    { id: 'international', name: 'Libertadores', type: 'cup', kind: 'international' }
  ],
  stats: () => ({ season: 2027, competitions: 4, matches: 126 }),
  isLeagueComplete: comp => comp.id === 'league',
  nextFixturesPreview: () => [{
    a: 'Santos', b: 'Flamengo', comp: { name: 'Brasileirão' }, round: 9, group: ''
  }],
  globalClubDirectory: () => [{ name: 'Santos' }, { name: 'Palmeiras' }, { name: 'Flamengo' }],
  doAction: (...args) => actions.push(['legacy', ...args]),
  navigate: (...args) => actions.push(['navigate', ...args]),
  console,
  FutverseAndroid: {
    onCareerSectionSnapshot: (route, json) => sectionActions.push([route, JSON.parse(json)]),
    onCareerDashboardSnapshot: json => dashboardActions.push(JSON.parse(json))
  },
  global: {}
};
context.global = context;
vm.createContext(context);
vm.runInContext(contract, context, { timeout: 1000 });
const snapshot = JSON.parse(JSON.stringify(context.FutverseNativeCareer.snapshot()));
assert.deepEqual(snapshot, {
  season: 2027, clubs: 3, competitions: 4, matches: 126,
  leaguesCompleted: 1, leaguesTotal: 1, cupsTotal: 2, cupsActive: 1, cupsCompleted: 1,
  managers: 2, players: 3, transfers: 17,
  upcoming: [{ home: 'Santos', away: 'Flamengo', competition: 'Brasileirão', round: 9, group: '' }],
  recent: [
    { home: 'Santos', away: 'Corinthians', homeScore: 1, awayScore: 1, competition: 'Paulistão', round: 4 },
    { home: 'Santos', away: 'Palmeiras', homeScore: 2, awayScore: 1, competition: 'Brasileirão', round: 8 }
  ]
}, 'native dashboard must serialize current simulator state without placeholder values');
// Empty calendar must remain empty; the UI, not the data layer, presents the empty state.
context.nextFixturesPreview = () => [];
assert.deepEqual(JSON.parse(JSON.stringify(context.FutverseNativeCareer.snapshot().upcoming)), [],
  'native dashboard must not invent upcoming fixtures when the calendar is empty');

assert.equal(context.FutverseNativeCareer.action('simulate-all', null), true);
assert.deepEqual(actions.pop(), ['legacy', 'simulate-all']);
assert.equal(context.FutverseNativeCareer.action('simulate-season', null), true);
assert.deepEqual(actions.pop(), ['legacy', 'finish-season']);
vm.runInContext("nativeCareerSectionSnapshot = route => ({ route, fixture: 'test' });", context);
assert.equal(context.FutverseNativeCareer.action('navigate', 'clubs'), true);
assert.deepEqual(sectionActions.pop(), ['clubs', { route: 'clubs', fixture: 'test' }]);
assert.equal(context.FutverseNativeCareer.action('navigate', 'home'), true);
assert.ok(dashboardActions.length === 1, 'returning home must refresh the native dashboard snapshot');
assert.equal(context.FutverseNativeCareer.action('navigate', 'unknown'), false);

assert.match(screen, /fun NativeCareerDashboardScreen/);
assert.match(screen, /FutverseDesign\.background/);
assert.match(screen, /FutverseDesign\.accent/);
assert.match(screen, /CONTINUAR \/ AVANÇAR/);
assert.match(screen, /GESTÃO DE TEMPORADA/);
assert.match(screen, /COMPETIÇÕES/);
assert.match(screen, /NOTÍCIAS/);
assert.match(screen, /ESTATÍSTICAS/);
assert.match(screen, /FORÇA \/ CLASSIFICAÇÃO/);
assert.match(screen, /CLUBES/);
assert.match(screen, /Color\(0xFF32D66B\)/);
assert.match(screen, /Color\(0xFF258AFF\)/);
assert.match(screen, /Color\(0xFFFFC83D\)/);
assert.match(screen, /Color\(0xFFFF554E\)/);
assert.match(screen, /Color\(0xFFB45AE8\)/);
assert.match(screen, /Color\(0xFFE9F0F4\)/);
assert.match(screen, /onAction\("simulate-all",null\)/);
assert.match(screen, /Brush\.linearGradient/);
assert.match(screen, /RoundedCornerShape\(17\.dp\)/);
assert.match(screen, /CONTINUAR \/ AVANÇAR/);
assert.match(screen, /Modifier.weight\(\.72f\)/);
assert.match(screen, /Modifier.weight\(1f\)/);
assert.match(screen, /Button\(onClick=\{onAction\("simulate-all",null\)\}/);
assert.match(html, /if\(action==='finish-season'\)/);
assert.match(html, /const result=finishSeason\(\)/);
assert.ok(screen.includes('CareerDashboardUi(o.optInt'));
assert.match(screen, /mapNotNull/);
assert.match(screen, /home\.isBlank\(\)\|\|away\.isBlank\(\)\|\|competition\.isBlank\(\)/);
assert.match(screen, /val home=x\.optString\("home"\)\.trim\(\)/);
assert.match(screen, /val away=x\.optString\("away"\)\.trim\(\)/);
assert.match(screen, /val competition=x\.optString\("competition"\)\.trim\(\)/);
assert.match(host, /"career-dashboard"/);
assert.ok(host.includes('showCareerDashboard(json: String)'));
assert.ok(activity.includes('onCareerDashboardSnapshot(String json)'));
assert.match(activity, /runNativeCareerDashboardAction/);
assert.match(html, /doAction\('finish-season'\)/);
assert.match(activity, /onJsConfirm\(WebView view/);
assert.match(activity, /result\.confirm\(\)/);
assert.match(activity, /result\.cancel\(\)/);
assert.match(activity, /showNativeCareerMenu/);
assert.match(activity, /private void showNativeCareerMenu\(\)[\s\S]{0,500}api\.action\('navigate','home'\)/);
assert.ok(activity.includes('FUTVERSE_NATIVE_CAREER_DASHBOARD_READY'), 'career creation/open must report the native dashboard handoff');

assert.ok(activity.includes("api.action('simulate-all',null)"), 'native dashboard action must reach the simulator command API');
assert.match(activity, /FutverseNativeCareer/);
console.log('Native career dashboard contract, live-data mapping and action integration tests passed.');
