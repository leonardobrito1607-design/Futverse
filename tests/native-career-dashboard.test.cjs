const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = process.argv[2];
assert.ok(root, 'project root argument is required');
const html = fs.readFileSync(path.join(root, 'pwa/index.html'), 'utf8');
const androidHtml = fs.readFileSync(path.join(root, 'android/app/src/main/assets/index.html'), 'utf8');
const activity = fs.readFileSync(path.join(root, 'android/app/src/main/java/com/futverse/app/MainActivity.java'), 'utf8');
const host = fs.readFileSync(path.join(root, 'android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt'), 'utf8');
const screen = fs.readFileSync(path.join(root, 'android/app/src/main/java/com/futverse/app/presentation/NativeCareerDashboardScreen.kt'), 'utf8');
for (const source of [html, androidHtml]) {
  assert.match(source, /nativeCareerDashboardSnapshot/);
  assert.match(source, /onCareerDashboardSnapshot\(JSON\.stringify\(nativeCareerDashboardSnapshot\(\)\)\)/);
  assert.match(source, /global\.FutverseNativeCareer/);
}
assert.match(screen, /fun NativeCareerDashboardScreen/);
assert.match(screen, /SIMULAR PRÓXIMA RODADA/);
assert.match(screen, /PRÓXIMOS COMPROMISSOS/);
assert.match(screen, /ÚLTIMAS PARTIDAS/);
assert.match(screen, /CareerDashboardUi\(o\.optInt/);
assert.match(host, /"career-dashboard"/);
assert.match(host, /showCareerDashboard\(json: String\)/);
assert.match(activity, /onCareerDashboardSnapshot\(String json\)/);
assert.match(activity, /runNativeCareerDashboardAction/);
assert.match(activity, /showNativeCareerMenu/);
assert.match(activity, /api\.snapshot\(\)/);
assert.match(activity, /FutverseNativeCareer/);
console.log('Native career dashboard integration tests passed.');
