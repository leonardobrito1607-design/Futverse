const assert=require('node:assert/strict');
const Engine=require('../living-world-engine.js');

const clubs=['Aurora FC','Atlântico FC'];
const competitions=[
 {id:'default_25',name:'Liga padrão',teams:clubs},
 {id:'cbf_50',name:'Campeonato Brasileiro Série A 2027',teams:clubs,registrationLimit:50,registrationLists:[{id:'A',maximum:30},{id:'B',maximum:20,minimumBirthYear:2004}]}
];
const state={season:2027,profiles:{},standings:{},livingWorld:null};
for(const club of clubs)state.profiles[club]={strength:70,finance:70,management:65,infrastructure:60,academy:65,cash:80,debt:5,crisisLevel:0};
for(const comp of competitions)state.standings[comp.id]=comp.teams.map(name=>({name,p:0,pts:0,gf:0,ga:0}));
const world=Engine.ensure(state,competitions);
const makePlayer=(id,club,ageAtBirth,overall,extra={})=>({id,name:id,club,birthSeason:2027,ageAtBirth,age:ageAtBirth,position:'ATA',nationality:'Brasil',overall,potential:95,value:20,contractYears:3,status:'professional',generated:true,apps:0,goals:0,...extra});
const eligibleU23=makePlayer('generated-born-2004',clubs[0],23,99.9);
const ineligibleOlder=makePlayer('generated-born-2003',clubs[0],24,99.8);
world.players.push(eligibleU23,ineligibleOlder);
for(let i=0;i<20;i++)world.players.push(makePlayer(`registration-depth-${i}`,clubs[0],27,65+(i%10),{birthYear:2000}));
Engine.ensure(state,competitions);
const cbf=Engine.competitionRegistration(state,clubs[0],'cbf_50',competitions);
const listBIds=new Set(cbf.players.filter(p=>cbf.listAssignments[String(p.id)]==='B').map(p=>p.id));
assert.ok(listBIds.has(eligibleU23.id),'generated player born in 2004 must qualify for List B');
assert.ok(!listBIds.has(ineligibleOlder.id),'generated player born in 2003 must not qualify for List B');
const birthYear=p=>p.birthYear!=null?Number(p.birthYear):p.yearOfBirth!=null?Number(p.yearOfBirth):(p.dateOfBirth||p.birthDate||p.dob)?Number(String(p.dateOfBirth||p.birthDate||p.dob).slice(0,4)):p.birthSeason!=null&&p.ageAtBirth!=null?Number(p.birthSeason)-Number(p.ageAtBirth):2027-Number(p.age);
for(const p of cbf.players.filter(x=>cbf.listAssignments[String(x.id)]==='B'))assert.ok(birthYear(p)>=2004,`List B contains ineligible player ${p.id}`);
const original=Engine.competitionRegistration(state,clubs[0],'default_25',competitions);
assert.equal(original.count,25);\nassert.ok(cbf.count<=26,'competition registrations cannot exceed the 26-player club squad ceiling');
const departing=original.players[0];
const lateArrival=makePlayer('late-arrival-next-season',clubs[0],20,99.95,{birthYear:2007});
world.players.push(lateArrival);
departing.club=clubs[1];
Engine.ensure(state,competitions);
const frozen=Engine.competitionRegistration(state,clubs[0],'default_25',competitions);
assert.ok(!frozen.players.some(p=>p.id===departing.id),'departed player must no longer be fielded for old club');
assert.ok(!frozen.players.some(p=>p.id===lateArrival.id),'late arrival must not enter the locked list automatically');
assert.equal(frozen.count,24,'a closed registration must not silently fill a vacancy');
state.season=2028;
const next=Engine.competitionRegistration(state,clubs[0],'default_25',competitions);
assert.ok(next.players.some(p=>p.id===lateArrival.id),'next season must register incoming player');
assert.ok(!next.players.some(p=>p.id===departing.id),'next season must remove transferred player from former club');
assert.equal(next.count,25);
console.log('PASS: CBF List B birth-year eligibility and season-locked transfer registration.');
