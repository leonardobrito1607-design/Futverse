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
  'const API={__testHooks:{playMatch,calculateStrengthDelta,stateRef:()=>state},\n    version:'
);
assert.notEqual(instrumented,inline[1][2],'test hooks must be injected into the simulator API');
const Engine=require('../living-world-engine.js');
const moduleObj={exports:{}};
let randomSeed=0x6d2b79f5;
const testMath=Object.create(Math);
testMath.random=()=>{
  let t=randomSeed+=0x6D2B79F5;
  t=Math.imul(t^(t>>>15),t|1);
  t^=t+Math.imul(t^(t>>>7),t|61);
  return ((t^(t>>>14))>>>0)/4294967296;
};
const context=vm.createContext({module:moduleObj,console,Math:testMath,Date,Intl,JSON,Set,Map,Array,Object,String,Number,Boolean,RegExp,Promise,Error,Uint8Array,TextEncoder,TextDecoder,setTimeout,clearTimeout});
context.FutverseLivingWorld=Engine;
vm.runInContext(instrumented,context,{timeout:30000,filename:'futverse-competitive-balance-calibration.js'});
const hooks=moduleObj.exports.__testHooks;
assert.ok(hooks&&typeof hooks.playMatch==='function'&&typeof hooks.calculateStrengthDelta==='function');
const state=hooks.stateRef();
function profile(strength){
  return {strength,finance:55,management:60,reputation:55,infrastructure:55,debt:25,form:50,momentum:0,academy:50,recruitment:50,leadership:{quality:55},crisisLevel:0};
}
const samples=[];
for(const diff of [0,10,20,30,40]){
  state.profiles.Home=profile(60+diff);
  state.profiles.Away=profile(60);
  let homeWins=0,draws=0,awayWins=0,totalGoals=0;
  const matches=20000;
  for(let i=0;i<matches;i++){
    const result=hooks.playMatch('Home','Away',false,null);
    if(result.home>result.away)homeWins++;
    else if(result.home===result.away)draws++;
    else awayWins++;
    totalGoals+=result.home+result.away;
  }
  const row={diff,homeWin:+(homeWins/matches*100).toFixed(2),draw:+(draws/matches*100).toFixed(2),awayWin:+(awayWins/matches*100).toFixed(2),avgGoals:+(totalGoals/matches).toFixed(2)};
  samples.push(row);
}
const byDiff=Object.fromEntries(samples.map(x=>[x.diff,x]));
assert.ok(byDiff[0].homeWin>=44&&byDiff[0].homeWin<=51,'balanced teams should retain a reasonable home advantage');
assert.ok(byDiff[10].awayWin>=16&&byDiff[10].awayWin<=23,'10-point underdogs must retain meaningful upset probability');
assert.ok(byDiff[30].awayWin>=6&&byDiff[30].awayWin<=10,'30-point underdogs must not become impossible winners');
assert.ok(byDiff[40].awayWin>=2&&byDiff[40].awayWin<=7,'even a 40-point gap must not create absolute match immunity');
const crisis=profile(90);
Object.assign(crisis,{finance:28,management:28,infrastructure:44,debt:90,leadership:{quality:25},crisisLevel:70});
const healthy=profile(75);
Object.assign(healthy,{finance:90,management:90,infrastructure:90,debt:10,leadership:{quality:90},crisisLevel:0});
const crisisDelta=hooks.calculateStrengthDelta(crisis,20,80,-8,false);
const healthyDelta=hooks.calculateStrengthDelta(healthy,95,60,8,false);
assert.ok(crisisDelta< -2.5,'severe sustained crisis and poor performance must reduce club strength');
assert.ok(healthyDelta>2.5,'strong management and overperformance must permit club growth');
console.log(JSON.stringify({ok:true,matchesPerStrengthGap:20000,samples,crisisDelta:+crisisDelta.toFixed(2),healthyDelta:+healthyDelta.toFixed(2),note:'Match-level calibration only; long-horizon title concentration and promotion/relegation still require a separate full-season benchmark.'},null,2));
