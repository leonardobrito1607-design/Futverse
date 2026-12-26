'use strict';
// Diagnostic profiler for combined scale + longevity. It does not modify engine behavior.
// Usage: FUTVERSE_PROFILE_SEASONS=200 node tests/living-world-profile.cjs
// Optional: FUTVERSE_PROFILE_GC_EACH_SEASON=1 node --expose-gc tests/living-world-profile.cjs
const Engine = require('../living-world-engine.js');
const v8 = require('node:v8');
const clubCount = Math.max(20, Number(process.env.FUTVERSE_PROFILE_CLUBS) || 1645);
const seasonCount = Math.max(1, Number(process.env.FUTVERSE_PROFILE_SEASONS) || 200);
const gcEachSeason = process.env.FUTVERSE_PROFILE_GC_EACH_SEASON === '1';
const clubs = Array.from({ length: clubCount }, (_, i) => `Clube ${String(i + 1).padStart(4, '0')}`);
const competitions = [];
for (let i = 0; i < clubs.length; i += 20) {
  competitions.push({ id: `league_${i / 20}`, type: 'league', region: i % 40 === 0 ? 'Brasil' : 'Inglaterra', teams: clubs.slice(i, i + 20) });
}
const state = { season: 2027, profiles: {}, standings: {}, livingWorld: null };
for (const club of clubs) state.profiles[club] = {
  strength: 42 + (Engine.hash(club) % 48), finance: 55, management: 58,
  infrastructure: 54, academy: 45 + (Engine.hash(`academy${club}`) % 50),
  cash: 22, debt: 25, crisisLevel: 0
};
for (const competition of competitions) {
  state.standings[competition.id] = competition.teams.map((name, index) => ({
    name, p: 38, pts: (competition.teams.length - index) * 5, gf: 60 - index, ga: 20 + index
  }));
}
const runStarted = process.hrtime.bigint();
const initStarted = process.hrtime.bigint();
Engine.ensure(state, competitions);
const initializationMs = Number(process.hrtime.bigint() - initStarted) / 1e6;
const timings = [];
for (let i = 0; i < seasonCount; i++) {
  const seasonStarted = process.hrtime.bigint();
  const report = Engine.processSeasonEnd(state, competitions, []);
  const elapsedMs = Number(process.hrtime.bigint() - seasonStarted) / 1e6;
  if (!report || (!report.ok && !report.skipped)) throw new Error(`Season ${state.season} failed`);
  const memory = process.memoryUsage();
  const record = {
    season: state.season, elapsedMs: Math.round(elapsedMs * 10) / 10,
    players: state.livingWorld.players.length,
    generated: report.generated, retired: report.retired, transfers: report.transfers,
    archived: Number(state.livingWorld.totals.archived) || 0,
    heapUsedMB: Math.round(memory.heapUsed / 1048576 * 10) / 10,
    heapLimitMB: Math.round(v8.getHeapStatistics().heap_size_limit / 1048576),
    rssMB: Math.round(memory.rss / 1048576 * 10) / 10
  };
  timings.push(record);
  console.log(JSON.stringify(record));
  state.season++;
  if (gcEachSeason) {
    if (typeof global.gc !== 'function') throw new Error('GC mode requires node --expose-gc');
    global.gc();
  }
}
const diagnostics = Engine.diagnostics(state, competitions);
if (diagnostics.clubsWithoutFullSquads !== 0) throw new Error('Squad coverage regression');
const elapsedMs = Number(process.hrtime.bigint() - runStarted) / 1e6;
console.log(JSON.stringify({
  complete: true, clubCount, seasonCount, initializationMs: Math.round(initializationMs * 10) / 10,
  elapsedMs: Math.round(elapsedMs), memory: process.memoryUsage(), diagnostics
}, null, 2));
