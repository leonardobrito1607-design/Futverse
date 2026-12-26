'use strict';
// Opt-in benchmark for the long-term living-world engine. Does not alter engine code.
// Usage: FUTVERSE_BENCH_SEASONS=20 node tests/living-world-benchmark.cjs
const Engine = require('../living-world-engine.js');
const clubCount = Math.max(20, Number(process.env.FUTVERSE_BENCH_CLUBS) || 1645);
const seasonCount = Math.max(1, Number(process.env.FUTVERSE_BENCH_SEASONS) || 10);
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
const started = process.hrtime.bigint();
Engine.ensure(state, competitions);
const initializationMs = Number(process.hrtime.bigint() - started) / 1e6;
const timings = [];
for (let i = 0; i < seasonCount; i++) {
  const seasonStarted = process.hrtime.bigint();
  const report = Engine.processSeasonEnd(state, competitions, []);
  const elapsedMs = Number(process.hrtime.bigint() - seasonStarted) / 1e6;
  if (!report || (!report.ok && !report.skipped)) throw new Error(`Season ${state.season} failed`);
  timings.push({ season: state.season, elapsedMs: Math.round(elapsedMs * 10) / 10, players: state.livingWorld.players.length });
  state.season++;
}
const diagnostics = Engine.diagnostics(state, competitions);
if (diagnostics.clubsWithoutFullSquads !== 0) throw new Error('Squad coverage regression');
console.log(JSON.stringify({
  ok: true, clubCount, seasonCount,
  initializationMs: Math.round(initializationMs * 10) / 10, timings,
  totalMs: Math.round(Number(process.hrtime.bigint() - started) / 1e6),
  memory: process.memoryUsage(), diagnostics
}, null, 2));
