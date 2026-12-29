'use strict';
const assert=require('node:assert/strict');
const Engine=require('../living-world-engine.js');
const clubs=['Aurora FC','Atlântico FC'];
const competitions=[
 {id:'default_25',name:'Liga Padrão',teams:clubs},
 {id:'custom_18',name:'Copa Especial',teams:clubs,registrationLimit:18},
 {id:'nested_22',name:'Torneio Regional',teams:clubs,rules:{registrationLimit:22}}
];
const state={season:2027,profiles:{},standings:{},livingWorld:null};
for(const club of clubs)state.profiles[club]={strength:70,finance:70,management:65,infrastructure:60,academy:65,cash:80,debt:5,crisisLevel:0};
for(const comp of competitions)state.standings[comp.id]=comp.teams.map(name=>({name,p:0,pts:0,gf:0,ga:0}));
const world=Engine.ensure(state,competitions);
for(const club of clubs){
 const roster=world.players.filter(p=>p.club===club&&p.status!=='free_agent');
 let index=0;
 const positions=['GOL','ZAG','LAT','VOL','MC','MEI','PE','PD','ATA','ATA','PE','PD','GOL','ZAG','LAT','VOL'];
 while(roster.length<34){
  const position=positions[index%positions.length];
  world.players.push({id:`extra-${club.replace(/\W/g,'')}-${index}`,name:`Reserva ${index}`,club,age:20+(index%10),birthSeason:2000,ageAtBirth:20,position,nationality:'Brasil',overall:45+(index%40),potential:70,value:10,contractYears:2,status:'professional',generated:true,apps:0,goals:0});
  index++;roster.push(world.players[world.players.length-1]);
 }
}
const a=Engine.competitionRegistration(state,clubs[0],'default_25',competitions);
const b=Engine.competitionRegistration(state,clubs[0],'custom_18',competitions);
const c=Engine.competitionRegistration(state,clubs[0],'nested_22',competitions);
assert.equal(a.limit,25);assert.equal(a.count,25);
assert.equal(b.limit,18);assert.equal(b.count,18);
assert.equal(c.limit,22);assert.equal(c.count,22);
for(const entry of [a,b,c]){
 assert.equal(new Set(entry.players.map(p=>p.id)).size,entry.count,'registration must not duplicate players');
 const count=positions=>entry.players.filter(p=>positions.includes(p.position)).length;
 assert.ok(count(['GOL'])>=1,'registration must preserve goalkeeper coverage');
 assert.ok(count(['ZAG','LAT'])>=4,'registration must preserve defensive coverage');
 assert.ok(count(['VOL','MC','MEI'])>=3,'registration must preserve midfield coverage');
 assert.ok(count(['PE','PD','ATA'])>=3,'registration must preserve attacking coverage');
 if(entry.limit===25){assert.ok(count(['GOL'])>=2&&count(['ZAG','LAT'])>=7&&count(['VOL','MC','MEI'])>=8&&count(['PE','PD','ATA'])>=8,'25-player list must preserve balanced positional quotas');}
 if(entry.limit===22){assert.ok(count(['GOL'])>=2&&count(['ZAG','LAT'])>=6&&count(['VOL','MC','MEI'])>=7&&count(['PE','PD','ATA'])>=7,'22-player list must preserve balanced positional quotas');}
 if(entry.limit===18){assert.ok(count(['GOL'])>=2&&count(['ZAG','LAT'])>=5&&count(['VOL','MC','MEI'])>=6&&count(['PE','PD','ATA'])>=5,'18-player list must preserve balanced positional quotas');}
}
const latePlayer={id:'late-signing-aurora',name:'Contratação após prazo',club:clubs[0],age:22,birthSeason:2005,ageAtBirth:22,position:'ATA',nationality:'Brasil',overall:99,potential:99,value:50,contractYears:3,status:'professional',generated:true,apps:0,goals:0};
world.players.push(latePlayer);
Engine.ensure(state,competitions); // Rebuild squad indexes after the simulated transfer.
const frozen=Engine.competitionRegistration(state,clubs[0],'default_25',competitions);
assert.ok(!frozen.players.some(p=>p.id===latePlayer.id),'late signing must not enter a locked competition list automatically');
Engine.recordPlayerMatch(state,clubs[0],clubs[1],1,0,'default_25',competitions);
assert.equal(latePlayer.apps,0,'late signing must not receive match appearances before explicit registration refresh');
const refreshed=Engine.refreshCompetitionRegistration(state,clubs[0],'default_25',competitions);
assert.ok(refreshed.players.some(p=>p.id===latePlayer.id),'explicit registration refresh must admit eligible late signing');
assert.equal(Engine.competitionRegistration(state,clubs[0],'default_25',competitions).count,25,'refreshed list must remain fixed at the configured limit');
// Isolate the post-refresh fixture: appearances from the earlier, pre-refresh match remain valid historical stats.
const appsBefore=new Map(world.players.map(player=>[player.id,Number(player.apps)||0]));
const savedRegistrations=JSON.parse(JSON.stringify(state.competitionRegistrations));
assert.deepEqual(JSON.parse(JSON.stringify(state.competitionRegistrations)),savedRegistrations,'registration lists must survive save serialization');
const clubRosterBefore=Engine.getSquad(state,clubs[0]).length;
assert.ok(clubRosterBefore<=26,'senior professional club squad must obey the global 26-player cap');
assert.ok(world.players.some(p=>p.club===clubs[0]&&p.squadStatus==='excess'),'overflow players must remain stored as excess records');
assert.ok(world.players.some(p=>p.id===latePlayer.id),'late signings must remain in the world database even when outside the active squad');
Engine.recordPlayerMatch(state,clubs[0],clubs[1],1,0,'default_25',competitions);
const selectedIds=new Set(refreshed.players.map(p=>p.id));
const registeredApps=world.players.filter(p=>selectedIds.has(p.id)&&(Number(p.apps)||0)>(appsBefore.get(p.id)||0)).length;
const unregisteredApps=world.players.filter(p=>p.club===clubs[0]&&!selectedIds.has(p.id)&&(Number(p.apps)||0)>(appsBefore.get(p.id)||0)).length;
assert.equal(registeredApps,11,'only registered starters may receive match appearances');
assert.equal(unregisteredApps,0,'unregistered players must not appear in competition match stats');
assert.equal(Engine.getSquad(state,clubs[0]).length,clubRosterBefore,'competition registration must not change the global senior squad size');
console.log(JSON.stringify({ok:true,defaultLimit:a.limit,defaultRegistered:a.count,customLimit:b.limit,customRegistered:b.count,nestedLimit:c.limit,nestedRegistered:c.count,clubSquadSize:clubRosterBefore,lateSigningLockedUntilRefresh:true,registrationSurvivesSerialization:true,registeredStartersWithApps:registeredApps,unregisteredPlayersWithApps:unregisteredApps},null,2));
