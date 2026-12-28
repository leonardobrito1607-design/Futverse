'use strict';
const assert=require('node:assert/strict');
const Engine=require('../living-world-engine.js');
const clubs=Array.from({length:120},(_,i)=>'Clube '+String(i+1).padStart(4,'0'));
const competitions=[];
for(let i=0;i<clubs.length;i+=20) competitions.push({id:'league_'+(i/20),type:'league',region:i%40===0?'Brasil':'Inglaterra',teams:clubs.slice(i,i+20)});
const state={season:2027,profiles:{},standings:{},livingWorld:null};
for(const club of clubs) state.profiles[club]={strength:42+(Engine.hash(club)%48),finance:55,management:58,infrastructure:54,academy:45+(Engine.hash('academy'+club)%50),cash:22,debt:25,crisisLevel:0};
for(const comp of competitions) state.standings[comp.id]=comp.teams.map((name,index)=>({name,p:38,pts:(comp.teams.length-index)*5,gf:60-index,ga:20+index}));
const world=Engine.ensure(state,competitions);
assert.equal(Engine.diagnostics(state,competitions).squadCoveragePercent,100);
const required={GOL:2,ZAG:3,LAT:3,VOL:2,MC:2,MEI:2,PE:1,PD:1,ATA:2};
function audit(label){
 const failures=[];let minSquad=Infinity,maxSquad=0;
 for(const club of clubs){
  const roster=world.players.filter(p=>p.club===club&&p.status!=='free_agent'&&Number(p.age)<=35);
  minSquad=Math.min(minSquad,roster.length);maxSquad=Math.max(maxSquad,roster.length);
  assert.ok(roster.length<=26,label+': every club must respect the global 26-player squad ceiling');
  for(const [position,target] of Object.entries(required)){
   const count=roster.filter(p=>p.position===position).length;
   if(count<target) failures.push({club,position,expectedAtLeast:target,actual:count});
  }
 }
 assert.deepEqual(failures,[],label+': every club must retain its minimum positional template');
 assert.ok(minSquad>=18,label+': no club may fall below 18 active players');
 return {minSquad,maxSquad};
}
audit('initialization');
for(let season=0;season<200;season++){
 const report=Engine.processSeasonEnd(state,competitions,[]);
 assert.ok(report&&report.ok&&!report.skipped,'season '+state.season+' must process');
 state.season++;
 if((season+1)%25===0) audit('after '+(season+1)+' seasons');
}
const finalAudit=audit('after 200 seasons');
assert.equal(Engine.diagnostics(state,competitions).clubsOverSquadLimit,0,'diagnostics must report no club above the global squad limit');
assert.equal(world.clubs.length,120);
assert.equal(Object.keys(world.managers).length,120);
assert.equal(Engine.diagnostics(state,competitions).squadCoveragePercent,100);
assert.equal(new Set(world.players.map(p=>p.id)).size,world.players.length);
const packed=Engine.compact(world),restored=Engine.hydrate(JSON.parse(JSON.stringify(packed)));
assert.equal(restored.players.length,world.players.length);
assert.deepEqual(restored.players[0],world.players[0]);
console.log(JSON.stringify({ok:true,clubs:120,seasons:200,positionalCoverage:'100%',globalSquadLimit:26,squadCeiling:'PASS',squadCoverage:'100%',minSquad:finalAudit.minSquad,maxSquad:finalAudit.maxSquad,players:world.players.length,transfers:world.totals.transfers,retirements:world.totals.retirements,saveRoundTrip:'PASS'},null,2));
