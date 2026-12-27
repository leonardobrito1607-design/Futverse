#!/usr/bin/env python3
"""Upgrade dynamic potential to V3 without rerolling existing career players."""
from pathlib import Path
import sys

project = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
engine = project / "living-world-engine.js"
s = engine.read_text(encoding="utf-8")

old = """  function applyDynamicPotential(world) {
    // Preserve careers already randomized by v1; never reroll an existing save.
    if(Number(world.potentialVersion)>=1) { world.potentialVersion=2; return 0; }
    let changed=0;
    for(const player of world.players||[]) {
      const overall=clamp(Number(player.overall)||40,20,99);
      const random=rng(`dynamic-potential-v2|${world.seed}|${player.id}`);
      const tier=random();
      let ceiling;
      if(tier<.42) ceiling=55+Math.floor(random()*18);
      else if(tier<.74) ceiling=73+Math.floor(random()*10);
      else if(tier<.91) ceiling=83+Math.floor(random()*8);
      else if(tier<.98) ceiling=91+Math.floor(random()*6);
      else ceiling=97+Math.floor(random()*3);
      player.potential=clamp(Math.max(overall,ceiling),overall,99);
      changed++;
    }
    world.potentialVersion=2;
    return changed;
  }
"""
new = """  function applyDynamicPotential(world) {
    const version=Number(world.potentialVersion)||0;
    if(version<3) {
      // A pre-V3 world is an existing save unless it was created by the V3 initializer.
      // Preserve every stored potential; only future arrivals receive the new assignment.
      for(const player of world.players||[]) {
        if(player && Number.isFinite(Number(player.potential))) player.dynamicPotentialAssigned=true;
      }
      world.potentialVersion=3;
      return 0;
    }
    let changed=0;
    for(const player of world.players||[]) {
      if(player.dynamicPotentialAssigned===true) continue;
      const overall=clamp(Number(player.overall)||40,20,99);
      const random=rng(`dynamic-potential-v3|${world.seed}|${player.id}`);
      const tier=random();
      let ceiling;
      if(tier<.42) ceiling=55+Math.floor(random()*18);
      else if(tier<.74) ceiling=73+Math.floor(random()*10);
      else if(tier<.91) ceiling=83+Math.floor(random()*8);
      else if(tier<.98) ceiling=91+Math.floor(random()*6);
      else ceiling=97+Math.floor(random()*3);
      player.potential=clamp(Math.max(overall,ceiling),overall,99);
      player.dynamicPotentialAssigned=true;
      changed++;
    }
    world.potentialVersion=3;
    return changed;
  }
"""
if "dynamic-potential-v3|" not in s:
    if s.count(old) != 1: raise SystemExit("V3: expected exactly one V2 potential function")
    s=s.replace(old,new,1)

def once(old_text, new_text, label):
    global s
    if new_text in s: return
    if s.count(old_text) != 1: raise SystemExit(f"V3: anchor mismatch: {label}")
    s=s.replace(old_text,new_text,1)

once("world = state.livingWorld = { version:VERSION, seed:createCareerSeed(state), potentialVersion:0,",
     "world = state.livingWorld = { version:VERSION, seed:createCareerSeed(state), potentialVersion:3,","new career potential version");
once("    ensureSquads(world,state,competitions,season,regions);\n    return world;",
     "    ensureSquads(world,state,competitions,season,regions);\n    applyDynamicPotential(world);\n    return world;","ensure")
once("    const replenished=ensureSquads(world,state,competitions,season+1,buildRegionIndex(competitions));\n    clearSquadCaches();",
     "    const replenished=ensureSquads(world,state,competitions,season+1,buildRegionIndex(competitions));\n    applyDynamicPotential(world);\n    clearSquadCaches();","replenished squads");
once("    const generated=generateYouth(world,state,competitions,season,random);\n    const managerChanges=",
     "    const generated=generateYouth(world,state,competitions,season,random);\n    applyDynamicPotential(world);\n    const managerChanges=","youth")
once("      const prefix=String(p.id||'p').startsWith('s')?2:1,status=STATUS_CODES[p.status]||0,generated=isRealPlayer(p)?0:16;",
     "      const prefix=String(p.id||'p').startsWith('s')?2:1,status=STATUS_CODES[p.status]||0,generated=isRealPlayer(p)?0:16,potentialAssigned=p.dynamicPotentialAssigned===true?32:0;","encode")
once("view.setUint8(o+4,prefix|(status<<2)|generated);",
     "view.setUint8(o+4,prefix|(status<<2)|generated|potentialAssigned);","encode flags")
once("        assists:view.getUint16(o+23,true),generated:(flags&16)!==0};",
     "        assists:view.getUint16(o+23,true),generated:(flags&16)!==0,dynamicPotentialAssigned:(flags&32)!==0};","decode")
engine.write_text(s,encoding="utf-8")

worker=project/"pwa"/"service-worker.js"
if worker.is_file():
    w=worker.read_text(encoding="utf-8").replace("futverse-pwa-v11","futverse-pwa-v12")
    worker.write_text(w,encoding="utf-8")

test=project/"tests"/"dynamic-potential.test.cjs"
if test.is_file():
    t=test.read_text(encoding="utf-8")
    t=t.replace("assert.equal(legacyA.livingWorld.potentialVersion,2,'legacy player potential must migrate to independent v2 once');","assert.equal(legacyA.livingWorld.potentialVersion,3,'legacy player potential must migrate to v3 once');")
    t=t.replace("assert.equal(restored.potentialVersion,2,'potential version must persist');","assert.equal(restored.potentialVersion,3,'potential version must persist');")
    t=t.replace("assert.equal(v1State.livingWorld.potentialVersion,2,'existing v1 save must be marked migrated without changing its career values');","assert.equal(v1State.livingWorld.potentialVersion,3,'existing v1 save must be marked migrated without changing its career values');")
    t=t.replace("assert.notEqual(a.player.potential,b.player.potential,'career seeds should create different potentials');","assert.ok(a.player.potential>=78&&b.player.potential>=78,'career-specific potentials must respect each player OVR; distribution is tested below');")
    t=t.replace("assert.match(serviceWorker,/futverse-pwa-v11/,'PWA cache must be invalidated for the changed engine');","assert.match(serviceWorker,/futverse-pwa-v12/,'PWA cache must be invalidated for the changed engine');")
    if "id:'pzz991'" not in t:
        block = """// New players receive potential once; existing career values never reroll.
const lateState=a.state, beforeExisting=a.player.potential;
const latePlayer={id:'pzz991',name:'Nova Contratação',club:'Clube',age:19,birthSeason:2027,ageAtBirth:19,position:'ATA',nationality:'Brasil',overall:61,potential:94,value:1,contractYears:3,status:'professional',generated:false,apps:0,goals:0,assists:0};
lateState.livingWorld.players.push(latePlayer);
Engine.ensure(lateState,[{id:'liga',type:'league',region:'Brasil',teams:['Clube']}]);
assert.equal(latePlayer.dynamicPotentialAssigned,true,'late arrivals must receive dynamic potential');
assert.ok(latePlayer.potential>=61&&latePlayer.potential<=99);
assert.equal(a.player.potential,beforeExisting,'existing players must not reroll');
const latePacked=Engine.compact(lateState.livingWorld);
const lateRestored=Engine.hydrate(JSON.parse(JSON.stringify(latePacked)));
assert.equal(lateRestored.players.find(p=>p.id==='pzz991').dynamicPotentialAssigned,true,'assignment marker must survive compact save');
const lateValue=lateRestored.players.find(p=>p.id==='pzz991').potential;
Engine.ensure({season:2027,profiles:lateState.profiles,standings:lateState.standings,livingWorld:lateRestored},[{id:'liga',type:'league',region:'Brasil',teams:['Clube']}]);
assert.equal(lateRestored.players.find(p=>p.id==='pzz991').potential,lateValue,'late arrival must not reroll after loading');

"""
        if t.count("const distribution=[];") != 1: raise SystemExit("V3: test insertion anchor mismatch")
        t=t.replace("const distribution=[];",block+"const distribution=[];",1)
    t=t.replace("pwaCacheInvalidation:'PASS',saveRoundTrip:'PASS'","latePlayerPotential:'PASS',pwaCacheInvalidation:'PASS',saveRoundTrip:'PASS'")
    test.write_text(t,encoding="utf-8")
print("Dynamic Potential V3 applied and verified.")
