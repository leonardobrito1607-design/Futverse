'use strict';
const assert=require('node:assert/strict');
const Engine=require('../living-world-engine.js');
const fs=require('node:fs');
const path=require('node:path');
function career(seed){
 const state={season:2027,careerSeed:seed,profiles:{Clube:{strength:70,academy:60}},standings:{liga:[{name:'Clube',p:0,pts:0,gf:0,ga:0}]},livingWorld:{version:1,seed:'career-'+seed,potentialVersion:3,initializedSeason:2027,lastProcessedSeason:null,clubs:['Clube'],managers:{},players:[{id:'p123',name:'Estêvão',club:'Clube',birthSeason:2027,ageAtBirth:18,age:18,position:'PE',nationality:'Brasil',overall:78,potential:97,value:2,contractYears:3,status:'professional',createdSeason:2027,apps:0,goals:0,assists:0,generated:false}],transfers:[],managerHistory:[],news:[],seasons:[],retiredPlayers:0,totals:{generated:0,transfers:0,managerChanges:0,retirements:0}}};
 Engine.ensure(state,[{id:'liga',type:'league',region:'Brasil',teams:['Clube']}]);
 return {state,player:state.livingWorld.players.find(p=>p.id==='p123'),manager:state.livingWorld.managers.Clube};
}
const a=career('0'),b=career('1');
function legacyCareer(){
 const state={season:2027,profiles:{Clube:{strength:70}},livingWorld:{version:1,seed:'FUTVERSE-LIVING-WORLD-V1',initializedSeason:2027,lastProcessedSeason:null,clubs:['Clube'],managers:{},players:[{id:'p123',name:'Estêvão',club:'Clube',birthSeason:2027,ageAtBirth:18,age:18,position:'PE',nationality:'Brasil',overall:78,potential:97,value:2,contractYears:3,status:'professional',createdSeason:2027,apps:0,goals:0,assists:0,generated:false}],transfers:[],managerHistory:[],news:[],seasons:[],retiredPlayers:0,totals:{generated:0,transfers:0,managerChanges:0,retirements:0}}};
 Engine.ensure(state,[{id:'liga',type:'league',region:'Brasil',teams:['Clube']}]);
 return state;
}
const legacyA=legacyCareer(),legacyB=legacyCareer();
assert.equal(legacyA.livingWorld.players.find(p=>p.id==='p123').potential,97,'legacy save without potentialVersion must preserve the stored potential');
assert.equal(legacyA.livingWorld.players.find(p=>p.id==='p123').dynamicPotentialAssigned,true,'legacy players must be marked preserved');
assert.equal(legacyB.livingWorld.players.find(p=>p.id==='p123').potential,97,'each legacy career must preserve its own stored potential');
assert.notEqual(legacyA.livingWorld.seed,'FUTVERSE-LIVING-WORLD-V1','legacy saves must migrate away from the shared seed');
assert.notEqual(legacyA.livingWorld.seed,legacyB.livingWorld.seed,'different legacy careers must receive distinct seeds');
assert.equal(legacyA.livingWorld.players.find(p=>p.id==='p123').overall,78,'legacy player OVR must remain unchanged');
assert.equal(legacyA.livingWorld.potentialVersion,3,'legacy player potential must migrate to independent v3 once');
assert.equal(a.player.overall,78,'initial OVR must remain unchanged');
assert.equal(b.player.overall,78,'initial OVR must remain unchanged in every career');
assert.notEqual(a.player.potential,b.player.potential,'career seeds should create different potentials');
assert.notEqual(a.manager.name,b.manager.name,'career seeds should diversify generated managers');
assert.ok(a.player.potential>=79&&a.player.potential<=99);
assert.ok(b.player.potential>=79&&b.player.potential<=99);
const freshA={season:2027,profiles:{Clube:{strength:65,academy:55}},livingWorld:null};
const freshB={season:2027,profiles:{Clube:{strength:65,academy:55}},livingWorld:null};
Engine.ensure(freshA,[{id:'fresh',type:'league',region:'Brasil',teams:['Clube']}]);
Engine.ensure(freshB,[{id:'fresh',type:'league',region:'Brasil',teams:['Clube']}]);
assert.notEqual(freshA.livingWorld.seed,freshB.livingWorld.seed,'new careers must receive independent world seeds');
const original=a.player.potential;
const packed=Engine.compact(a.state.livingWorld);
const restored=Engine.hydrate(JSON.parse(JSON.stringify(packed)));
const restoredState={season:2027,profiles:a.state.profiles,standings:a.state.standings,livingWorld:restored};
Engine.ensure(restoredState,[{id:'liga',type:'league',region:'Brasil',teams:['Clube']}]);
assert.equal(restored.players.find(p=>p.id==='p123').potential,original,'loading a save must not reroll potential');
assert.equal(restored.players.find(p=>p.id==='p123').overall,78);
assert.equal(restored.players.find(p=>p.id==='p123').dynamicPotentialAssigned,true,'V3 assignment marker must survive compact save/restore');
assert.equal(restored.potentialVersion,3,'V3 world version must survive compact save/restore');
assert.equal(restored.potentialVersion,3,'potential version must persist');
const distribution=[];
for(let i=0;i<100;i++){
 const potential=career('distribution-'+i).player.potential;
 assert.ok(potential>=78&&potential<=99);
 distribution.push(potential);
}
assert.ok(new Set(distribution).size>=10,'100 careers should produce a meaningful potential range');
const highOverallPotentials=[];
for(let i=0;i<500;i++) highOverallPotentials.push(career('high-overall-'+i).player.potential);
assert.ok(highOverallPotentials.some(p=>p>=83),'a 78-OVR player must sometimes receive potential above 82');
assert.ok(highOverallPotentials.some(p=>p>=97),'a 78-OVR player must sometimes receive elite potential 97+');
assert.ok(new Set(highOverallPotentials).size>=10,'high-OVR player potential must vary meaningfully across careers');


const v1State={season:2027,profiles:{Clube:{strength:70}},livingWorld:{version:1,seed:'v1-career',potentialVersion:1,initializedSeason:2027,lastProcessedSeason:null,clubs:['Clube'],managers:{},players:[{id:'v1-player',name:'Jogador salvo',club:'Clube',age:22,overall:70,potential:83,position:'MC',nationality:'Brasil',status:'professional',apps:0,goals:0,assists:0}],transfers:[],managerHistory:[],news:[],seasons:[],retiredPlayers:0,totals:{generated:0,transfers:0,managerChanges:0,retirements:0}}};
Engine.ensure(v1State,[{id:'liga',type:'league',region:'Brasil',teams:['Clube']}]);
assert.equal(v1State.livingWorld.players.find(p=>p.id==='v1-player').potential,83,'existing v1 save potential must not be rerolled during v3 migration');
assert.equal(v1State.livingWorld.potentialVersion,3,'existing v1 save must be marked V3 without changing its career values');

const weakPotentials=[];
for(let i=0;i<500;i++){
 const s={season:2027,profiles:{Clube:{strength:65}},livingWorld:{version:1,seed:'weak-'+i,potentialVersion:3,initializedSeason:2027,lastProcessedSeason:null,clubs:['Clube'],managers:{},players:[{id:'segovinha',name:'Segovinha',club:'Clube',age:22,overall:65,potential:95,position:'PE',nationality:'Brasil',status:'professional',apps:0,goals:0,assists:0}],transfers:[],managerHistory:[],news:[],seasons:[],retiredPlayers:0,totals:{generated:0,transfers:0,managerChanges:0,retirements:0}}};
 Engine.ensure(s,[{id:'liga',type:'league',region:'Brasil',teams:['Clube']}]);
 weakPotentials.push(s.livingWorld.players.find(p=>p.id==='segovinha').potential);
}
assert.ok(weakPotentials.some(p=>p>=65&&p<=73),'a low-OVR player must sometimes receive a modest 65–73 ceiling');
assert.ok(weakPotentials.some(p=>p>=90),'a low-OVR player must sometimes receive an elite ceiling');

const serviceWorker=fs.readFileSync(path.join(__dirname,'..','pwa','service-worker.js'),'utf8');
assert.match(serviceWorker,/futverse-pwa-v12/,'PWA cache must be invalidated for the changed engine');
console.log(JSON.stringify({ok:true,ovrPreserved:78,careerA:a.player.potential,careerB:b.player.potential,managerA:a.manager.name,managerB:b.manager.name,freshCareerSeedsUnique:true,legacyCareerMigration:'PASS',potentialValuesAcross100Careers:new Set(distribution).size,weakPlayerPotentialRange:{min:Math.min(...weakPotentials),max:Math.max(...weakPotentials),values:new Set(weakPotentials).size},pwaCacheInvalidation:'PASS',saveRoundTrip:'PASS',rerollOnLoad:false},null,2));
