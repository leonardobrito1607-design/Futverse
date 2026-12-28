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
      totals: { transfers: 17 },
      news: [{ title: 'Santos anuncia reforço', detail: 'Movimentação no mercado.' }]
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
  global: {},
  localStorage: { getItem: key => key === 'futverse:last-selected-competition' ? 'league' : null, setItem: () => {} },
  competitionDisplayName: comp => comp.name,
  standingsFor: comp => comp.id === 'league' ? [
    { name: 'Santos', p: 8, w: 6, d: 2, l: 0, gf: 16, ga: 4, pts: 20 },
    { name: 'Palmeiras', p: 8, w: 5, d: 2, l: 1, gf: 12, ga: 5, pts: 17 }
  ] : []
};
context.global = context;
vm.createContext(context);
vm.runInContext(contract, context, { timeout: 1000 });
const snapshot = JSON.parse(JSON.stringify(context.FutverseNativeCareer.snapshot()));
assert.deepEqual(snapshot, {
  season: 2027, clubs: 3, competitions: 4, matches: 126,
  leaguesCompleted: 1, leaguesTotal: 1, cupsTotal: 2, cupsActive: 1, cupsCompleted: 1,
  managers: 2, players: 3, transfers: 17,
  lastCompetitionId: 'league',
  lastCompetitionName: 'Brasileirão',
  competitionPreview: [
    { title: '1. Santos', detail: '20 pts • 8 J' },
    { title: '2. Palmeiras', detail: '17 pts • 8 J' }
  ],
  newsPreview: 'Santos anuncia reforço',
  upcoming: [{ home: 'Santos', away: 'Flamengo', competition: 'Brasileirão', round: 9, group: '' }],
  recent: [
    { home: 'Santos', away: 'Corinthians', homeScore: 1, awayScore: 1, competition: 'Paulistão', round: 4 },
    { home: 'Santos', away: 'Palmeiras', homeScore: 2, awayScore: 1, competition: 'Brasileirão', round: 8 }
  ]
}, 'native dashboard must serialize current simulator state without placeholder values');
assert.equal(context.FutverseNativeCareer.action('simulate-all', null), true);
assert.deepEqual(actions.pop(), ['legacy', 'simulate-all']);
assert.equal(context.FutverseNativeCareer.action('simulate-season', null), true);
assert.deepEqual(actions.pop(), ['legacy', 'finish-season']);
assert.equal(context.FutverseNativeCareer.action('navigate', 'clubs'), true);
assert.deepEqual(actions.pop(), ['navigate', 'clubs']);
assert.equal(context.FutverseNativeCareer.action('navigate', 'management'), true);
assert.deepEqual(actions.pop(), ['navigate', 'management']);
assert.equal(context.FutverseNativeCareer.action('navigate', 'unknown'), false);

assert.match(screen, /fun NativeCareerDashboardScreen/);
assert.match(screen, /CONTINUAR \/ AVANÇAR/);
for (const panel of ['GESTÃO DE TEMPORADA','CALENDÁRIO','COMPETIÇÕES','NOTÍCIAS','ESTATÍSTICAS','CLASSIFICAÇÃO DE CLUBES']) assert.ok(screen.includes(panel), 'missing '+panel);
assert.match(screen,/CareerCompetitionPanel/);
assert.match(screen,/data\.newsPreview/);
assert.match(screen,/open-detail/);
assert.match(screen,/competitions\|\"\+data\.lastCompetitionId/);
assert.match(screen,/DropdownMenuItem/);
assert.match(screen,/Abrir última classificação/);
assert.match(screen,/Todas as competições/);
assert.match(screen,/data\.lastCompetitionName/);
assert.match(screen,/data\.competitionPreview/);
assert.match(screen,/Color\(0xFF25C45A\)/);
assert.match(screen,/Brush\.linearGradient/);
assert.match(screen,/RoundedCornerShape\(17\.dp\)/);
assert.ok(screen.includes('compact=true'),'short panels must use a compact horizontal layout so every label remains visible');
assert.match(screen,/maxLines=2/);
assert.ok(screen.includes('weight(.9f)'),'top and bottom panels must be shorter');
assert.ok(screen.includes('weight(2.2f)'),'middle panels must be taller');
assert.match(screen,/Button\(onClick=\{onAction\("simulate-all",null\)\}/);
assert.match(html, /if\(action==='finish-season'\)/);
assert.match(html, /const result=finishSeason\(\)/);
assert.ok(screen.includes('CareerDashboardUi(o.optInt'));
assert.match(host, /"career-dashboard"/);
assert.ok(host.includes('showCareerDashboard(json: String)'));
assert.ok(activity.includes('onCareerDashboardSnapshot(String json)'));
assert.match(activity, /runNativeCareerDashboardAction/);
assert.match(activity, /simulate-season/);
assert.match(activity, /onJsConfirm\(WebView view/);
assert.match(activity, /result\.confirm\(\)/);
assert.match(activity, /result\.cancel\(\)/);
assert.match(activity, /showNativeCareerMenu/);
const backMenuMethod = activity.slice(activity.indexOf('private void showNativeCareerMenu()'), activity.indexOf('private void runLegacyShellAction(', activity.indexOf('private void showNativeCareerMenu()')));
assert.match(backMenuMethod, /nativeShell\.showLauncher\(\)/, 'Back from the native dashboard must switch the visible Compose screen to the launcher');
assert.match(backMenuMethod, /nativeShell\.bringToFront\(\)/, 'Launcher must be brought above the hidden WebView');
assert.match(backMenuMethod, /current\.setAlpha\(0f\)/, 'The WebView must remain hidden behind the native launcher');
assert.doesNotMatch(backMenuMethod, /evaluateJavascript/, 'Back must not navigate the hidden WebView and re-open the career dashboard');

assert.match(activity, /OnBackPressedDispatcher/);
assert.match(activity, /import androidx\.activity\.OnBackPressedCallback;/);
assert.match(activity, /ComponentActivity;\nimport androidx\.activity\.OnBackPressedCallback;/);
assert.match(activity, /FUTVERSE_ON_BACK_DISPATCHER_REGISTERED/);
assert.doesNotMatch(activity, /^\s*public void onBackPressed\(\)/m);
assert.ok(activity.includes('api.snapshot()'));
assert.match(activity, /FutverseNativeCareer/);
console.log('Native career dashboard contract, live-data mapping and action integration tests passed.');
