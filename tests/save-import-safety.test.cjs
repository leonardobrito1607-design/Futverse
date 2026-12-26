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
assert.match(persist, /if\(preserveExistingSave\)[\s\S]*?return false/, 'Recovery lock must block overwrites');
assert.match(persist, /localStorage\.setItem\(STORAGE_KEY,JSON\.stringify\(serializeSave\(\)\)\)/, 'Persistence must write serialized save');
assert.match(persist, /catch\(error\)\{storageAvailable=false;return false;\}[\s\S]*?try\{global\.FutverseShell\?\.syncCurrentSave\?\.\(state\);\}[\s\S]*?catch\(error\)\{console\.warn/, 'Metadata failure must not be reported as a failed data commit');
assert.match(restore, /const previous=\{state,competitions,globalClubDirectoryCache,migrationMessage,storageAvailable\}/, 'Restore must retain rollback references');
assert.match(restore, /catch\(error\)[\s\S]*?state=previous\.state;competitions=previous\.competitions/, 'Restore must roll back invalid input');
assert.match(importer, /if\(!persist\(\)\)/, 'Import must reject if storage write fails');
assert.match(importer, /state=previous\.state;competitions=previous\.competitions;globalClubDirectoryCache=previous\.globalClubDirectoryCache/, 'Failed import must restore previous career');
assert.match(importer, /recoverySaveRaw=raw;preserveExistingSave=true;storageAvailable=false/, 'Failed import must preserve imported JSON and lock overwrites');
assert.match(importer, /resolve\(info\)/, 'Import must resolve after persistence succeeds');
console.log('PASS save import safety contract: V19 envelope, rollback, verified commit and recovery preservation');
