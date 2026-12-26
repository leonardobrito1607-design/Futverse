'use strict';
// Static contract regression for the V19 browser save importer.
// Protects the persistence boundary without requiring a DOM or real user save.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const htmlPath = path.join(__dirname, '..', 'pwa', 'index.html');
const html = fs.readFileSync(htmlPath, 'utf8');
function functionBody(name) {
  const marker = `function ${name}(`;
  const start = html.indexOf(marker);
  assert.notEqual(start, -1, `Missing ${name}()`);
  const open = html.indexOf('{', start);
  let depth = 0, quote = null, escaped = false;
  for (let i = open; i < html.length; i++) {
    const ch = html[i];
    if (quote) {
      if (escaped) escaped = false;
      else if (ch === '\\\\') escaped = true;
      else if (ch === quote) quote = null;
      continue;
    }
    if (ch === '"' || ch === "'" || ch === '`') { quote = ch; continue; }
    if (ch === '{') depth++;
    if (ch === '}' && --depth === 0) return html.slice(open + 1, i);
  }
  throw new Error(`Unclosed function ${name}()`);
}
const persist = functionBody('persist');
const restore = functionBody('restoreSaveData');
const importer = functionBody('importSaveFile');
assert.match(html, /const FORMAT_VERSION\\s*=\\s*19\\s*;/, 'Legacy save format must remain V19');
assert.match(html, /return \\{formatVersion:FORMAT_VERSION,state:snapshot,competitions:clone\\(competitions\\),savedAt:/, 'Save envelope contract changed');
assert.match(persist, /if\\(preserveExistingSave\\)[\\s\\S]*?return false/, 'Recovery lock must block overwrites');
assert.match(persist, /localStorage\\.setItem\\(STORAGE_KEY,JSON\\.stringify\\(serializeSave\\(\\)\\)\\)/, 'Persistence must write the serialized save');
assert.match(restore, /const previous=\\{state,competitions,globalClubDirectoryCache,migrationMessage,storageAvailable\\}/, 'Restore must retain rollback references');
assert.match(restore, /catch\\(error\\)[\\s\\S]*?state=previous\\.state;competitions=previous\\.competitions/, 'Restore must roll back in-memory state on invalid input');
assert.match(importer, /if\\(!persist\\(\\)\\)/, 'Import must reject if storage write fails');
assert.match(importer, /state=previous\\.state;competitions=previous\\.competitions;globalClubDirectoryCache=previous\\.globalClubDirectoryCache/, 'Failed import must restore previous in-memory career');
assert.match(importer, /recoverySaveRaw=raw;preserveExistingSave=true;storageAvailable=false/, 'Failed import must retain imported JSON for recovery and lock overwrites');
assert.match(importer, /resolve\\(info\\)/, 'Successful import must resolve only after persistence succeeds');
console.log('PASS save import safety contract: V19 envelope, rollback, write verification and recovery preservation');
