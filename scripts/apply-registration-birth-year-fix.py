#!/usr/bin/env python3
"""Correct List B eligibility when the engine stores creation season, not birth year."""
from pathlib import Path
import sys

root = Path(sys.argv[1])
engine_path = root / "living-world-engine.js"
engine = engine_path.read_text(encoding="utf-8")

old = """  function playerBirthYear(player, season) {
    const explicit=Number(player?.birthYear ?? player?.yearOfBirth ?? player?.birthSeason);
    if(Number.isInteger(explicit)&&explicit>=1900&&explicit<=season)return explicit;
    const date=String(player?.dateOfBirth ?? player?.birthDate ?? player?.dob ?? '');
    const match=date.match(/^(\\d{4})[-/]/);
    if(match)return Number(match[1]);
    const age=Number(player?.age);
    return Number.isFinite(age)&&age>=0&&age<=60?season-Math.floor(age):null;
  }
"""
new = """  function playerBirthYear(player, season) {
    const explicitValue=player?.birthYear ?? player?.yearOfBirth;
    const explicit=Number(explicitValue);
    if(explicitValue!=null&&Number.isInteger(explicit)&&explicit>=1900&&explicit<=season)return explicit;
    const date=String(player?.dateOfBirth ?? player?.birthDate ?? player?.dob ?? '');
    const match=date.match(/^(\\d{4})[-/]/);
    if(match){
      const year=Number(match[1]);
      if(year>=1900&&year<=season)return year;
    }
    // birthSeason/createdSeason is when this player record entered the simulated
    // world, not the player's year of birth. The engine stores the age at that
    // moment separately, so derive the birth year from both fields.
    const createdSeasonValue=player?.birthSeason ?? player?.createdSeason;
    const ageAtCreationValue=player?.ageAtBirth;
    const createdSeason=Number(createdSeasonValue);
    const ageAtCreation=Number(ageAtCreationValue);
    if(createdSeasonValue!=null&&ageAtCreationValue!=null&&Number.isInteger(createdSeason)&&
       Number.isInteger(ageAtCreation)&&createdSeason>=1900&&createdSeason<=season&&
       ageAtCreation>=0&&ageAtCreation<=60){
      const derived=createdSeason-ageAtCreation;
      if(derived>=1900&&derived<=season)return derived;
    }
    const age=Number(player?.age);
    return Number.isFinite(age)&&age>=0&&age<=60?season-Math.floor(age):null;
  }
"""
if new not in engine:
    count = engine.count(old)
    if count != 1:
        raise SystemExit(f"Expected one playerBirthYear implementation, found {count}")
    engine = engine.replace(old, new, 1)
    engine_path.write_text(engine, encoding="utf-8")
    print("Patched playerBirthYear: derives created-year minus age-at-creation.")
else:
    print("playerBirthYear correction already present; no source change required.")

test = root / "tests" / "competition-registration-birth-year.test.cjs"
test.parent.mkdir(parents=True, exist_ok=True)
test.write_text(r'''const assert = require('node:assert/strict');
const Engine = require('../living-world-engine.js');

const clubs = ['Aurora FC', 'Atlântico FC'];
const competitions = [
  { id: 'default_25', name: 'Liga padrão', teams: clubs },
  {
    id: 'cbf_50',
    name: 'Campeonato Brasileiro Série A 2027',
    teams: clubs,
    registrationLimit: 50,
    registrationLists: [
      { id: 'A', maximum: 30 },
      { id: 'B', maximum: 20, minimumBirthYear: 2004 }
    ]
  }
];
const state = {
  season: 2027,
  profiles: {},
  standings: {},
  livingWorld: null
};
for (const club of clubs) {
  state.profiles[club] = {
    strength: 70, finance: 70, management: 65,
    infrastructure: 60, academy: 65, cash: 80,
    debt: 5, crisisLevel: 0
  };
}
for (const competition of competitions) {
  state.standings[competition.id] = competition.teams.map(name => ({
    name, p: 0, pts: 0, gf: 0, ga: 0
  }));
}

const world = Engine.ensure(state, competitions);
const makePlayer = (id, club, ageAtBirth, overall, extra = {}) => ({
  id, name: id, club, birthSeason: 2027, ageAtBirth,
  age: ageAtBirth, position: 'ATA', nationality: 'Brasil',
  overall, potential: 95, value: 20, contractYears: 3,
  status: 'professional', generated: true, apps: 0, goals: 0,
  ...extra
});

// The engine's generated-player fields are birthSeason + ageAtBirth.
// In 2027, age 23 at creation means born in 2004; age 24 means 2003.
const eligibleU23 = makePlayer('generated-born-2004', clubs[0], 23, 99.9);
const ineligibleOlder = makePlayer('generated-born-2003', clubs[0], 24, 99.8);
world.players.push(eligibleU23, ineligibleOlder);

const cbf = Engine.competitionRegistration(state, clubs[0], 'cbf_50', competitions);
const listBIds = new Set(
  cbf.players.filter(player => cbf.listAssignments[String(player.id)] === 'B').map(player => player.id)
);
assert.ok(listBIds.has(eligibleU23.id), 'generated player born in 2004 must qualify for List B');
assert.ok(!listBIds.has(ineligibleOlder.id), 'generated player born in 2003 must not qualify for List B');

const birthYear = player => {
  if (player.birthYear != null) return Number(player.birthYear);
  if (player.yearOfBirth != null) return Number(player.yearOfBirth);
  if (player.dateOfBirth || player.birthDate || player.dob) {
    return Number(String(player.dateOfBirth || player.birthDate || player.dob).slice(0, 4));
  }
  if (player.birthSeason != null && player.ageAtBirth != null) {
    return Number(player.birthSeason) - Number(player.ageAtBirth);
  }
  return 2027 - Number(player.age);
};
for (const player of cbf.players.filter(item => cbf.listAssignments[String(item.id)] === 'B')) {
  assert.ok(birthYear(player) >= 2004, `List B contains ineligible player ${player.id}`);
}

// Registration is frozen during the season. A departure does not silently
// promote an unregistered player; the next season builds a fresh list.
const original = Engine.competitionRegistration(state, clubs[0], 'default_25', competitions);
assert.equal(original.count, 25);
const departing = original.players[0];
const lateArrival = makePlayer('late-arrival-next-season', clubs[0], 20, 99.95, {
  birthYear: 2007
});
world.players.push(lateArrival);
departing.club = clubs[1];
Engine.ensure(state, competitions);

const frozen = Engine.competitionRegistration(state, clubs[0], 'default_25', competitions);
assert.ok(!frozen.players.some(player => player.id === departing.id), 'departed player must no longer be fielded for old club');
assert.ok(!frozen.players.some(player => player.id === lateArrival.id), 'late arrival must not enter the locked list automatically');
assert.equal(frozen.count, 24, 'a closed registration must not silently fill a vacancy');

state.season = 2028;
const nextSeason = Engine.competitionRegistration(state, clubs[0], 'default_25', competitions);
assert.ok(nextSeason.players.some(player => player.id === lateArrival.id), 'next season must register the incoming player');
assert.ok(!nextSeason.players.some(player => player.id === departing.id), 'next season must not retain the transferred player at the old club');
assert.equal(nextSeason.count, 25);

console.log('PASS: CBF List B birth-year eligibility and season-locked transfer registration.');
''', encoding="utf-8")
print("Created competition-registration-birth-year.test.cjs")
