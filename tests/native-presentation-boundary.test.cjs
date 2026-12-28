const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = process.argv[2];
assert.ok(root, 'reconstructed Android project root is required');
const presentation = path.join(root, 'android/app/src/main/java/com/futverse/app/presentation');
const files = fs.readdirSync(presentation).filter(name => name.endsWith('.kt'));
assert.ok(files.length >= 5, 'expected multiple native presentation files');
const forbidden = [
  [/android\\.webkit\\.WebView/, 'WebView type'],
  [/evaluateJavascript/, 'JavaScript evaluation'],
  [/@JavascriptInterface/, 'JavaScript bridge annotation'],
  [/querySelector/, 'legacy DOM selector'],
  [/document\\.querySelector/, 'legacy DOM access'],
  [/window\\.FutverseShell/, 'legacy UI bridge'],
  [/data-fv=/, 'legacy DOM action selector']
];
for (const name of files) {
  const source = fs.readFileSync(path.join(presentation, name), 'utf8');
  for (const [pattern, label] of forbidden) {
    assert.ok(!pattern.test(source), name + ' must not depend on ' + label);
  }
}
const host = fs.readFileSync(path.join(presentation, 'NativeShellHostView.kt'), 'utf8');
assert.match(host, /interface NativeShellActions/);
assert.match(host, /NativeCareerDashboardScreen/);
assert.match(host, /NativeCareerSectionScreen/);
assert.match(host, /NativeSaveSelectionScreen/);
console.log('Native presentation boundary passed: Compose screens do not call WebView, DOM, or legacy UI APIs.');
