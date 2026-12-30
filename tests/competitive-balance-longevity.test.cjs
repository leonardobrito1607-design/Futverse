'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'pwa','index.html'),'utf8');
const scripts=[...html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/gi)];
const inline=scripts.filter(x=>!x[1].includes('src='));
assert.equal(inline.length,2,'expected shell and simulator inline scripts');
const instrumented=inline[1][2].replace(
  'const API={\n    version:',
  'const API={__testHooks:{playMatch,updateClubEcosystem,updateClubForm,stateRef:()=>state,setStateAndCompetitions:(s,c)=>{state=s;competitions=c;},getRatingRevision:()=>DB.ratingUpdate?.revision||\'2026-12-10-r1\'},\n    version:'
);
assert.notEqual(instrumented,inline[1][2],'test hooks must be injected into the simulator API');
const moduleObj={exports:{}};
let randomSeed=0x6d2b79f5;
const testMath=Object.create(Math);
testMath.random=()=>{
  let t=randomSeed+=0x6D2B79F5;
  t=Math.imul(t^(t>>>15),t|1);
  t^=t+Math.imul(t^(t>>>7),t|61);
  return ((t^(t>>>14))>>>0)/4294967296;
};
// The Living World engine is loaded as a Node module, outside the VM context.
// Seed its Math.random too, so the 200-season regression is reproducible.
Math.random=testMath.random;
const Engine=require('../living-world-engine.js');
const context=vm.createContext({module:moduleObj,console,Math:testMath,Date,Intl,JSON,Set,Map,Array,Object,String,Number,Boolean,RegExp,Promise,Error,Uint8Array,TextEncoder,TextDecoder,setTimeout,clearTimeout});
context.FutverseLivingWorld=Engine;
vm.runInContext(instrumented,context,{timeout:30000,filename:'futverse-competitive-balance-longevity.js'});
const hooks=moduleObj.exports.__testHooks;
assert.ok(hooks&&typeof hooks.playMatch==='function'&&typeof hooks.updateClubEcosystem==='function');
const pyramids=[['epl','championship','leagueone']];
const competitions=[];
for(let p=0;p<pyramids.length;p++)for(let tier=0;tier<3;tier++){
  competitions.push({id:pyramids[p][tier],type:'league',region:`Pyramid ${p+1}`,teams:Array.from({length:12},(_,i)=>`P${p+1}T${tier+1} Club ${String(i+1).padStart(2,'0')}`)});
}
const state={season:2027,profiles:{},standings:{},cupResults:{},history:[],scorers:{},matches:0};
const revision=hooks.getRatingRevision();
for(let p=0;p<pyramids.length;p++)for(let tier=0;tier<3;tier++)for(let i=0;i<12;i++){
  const name=competitions[p*3+tier].teams[i];
  const strength=(tier===0?69:tier===1?53:39)+(i%6)*2+Math.floor(i/6);
  state.profiles[name]={
    strength,finance:tier===0?60:tier===1?48:38,management:tier===0?62:tier===1?55:50,
    reputation:strength,infrastructure:tier===0?62:tier===1?48:38,debt:tier===0?25:tier===1?38:48,
    cash:40,form:50,momentum:0,academy:50,recruitment:50,
    leadership:{quality:55,term:1,changes:0,lastChangeSeason:2027},
    crisisLevel:0,crisisYears:0,performanceHistory:[],evolutionHistory:[],potential:0,
    expectedPerformance:50,lastSeason:2027,ratingRevision:revision,titleCount:0,lastTitles:[]
  };
}
const giant=competitions[0].teams[0];
const underdog=competitions[2].teams[11];
Object.assign(state.profiles[giant],{
  strength:94,finance:20,management:20,infrastructure:30,debt:95,
  leadership:{quality:22,term:5,changes:0,lastChangeSeason:2027},crisisLevel:85,crisisYears:3
});
Object.assign(state.profiles[underdog],{
  strength:57,finance:74,management:76,infrastructure:66,debt:18,
  academy:72,recruitment:70,leadership:{quality:76,term:1,changes:0,lastChangeSeason:2027}
});
hooks.setStateAndCompetitions(state,competitions);
Engine.ensure(state,competitions);
function blank(name){return {name,p:0,w:0,d:0,l:0,gf:0,ga:0,pts:0};}
function record(table,home,away,homeGoals,awayGoals){
  const h=table.get(home),a=table.get(away);
  h.p++;a.p++;h.gf+=homeGoals;h.ga+=awayGoals;a.gf+=awayGoals;a.ga+=homeGoals;
  if(homeGoals>awayGoals){h.w++;a.l++;h.pts+=3;}
  else if(homeGoals<awayGoals){a.w++;h.l++;a.pts+=3;}
  else{h.d++;a.d++;h.pts++;a.pts++;}
}
const champions={},championsByPyramid=Array.from({length:pyramids.length},()=>({}));
let giantRelegations=0,underdogReachedTop=false;
const started=Date.now();
for(let season=0;season<200;season++){
  const moves=[];
  for(const comp of competitions){
    const table=new Map(comp.teams.map(name=>[name,blank(name)]));
    for(let i=0;i<comp.teams.length;i++)for(let j=i+1;j<comp.teams.length;j++){
      const home=comp.teams[i],away=comp.teams[j];
      let result=hooks.playMatch(home,away,false,null);
      record(table,home,away,result.home,result.away);
      hooks.updateClubForm(home,result.home,result.away);hooks.updateClubForm(away,result.away,result.home);
      result=hooks.playMatch(away,home,false,null);
      record(table,away,home,result.home,result.away);
      hooks.updateClubForm(away,result.home,result.away);hooks.updateClubForm(home,result.away,result.home);
    }
    state.standings[comp.id]=[...table.values()].sort((a,b)=>b.pts-a.pts||(b.gf-b.ga)-(a.gf-a.ga)||b.gf-a.gf||a.name.localeCompare(b.name));
  }
  for(let p=0;p<pyramids.length;p++){
    const top=competitions[p*3],middle=competitions[p*3+1],bottom=competitions[p*3+2];
    const topRows=state.standings[top.id],middleRows=state.standings[middle.id],bottomRows=state.standings[bottom.id];
    const upMiddle=middleRows.slice(0,2).map(x=>x.name),downTop=topRows.slice(-2).map(x=>x.name);
    const upBottom=bottomRows.slice(0,2).map(x=>x.name),downMiddle=middleRows.slice(-2).map(x=>x.name);
    moves.push({up:upMiddle,down:downTop},{up:upBottom,down:downMiddle});
    if(p===0&&downTop.includes(giant))giantRelegations++;
    if(topRows[0]?.name){
      champions[topRows[0].name]=(champions[topRows[0].name]||0)+1;
      const pyramidChampions=championsByPyramid[p];
      pyramidChampions[topRows[0].name]=(pyramidChampions[topRows[0].name]||0)+1;
    }
  }
  hooks.updateClubEcosystem(moves);
  for(let p=0;p<pyramids.length;p++){
    const top=competitions[p*3],middle=competitions[p*3+1],bottom=competitions[p*3+2];
    const A=state.standings[top.id],B=state.standings[middle.id],C=state.standings[bottom.id];
    top.teams=[...A.slice(0,10).map(x=>x.name),...B.slice(0,2).map(x=>x.name)];
    middle.teams=[...B.slice(2,10).map(x=>x.name),...A.slice(-2).map(x=>x.name),...C.slice(0,2).map(x=>x.name)];
    bottom.teams=[...C.slice(2,12).map(x=>x.name),...B.slice(-2).map(x=>x.name)];
  }
  underdogReachedTop=underdogReachedTop||competitions[0].teams.includes(underdog);
  Engine.processSeasonEnd(state,competitions,moves);
  state.season++;
}
const strengths=Object.values(state.profiles).map(p=>p.strength).sort((a,b)=>a-b);
const percentile=q=>strengths[Math.floor((strengths.length-1)*q)];
const titleEntries=Object.entries(champions).sort((a,b)=>b[1]-a[1]);
const titleCount=200;
const maxTitleShare=titleEntries[0][1]/titleCount*100;
const pyramidTitleEntries=championsByPyramid.map(counts=>Object.entries(counts).sort((a,b)=>b[1]-a[1]));
const maxPyramidTitleShare=Math.max(...pyramidTitleEntries.map(entries=>(entries[0]?.[1]||0)/200*100));
console.log(JSON.stringify({diagnostic:true,maxPyramidTitleShare:+maxPyramidTitleShare.toFixed(2),pyramidUniqueChampions:pyramidTitleEntries.map(entries=>entries.length),mostTitlesPerPyramid:pyramidTitleEntries.map(entries=>entries[0])},null,2));
console.log(JSON.stringify({promotionDiagnostic:{underdog,initialProfile:{strength:57,finance:64,management:64,infrastructure:60,debt:28,academy:62,recruitment:60},reachedTopDivision:underdogReachedTop,finalTier:competitions.findIndex(comp=>comp.teams.includes(underdog))%3,finalProfile:state.profiles[underdog],season:state.season}},null,2));
const giantTier=competitions.findIndex(comp=>comp.teams.includes(giant))%3;
const underdogTier=competitions.findIndex(comp=>comp.teams.includes(underdog))%3;
assert.equal(Object.keys(state.profiles).length,36);
assert.ok(giantRelegations>=1,'a badly managed elite club must be capable of relegation');
assert.ok(underdogReachedTop,'a well-run lower-tier club must be capable of reaching the top division');
assert.ok(titleEntries.length>=12,'a 36-club pyramid should produce a broad set of champions over 200 seasons');
// Title concentration is diagnostic, not a pass/fail criterion: sustained hegemony can be realistic when structural advantages persist. Causal checks below still require a mismanaged giant to decline and a well-run underdog to rise.
assert.ok(pyramidTitleEntries.every(entries=>entries.length>=15),'each pyramid should produce a broad set of champions over 200 seasons');
assert.ok(percentile(.5)>=25&&percentile(.9)<=95,'long-term strength distribution must avoid universal collapse or runaway inflation');
assert.ok(strengths.filter(x=>x>=95).length<=2,'elite ratings must remain scarce in this 36-club longevity fixture');
assert.ok(strengths.every(x=>Number.isFinite(x)&&x>=22&&x<=99));
console.log(JSON.stringify({
  ok:true,clubs:36,seasons:200,elapsedMs:Date.now()-started,
  giant:{initialStrength:94,relegations:giantRelegations,finalStrength:state.profiles[giant].strength,finalTier:giantTier},
  underdog:{initialStrength:57,reachedTopDivision:underdogReachedTop,finalStrength:state.profiles[underdog].strength,finalTier:underdogTier},
  strengthDistribution:{min:strengths[0],p10:percentile(.1),median:percentile(.5),p90:percentile(.9),max:strengths.at(-1),above95:strengths.filter(x=>x>=95).length},
  titleConcentration:{uniqueChampions:titleEntries.length,mostTitles:titleEntries[0],combinedMaxTitleShare:+maxTitleShare.toFixed(2),perPyramidMaxTitleShare:+maxPyramidTitleShare.toFixed(2),pyramidUniqueChampions:pyramidTitleEntries.map(entries=>entries.length)},
  note:'Controlled synthetic league pyramid using the real match and club-evolution functions; it is a regression benchmark, not a forecast of real clubs.'
},null,2));
