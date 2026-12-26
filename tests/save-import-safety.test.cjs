'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const html = fs.readFileSync(path.join(__dirname, '..', 'pwa', 'index.html'), 'utf8');
function functionBody(name) {
  const marker = 'function ' + name + '(';
  const start = html.indexOf(marker);
  assert.notEqual(start, -1, 'Missing ' + name + '()');
  const open = html.indexOf('{', start);
  let depth = 0, quote = null, escaped = false;
  for (let i = open; i < html.length; i++) {
    const ch = html[i];
    if (quote) {
      if (escaped) escaped = false;
      else if (ch === '\\') escaped = true;
      else if (ch === quote) quote = null;
      continue;
    }
    if (ch === '"' || ch === "'" || ch.charCodeAt(0) === 96) { quote = ch; continue; }
    if (ch === '{') depth++;
    if (ch === '}' && --depth === 0) return html.slice(open + 1, i);
  }
  throw new Error('Unclosed function ' + name + '()');
}
const persist = functionBody('persist');
const restore = functionBody('restoreSaveData');
const importer = functionBody('importSaveFile');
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
console.log('PASS save import safety contract: V19 envelope, rollback, write verification and recovery preservation');
