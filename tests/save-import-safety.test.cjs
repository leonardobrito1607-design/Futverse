'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const html = fs.readFileSync(path.join(__dirname, '..', 'pwa', 'index.html'), 'utf8');
function section(startMarker, endMarker) {
  const start = html.indexOf(startMarker);
  assert.notEqual(start, -1, 'Missing source marker: ' + startMarker);
  const end = html.indexOf(endMarker, start + startMarker.length);
  assert.notEqual(end, -1, 'Missing end marker: ' + endMarker);
  return html.slice(start, end);
}
const persist = section('function persist(){', 'function restoreSaveDataUnsafe(');
const restore = section('function restoreSaveData(data){', 'function loadStoredData(){');
const importer = section('function importSaveFile(file){', 'function resetAll(){');
assert.match(html, /const FORMAT_VERSION\s*=\s*19\s*;/, 'Legacy save format must remain V19');
assert.match(html, /return \{formatVersion:FORMAT_VERSION,state:snapshot,competitions:clone\(competitions\),savedAt:/, 'Save envelope contract changed');
assert.ok(persist.includes('if(preserveExistingSave){') || persist.includes('if(preserveExistingSave||global.__FUTVERSE_STORAGE_WRITE_LOCKED__===true||global.__FUTVERSE_STORAGE_RESTORE_IN_PROGRESS__===true){'), 'Recovery or transactional storage locks must block overwrites');
assert.match(persist, /localStorage\.setItem\(STORAGE_KEY,JSON\.stringify\(serializeSave\(\)\)\)/, 'Persistence must write serialized save');
assert.match(persist, /catch\(error\)\{storageAvailable=false;return false;\}[\s\S]*?try\{global\.FutverseShell\?\.syncCurrentSave\?\.\(state\);\}[\s\S]*?catch\(error\)\{console\.warn/, 'Metadata failure must not be reported as a failed data commit');
assert.match(restore, /const previous=\{state,competitions,globalClubDirectoryCache,migrationMessage,storageAvailable\}/, 'Restore must retain rollback references');
assert.match(restore, /catch\(error\)[\s\S]*?state=previous\.state;competitions=previous\.competitions/, 'Restore must roll back invalid input');
assert.match(importer, /if\(!persist\(\)\)/, 'Import must reject if storage write fails');
assert.match(importer, /state=previous\.state;competitions=previous\.competitions;globalClubDirectoryCache=previous\.globalClubDirectoryCache/, 'Failed import must restore previous career');
assert.match(importer, /recoverySaveRaw=raw;preserveExistingSave=true;storageAvailable=false/, 'Failed import must preserve imported JSON and lock overwrites');
assert.match(importer, /resolve\(info\)/, 'Import must resolve after persistence succeeds');
console.log('PASS save import safety contract: V19 envelope, rollback, verified commit and recovery preservation');


// Execute the real importer body against isolated stubs to verify success and failure paths.
const vm = require('node:vm');
const importerStart = html.indexOf('function importSaveFile(file){');
const importerEnd = html.indexOf('function resetAll(){', importerStart);
assert.notEqual(importerStart, -1, 'Importer source must exist');
assert.notEqual(importerEnd, -1, 'Importer end marker must exist');
const importerSource = html.slice(importerStart, importerEnd);
function createHarness(writeOk) {
  const context = {
    state: { career: 'previous' },
    competitions: [{ id: 'previous' }],
    globalClubDirectoryCache: { cached: true },
    migrationMessage: 'previous message',
    storageAvailable: true,
    recoverySaveRaw: null,
    preserveExistingSave: false,
    persist: () => writeOk,
    restoreSaveData(data) {
      if (!data || !data.state) throw new Error('invalid fixture');
      context.state = data.state;
      context.competitions = data.competitions || [];
      context.globalClubDirectoryCache = null;
      context.migrationMessage = 'imported';
      context.recoverySaveRaw = null;
      context.preserveExistingSave = false;
      return { imported: true };
    },
    FileReader: class {
      readAsText(file) {
        if (file.readError) { this.onerror(); return; }
        this.result = file.content;
        this.onload();
      }
    },
    Error,
    Promise,
    console
  };
  vm.runInNewContext(importerSource, context);
  return context;
}
(async () => {
  const validRaw = JSON.stringify({ state: { career: 'new' }, competitions: [{ id: 'new' }] });
  const success = createHarness(true);
  const successResult = await success.importSaveFile({ content: validRaw });
  assert.equal(successResult.imported, true);
  assert.equal(success.state.career, 'new');
  assert.equal(success.recoverySaveRaw, null);
  assert.equal(success.preserveExistingSave, false);

  const failure = createHarness(false);
  const oldState = failure.state;
  const oldCompetitions = failure.competitions;
  await assert.rejects(failure.importSaveFile({ content: validRaw }), /não pôde ser gravado/i);
  assert.equal(failure.state, oldState, 'Failed write must restore prior state reference');
  assert.equal(failure.competitions, oldCompetitions, 'Failed write must restore prior competition reference');
  assert.equal(failure.recoverySaveRaw, validRaw, 'Failed write must retain imported raw JSON');
  assert.equal(failure.preserveExistingSave, true, 'Failed write must lock later overwrites');
  assert.equal(failure.storageAvailable, false);

  const invalid = createHarness(true);
  const invalidState = invalid.state;
  await assert.rejects(invalid.importSaveFile({ content: '{broken json' }));
  assert.equal(invalid.state, invalidState, 'Invalid JSON must not mutate the current career');

  const readError = createHarness(true);
  await assert.rejects(readError.importSaveFile({ readError: true }), /Não foi possível ler/);
  console.log('PASS executable save import scenarios: successful commit, failed write rollback, invalid JSON and read error');
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
