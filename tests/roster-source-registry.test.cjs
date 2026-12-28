'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const sources = JSON.parse(fs.readFileSync(path.join(root, 'data/rosters/sources-2027.json'), 'utf8'));
const rules = JSON.parse(fs.readFileSync(path.join(root, 'data/rosters/registration-rules-2027.json'), 'utf8'));

assert.equal(sources.schemaVersion, 1);
assert.equal(sources.researchedAt, '2026-12-27');
assert.ok(Array.isArray(sources.sources) && sources.sources.length >= 33);
const ids = new Set();
for (const source of sources.sources) {
  assert.ok(source.sourceId && !ids.has(source.sourceId), 'source IDs must be unique');
  ids.add(source.sourceId);
  assert.match(source.url, /^https:\/\//, 'all source links must use HTTPS');
  assert.equal(source.accessedAt, '2026-12-27');
  assert.ok(source.organization && source.dataKind && source.completeness && source.confidence);
  assert.ok(Array.isArray(source.limitations) && source.limitations.length > 0,
    'each source must state its limitations');
  if (source.dataKind.includes('competition') || source.dataKind === 'official_player_statistics') {
    assert.ok(source.limitations.length > 0, 'competition/stats sources cannot be silently treated as full club rosters');
  }
}
assert.ok(sources.sources.some(x => x.sourceId === 'atletico-mg-official-mens-squad-2026-27'));
assert.ok(sources.sources.some(x => x.sourceId === 'bahia-official-mens-squad-2026-27'));
assert.ok(sources.sources.some(x => x.sourceId === 'fortaleza-official-first-team-squad-2026-27'));
assert.ok(sources.sources.some(x => x.sourceId === 'vila-nova-official-professional-squad-2026-27'));
assert.ok(sources.sources.some(x => x.sourceId === 'sao-paulo-official-mens-professional-squad-2026-27'));
assert.ok(sources.sources.some(x => x.sourceId === 'gremio-official-mens-professional-squad-2026-27'));
assert.ok(sources.sources.some(x => x.sourceId === 'mirassol-official-squad-2026-27'));
assert.ok(sources.sources.some(x => x.sourceId === 'fluminense-official-mens-professional-squad-2026-27'));
assert.ok(sources.sources.some(x => x.sourceId === 'juventude-official-professional-squad-page-2026-27'));
assert.ok(sources.sources.some(x => x.sourceId === 'vitoria-official-presskit-squad-2026'));
assert.ok(sources.sources.some(s => s.sourceId === 'flamengo-2027-head-coach-and-staff-arrival'));
assert.ok(sources.sources.some(s => s.sourceId === 'flamengo-2027-carioca-professional-squad-plan'));
assert.ok(sources.sources.some(s => s.sourceId === 'sao-paulo-official-player-historical-dossier-date-anomaly'));
const cbfClub = sources.sources.find(x => x.sourceId === 'cbf-santos-2026-team-athlete-records');
assert.ok(cbfClub.fields.includes('registeredClub') && cbfClub.fields.includes('currentClub'));
const palmeiras = sources.sources.find(x => x.sourceId === 'palmeiras-official-first-team-and-loans');
assert.ok(palmeiras.fields.includes('loanDestination') && palmeiras.fields.includes('loanUntil'));
const cbf = sources.sources.find(x => x.sourceId === 'cbf-brasileirao-a-2027-registration-rules');
assert.equal(cbf.registration.totalMaximum, 50);
assert.equal(cbf.registration.lists.find(x => x.id === 'A').maximum, 30);
assert.equal(cbf.registration.lists.find(x => x.id === 'B').maximum, 20);
assert.equal(cbf.registration.lists.find(x => x.id === 'B').minimumBirthYear, 2004);
assert.equal(cbf.registration.listAReplacementMaximum, 8);
assert.deepEqual(cbf.registration.matchSheetForeignPlayerLimits, { "2027": 8, "2028": 7, "2029": 6, "2030": 5 });
assert.equal(cbf.registration.playerMayRepresentMaximumClubsInCompetition, 2);
assert.ok(sources.sources.some(x => x.sourceId === 'liga-portugal-2026-27-club-squad-pages'));
assert.ok(sources.sources.some(x => x.sourceId === 'palmeiras-official-current-symbol-definition'));
assert.ok(sources.sources.some(x => x.sourceId === 'palmeiras-official-historical-crest-archive'));
assert.equal(cbf.registration.listBReplacementMaximum, null);
assert.equal(cbf.registration.playerEligibilityRequiresBID, true);
assert.equal(cbf.registration.registrationDeadline, 'day_before_round_30');
assert.equal(cbf.registration.listAReplacementDeadline, 'before_round_32');
assert.equal(cbf.registration.matchSheet.appliesTo, 'match_sheet_per_match');
assert.equal(cbf.registration.matchSheet.notTo, 'registration_list');
assert.ok(sources.sources.some(x => x.sourceId === 'cbf-brasileirao-a-2027-rec'));
assert.ok(sources.sources.some(x => x.sourceId === 'cbf-copa-do-brasil-2027-classified-clubs'));
assert.ok(sources.sources.some(x => x.sourceId === 'cbf-rnc-2027-246-clubs'));
const participants = JSON.parse(fs.readFileSync(path.join(root, 'data/rosters/competition-participants-2027.json'), 'utf8'));
assert.equal(participants.count, 20);
assert.equal(participants.participants.length, 20);
assert.ok(participants.participants.every(x => x.canonicalClubId === null && x.mappingStatus === 'pending_canonical_id_reconciliation'));
assert.equal(new Set(participants.participants.map(x => x.officialName)).size, 20);

const rulesById = new Map(rules.competitions.map(x => [x.ruleId, x]));
const brazil = rulesById.get('CBF-BRA-SERIE-A-2027');
assert.equal(brazil.maximumRegisteredPlayers, 50);
assert.equal(brazil.registrationLists.reduce((n, x) => n + x.maximum, 0), 50);
assert.equal(brazil.registrationLists.find(x => x.id === 'A').maximum, 30);
assert.equal(brazil.registrationLists.find(x => x.id === 'B').maximum, 20);
assert.equal(rules.defaultPolicy.maximumRegisteredPlayers, 25);
assert.equal(rules.defaultPolicy.appliesOnlyWhenCompetitionHasNoSpecificRule, true);
assert.ok(rules.competitions.every(x => x.sourceId && ids.has(x.sourceId)), 'every rule needs a source');
console.log(JSON.stringify({ok:true,sourceRecords:sources.sources.length,competitionRules:rules.competitions.length,cbf2027: '30+20=50',defaultCap:25}, null, 2));
