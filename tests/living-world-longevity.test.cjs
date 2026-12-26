'use strict';
const assert = require('node:assert/strict');
const Engine = require('../living-world-engine.js');

function fixture(clubCount=120) {
  const clubs = Array.from({length:clubCount},(_,i)=>`Clube ${String(i+1).padStart(4,'0')}`);
  const competitions=[];
  for(let i=0;i<clubs.length;i+=20) competitions.push({id:`league_${i/20}`,type:'league',region:i%40===0?'Brasil':'Inglaterra',teams:clubs.slice(i,i+20)});
  const state={season:2027,profiles:{},standings:{},livingWorld:null};
  for(const club of clubs) state.profiles[club]={strength:42+(Engine.hash(club)%48),finance:55,management:58,infrastructure:54,academy:45+(Engine.hash('academy'+club)%50),cash:22,debt:25,crisisLevel:0};
  for(const comp of competitions) state.standings[comp.id]=comp.teams.map((name,index)=>({name,p:38,pts:(comp.teams.length-index)*5,gf:60-index,ga:20+index}));
  return {state,competitions,clubs};
}

const {state,competitions,clubs}=fixture();
const world=Engine.ensure(state,competitions);
assert.equal(world.clubs.length,120);
assert.equal(Engine.diagnostics(state,competitions).squadCoveragePercent,100);
for(let i=0;i<200;i++) {
  const report=Engine.processSeasonEnd(state,competitions,[]);
  assert.ok(report && report.ok && !report.skipped,`season ${state.season} must process once`);
  state.season++;
  if((i+1)%25===0) {
    const d=Engine.diagnostics(state,competitions);
    assert.equal(d.clubsWithoutFullSquads,0,`all clubs must retain full squads after ${i+1} seasons`);
    assert.ok(d.activePlayers>0 && d.activePlayers<=40000);
  }
}
assert.equal(world.lastProcessedSeason,2226);
assert.equal(world.seasons.length,100);
assert.equal(Engine.diagnostics(state,competitions).squadCoveragePercent,100);
assert.equal(new Set(world.players.map(p=>p.id)).size,world.players.length);
for(const p of world.players) {
  assert.ok(p.age>=16 && p.age<=35);
  assert.ok(p.overall>=20 && p.overall<=99);
  assert.ok(p.potential>=p.overall && p.potential<=96);
  assert.ok(clubs.includes(p.club));
}
state.season--;
const before=JSON.stringify(world);
assert.equal(Engine.processSeasonEnd(state,competitions,[]).skipped,true);
assert.equal(JSON.stringify(world),before,'same-season processing must be idempotent');
state.season++;
const restored=Engine.hydrate(JSON.parse(JSON.stringify(Engine.compact(world))));
assert.equal(restored.players.length,world.players.length);
assert.deepEqual(restored.players[0],world.players[0]);
assert.equal(Object.keys(restored.managers).length,120);
console.log(JSON.stringify({ok:true,clubs:120,seasons:200,players:world.players.length,retirements:world.retiredPlayers,transfers:world.totals.transfers,squadCoverage:Engine.diagnostics(state,competitions).squadCoveragePercent,retainedSummaries:world.seasons.length,saveRoundTrip:'PASS',idempotency:'PASS'},null,2));
