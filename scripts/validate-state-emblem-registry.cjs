'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

const file = path.resolve(__dirname, '../data/branding/state-competition-emblems-2027.json');
const registry = JSON.parse(fs.readFileSync(file, 'utf8'));
const items = registry.competitions;
// Federation identity and tournament identity are audited independently.

assert.equal(registry.schemaVersion, 1, 'unsupported registry schema');
assert.equal(registry.season, 2027, 'registry season must be 2027');
assert.equal(items.length, 30, 'expected 30 state competition records');
assert.equal(new Set(items.map(x => x.competitionId)).size, 30, 'competition IDs must be unique');

for (const item of items) {
  assert.ok(item.competitionId && item.competitionName && item.state && item.division, 'required competition identity missing');
  assert.equal(item.season, 2027, item.competitionId + ': wrong season');
  assert.ok(item.federationLogo && item.competitionEmblem, item.competitionId + ': logo fields missing');
  if (item.federationLogo.status === 'not_separately_audited') {
    assert.equal(item.federationLogo.assetUrl, null, item.competitionId + ': unaudited federation logo cannot have an approved asset');
  } else {
    assert.ok(item.federationLogo.sourceUrl, item.competitionId + ': federation logo needs an official source');
    assert.ok(item.federationLogo.assetFolderUrl || item.federationLogo.assetUrl, item.competitionId + ': federation logo source needs a published asset location');
  }
  if (item.federationLogo.assetUrl && item.competitionEmblem.assetUrl) {
    assert.notEqual(item.federationLogo.assetUrl, item.competitionEmblem.assetUrl, item.competitionId + ': federation logo cannot be reused as competition emblem without explicit proof');
  }
  assert.equal(item.competitionEmblem.visuallyVerified, false, item.competitionId + ': unreviewed asset cannot be marked visually verified');
  assert.equal(item.competitionEmblem.licenseStatus, 'unknown', item.competitionId + ': rights must remain unknown until reviewed');
  assert.equal(item.competitionEmblem.sha256, null, item.competitionId + ': checksum must remain null until the exact asset is downloaded and hashed');
  assert.ok(['2027', '2026', '2025', 'unknown'].includes(item.competitionEmblem.seasonValidity), item.competitionId + ': invalid season validity');
  assert.equal(item.competitionEmblem.currentFor2027, item.competitionEmblem.seasonValidity === '2027', item.competitionId + ': season flag must match explicit season validity');
  assert.equal(item.competitionEmblem.format, 'unverified', item.competitionId + ': file format must remain unverified until bytes are inspected');
  assert.ok(item.competitionEmblem.sourceFormatHint, item.competitionId + ': source format hint missing');
  assert.equal(item.verificationStatus, 'pending_primary_source_and_visual_review', item.competitionId + ': cannot be promoted without review');
  if (!item.competitionEmblem.assetUrl) {
    assert.notEqual(item.competitionEmblem.sourceFormatHint, 'png', item.competitionId + ': no PNG hint without a candidate asset');
  }
  if (item.competitionEmblem.status.includes('federation_logo_not_competition')) {
    assert.equal(item.competitionEmblem.assetUrl, null, item.competitionId + ': federation logo must not be used as tournament emblem');
  }
}
console.log(JSON.stringify({
  ok: true,
  competitionRecords: items.length,
  configuredReferences: items.filter(x => x.competitionEmblem.assetUrl).length,
  primarySourceEvidence: items.filter(x => x.competitionEmblem.sourceUrl && x.competitionEmblem.publisher).length,
  visuallyVerified: items.filter(x => x.competitionEmblem.visuallyVerified).length,
  licenseApproved: items.filter(x => x.competitionEmblem.licenseStatus === 'approved').length,
  pendingReview: items.filter(x => x.verificationStatus !== 'verified').length
}, null, 2));
