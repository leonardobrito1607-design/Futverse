'use strict';
const assert = require('node:assert/strict');
const { validateStorageSnapshot } = require('../scripts/snapshot-validator.cjs');

const valid = {
  schema: 'futverse-storage-snapshot',
  version: 1,
  createdAt: '2026-12-26T12:00:00.000Z',
  entries: [
    { key: 'footballUniverse2027', value: ' { "formatVersion":19 } ' },
    { key: 'futverseCareerSlotsMetaV1', value: '{"orphan":"preserve"}' },
    { key: 'unknown-extension-key', value: 'opaque value' }
  ]
};
const raw = JSON.stringify(valid);
const accepted = validateStorageSnapshot(raw);
assert.equal(accepted.ok, true);
assert.equal(accepted.summary.entryCount, 3);
assert.equal(accepted.snapshot.entries[0].value, valid.entries[0].value, 'Raw save string must remain byte-for-byte unchanged');
assert.equal(accepted.snapshot.entries[2].key, 'unknown-extension-key', 'Unknown keys must be preserved');

function rejected(mutator, code) {
  const copy = JSON.parse(JSON.stringify(valid));
  mutator(copy);
  const result = validateStorageSnapshot(JSON.stringify(copy));
  assert.equal(result.ok, false, 'Expected invalid snapshot to be rejected');
  assert.equal(result.code, code);
}
assert.equal(validateStorageSnapshot('{broken').code, 'INVALID_JSON');
assert.equal(validateStorageSnapshot(null).code, 'NOT_TEXT');
rejected(x => { x.schema = 'other'; }, 'UNKNOWN_SCHEMA');
rejected(x => { x.version = 2; }, 'UNKNOWN_VERSION');
rejected(x => { delete x.entries; }, 'INVALID_ENTRIES');
rejected(x => { x.entries = [x.entries[0], x.entries[0]]; }, 'DUPLICATE_KEY');
rejected(x => { x.entries[0].key = '  '; }, 'INVALID_KEY');
rejected(x => { x.entries[0].value = { save: true }; }, 'INVALID_VALUE');
rejected(x => { x.entries[0] = null; }, 'INVALID_ENTRY');
rejected(x => { x.createdAt = ''; }, 'INVALID_DATE');
assert.equal(validateStorageSnapshot(raw, { maxBytes: 8 }).code, 'TOO_LARGE');
assert.equal(validateStorageSnapshot(raw, { maxEntries: 2 }).code, 'TOO_MANY_ENTRIES');
assert.equal(validateStorageSnapshot(raw, { maxValueLength: 4 }).code, 'VALUE_TOO_LARGE');
assert.equal(validateStorageSnapshot(JSON.stringify({ ...valid, entries: [{ key: 'a', value: '12345' }] }), { maxBytes: 4 }).code, 'TOO_LARGE');
const empty = validateStorageSnapshot(JSON.stringify({ ...valid, entries: [] }));
assert.equal(empty.ok, true, 'An intentionally empty snapshot remains structurally valid');
console.log('PASS snapshot validator: valid envelope, exact raw values, unknown keys, malformed data, duplicates and size limits');
