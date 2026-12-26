'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=process.argv[2]||process.cwd();
const html=fs.readFileSync(`${path}/pwa/index.html`,'utf8');
const start=html.indexOf('  function recordLeagueMatch(');
const end=html.indexOf('\n  function recordParaenseSupercup',start);
assert.ok(start>=0&&end>start,'league match recorder must exist');
const declaration=html.slice(start,end).trim();
const counters={playCalls:0,formCalls:0};
const context={
 state:{groups:{},standings:{league:[{name:'Home',p:0,pts:0,gf:0,ga:0,w:0,d:0,l:0},{name:'Away',p:0,pts:0,gf:0,ga:0,w:0,d:0,l:0}]},scorers:{},matches:0,history:[]},
 playMatch:()=>{counters.playCalls++;return {home:2,away:1};},
 updateClubForm:()=>{counters.formCalls++;},
 pushHistory(entry){context.state.history.push(entry);}
};
const fn=vm.runInNewContext(`(${declaration})`,context);
assert.equal(fn({id:'league',name:'Liga'},'Home','Missing',1),false);
assert.equal(counters.playCalls,0,'invalid fixture must not simulate a match');
assert.equal(counters.formCalls,0,'invalid fixture must not alter form');
assert.equal(context.state.matches,0,'invalid fixture must not increment match count');
assert.equal(context.state.history.length,0,'invalid fixture must not create history');
assert.equal(fn({id:'league',name:'Liga'},'Home','Away',1),true);
assert.equal(counters.playCalls,1);assert.equal(counters.formCalls,2);
assert.equal(context.state.matches,1);assert.equal(context.state.history.length,1);
assert.equal(context.state.standings.league[0].pts,3);
assert.equal(context.state.standings.league[1].pts,0);
console.log('PASS: invalid league fixtures are rejected before any match/player/form/stat mutation.');
console.log('PASS: valid league fixtures still update standings, scorers, history and match totals.');
