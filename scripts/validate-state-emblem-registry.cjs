'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

const file = path.resolve(__dirname, '../data/branding/state-competition-emblems-2027.json');
const registry = JSON.parse(fs.readFileSync(file, 'utf8'));
const items = registry.competitions;

assert.equal(registry.schemaVersion, 1, 'unsupported registry schema');
assert.equal(registry.season, 2027, 'registry season must be 2027');
assert.equal(items.length, 30, 'expected 30 state competition records');
assert.equal(new Set(items.map(x => x.competitionId)).size, 30, 'competition IDs must be unique');
assert.equal(items.filter(x => x.competitionEmblem.assetUrl).length, 6, 'baseline configured URL count changed; review before updating this assertion');

for (const item of items) {
  assert.ok(item.competitionId && item.competitionName && item.state && item.division, 'required competition identity missing');
  assert.equal(item.season, 2027, item.competitionId + ': wrong season');
  assert.ok(item.federationLogo && item.competitionEmblem, item.competitionId + ': logo fields missing');
  assert.equal(item.federationLogo.status, 'not_separately_audited', item.competitionId + ': federation identity must not be silently treated as a tournament emblem');
  assert.equal(item.competitionEmblem.visuallyVerified, false, item.competitionId + ': unreviewed asset cannot be marked visually verified');
  assert.equal(item.competitionEmblem.licenseStatus, 'unknown', item.competitionId + ': rights must remain unknown until reviewed');
  assert.equal(item.competitionEmblem.sha256, null, item.competitionId + ': checksum must remain null until the exact asset is downloaded and hashed');
  assert.equal(item.verificationStatus, 'pending_primary_source_and_visual_review', item.competitionId + ': cannot be promoted without review');
  if (!item.competitionEmblem.assetUrl) {
    assert.equal(item.competitionEmblem.format, 'not_confirmed', item.competitionId + ': missing asset must not claim a format');
  }
  if (item.competitionEmblem.status.includes('federation_logo_not_competition')) {
    assert.equal(item.competitionEmblem.assetUrl, null, item.competitionId + ': federation logo must not be used as tournament emblem');
  }
}
console.log(JSON.stringify({
  ok: true,
  competitionRecords: items.length,
  configuredReferences: items.filter(x => x.competitionEmblem.assetUrl).length,
  visuallyVerified: items.filter(x => x.competitionEmblem.visuallyVerified).length,
  licenseApproved: items.filter(x => x.competitionEmblem.licenseStatus === 'approved').length,
  pendingReview: items.filter(x => x.verificationStatus !== 'verified').length
}, null, 2));
