const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = process.argv[2];
assert.ok(root, 'project root argument is required');
const htmlFiles = ['pwa/index.html', 'android/app/src/main/assets/index.html'];
const activity = fs.readFileSync(path.join(root, 'android/app/src/main/java/com/futverse/app/MainActivity.java'), 'utf8');
const host = fs.readFileSync(path.join(root, 'android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt'), 'utf8');
const screen = fs.readFileSync(path.join(root, 'android/app/src/main/java/com/futverse/app/presentation/NativeCareerCreationScreen.kt'), 'utf8');

for (const rel of htmlFiles) {
  const html = fs.readFileSync(path.join(root, rel), 'utf8');
  assert.match(html, /function createCareer\(nameOverride\)/, rel + ' must accept the native career name');
  assert.match(html, /typeof nameOverride==='string'\?nameOverride/, rel + ' must prefer the native input');
  assert.match(html, /\.trim\(\)\.slice\(0,28\)/, rel + ' must normalize and bound career names');
  const match = html.match(/  function createCareer\(nameOverride\)\{[\s\S]*?\n  \}/);
  assert.ok(match, 'createCareer implementation must be extractable for contract testing');
  const saved = [];
  const opened = [];
  const launched = [];
  const context = {
    Date: { now: () => 123456789 },
    Math,
    $: () => ({ value: 'Legacy hidden input' }),
    makeSlotName: (id, name) => saved.push({ id, name }),
    enterCareer: id => opened.push(id),
    launchOrReload: id => launched.push(id)
  };
  const createCareer = vm.runInNewContext('(' + match[0].trim() + ')', context);
  createCareer('  Minha Jornada  ');
  assert.equal(saved[0].name, 'Minha Jornada');
  assert.equal(saved[0].id, opened[0]);
  assert.equal(opened.length, 1);
  assert.equal(launched.length, 0);
  createCareer('x'.repeat(40));
  assert.equal(saved[1].name.length, 28);
}

assert.match(screen, /fun NativeCareerCreationScreen/);
assert.match(screen, /OutlinedTextField/);
assert.match(screen, /careerName = it\.take\(28\)/);
assert.match(screen, /onCreate\(careerName\.trim\(\)\)/);
assert.match(screen, /enabled = careerName\.isNotBlank\(\)/, 'empty career names must not create blank save slots');

assert.match(host, /fun onCreateCareer\(name: String\)/);
assert.match(host, /"new-career" -> NativeCareerCreationScreen/);
assert.match(host, /onCreateCareer = \{ screen = "new-career" \}/);
assert.match(host, /if \(screen == "new-career"\)/);
assert.match(host, /onSettings = \{ screen = "settings" \}/, 'launcher settings must open the native settings screen');
assert.match(host, /onAbout = \{ screen = "about" \}/, 'launcher about must open the native about screen');
assert.match(host, /"settings" -> NativeSettingsScreen/);
assert.match(host, /"about" -> NativeAboutScreen/);
assert.match(activity, /onCreateCareer\(String name\)/);
assert.match(activity, /runLegacyShellAction\("createCareer", name\)/);
console.log('Native career creation form, name validation and save-engine handoff tests passed.');
