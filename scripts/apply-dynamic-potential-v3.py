#!/usr/bin/env python3
"""Upgrade the V16 living-world engine to a save-safe Dynamic Potential V3.

Existing player potentials are never recalculated. New players are assigned once
using a deterministic per-career/player seed, and assignment state is stored in
the compact player flags and world metadata.
"""
from pathlib import Path
import sys

project = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
engine = project / "living-world-engine.js"
if not engine.is_file():
    raise SystemExit(f"V3: engine file not found: {engine}")
s = engine.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    if new in s:
        return
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"V3: expected one anchor for {label}, found {count}")
    s = s.replace(old, new, 1)

# The V16 base engine assigns potential directly inside player generation.
# Preserve those formulas. Add one deterministic V3 assignment gate only for
# players whose potential has not yet been assigned.
if "function applyDynamicPotential(world)" not in s:
    rng_anchor = "  function rng(seed) { let x = hash(seed) || 0x9e3779b9; return function () { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; return (x >>> 0) / 4294967296; }; }\n"
    seed_code = """  let careerSeedCounter = 0;
  function createCareerSeed(state) {
    const supplied = String(state && (state.careerSeed || (state.career && state.career.seed)) || '').trim();
    if (supplied) return 'FUTVERSE-' + hash('career:' + supplied).toString(36) + '-' + hash('career:' + supplied + ':v3').toString(36);
    const randomSource = root.crypto;
    if (randomSource && typeof randomSource.getRandomValues === 'function') {
      try {
        const values = new Uint32Array(4);
        randomSource.getRandomValues(values);
        return 'FUTVERSE-' + Array.from(values, value => value.toString(36)).join('-');
      } catch (_) {}
    }
    const entropy = String(Date.now()) + '|' + String(++careerSeedCounter) + '|' + String(Number(state && state.season)||2027) + '|' + String(Object.keys(state && state.profiles || {}).length);
    return 'FUTVERSE-' + hash(entropy).toString(36) + '-' + hash(entropy + ':secondary').toString(36);
  }
  function applyDynamicPotential(world) {
    if (!world || !Array.isArray(world.players)) return 0;
    if (Number(world.potentialVersion) !== 3) {
      for (const player of world.players) {
        if (player && Number.isFinite(Number(player.potential))) player.dynamicPotentialAssigned = true;
      }
      world.potentialVersion = 3;
      return 0;
    }
    let changed = 0;
    for (const player of world.players) {
      if (!player || player.dynamicPotentialAssigned === true) continue;
      const overall = clamp(Number(player.overall)||40,20,99);
      const random = rng('dynamic-potential-v3|' + world.seed + '|' + player.id);
      const tier = random();
      let ceiling;
      if (tier < .42) ceiling = 55 + Math.floor(random()*18);
      else if (tier < .74) ceiling = 73 + Math.floor(random()*10);
      else if (tier < .91) ceiling = 83 + Math.floor(random()*8);
      else if (tier < .98) ceiling = 91 + Math.floor(random()*6);
      else ceiling = 97 + Math.floor(random()*3);
      const deterministicGrowth = 1 + (hash('dynamic-potential-v3|' + world.seed + '|' + player.id + '|growth') % 7);
      player.potential = clamp(Math.max(overall + deterministicGrowth,ceiling),overall,99);
      player.dynamicPotentialAssigned = true;
      changed++;
    }
    return changed;
  }
"""
    once(rng_anchor, rng_anchor + seed_code, "career seed and V3 assignment functions")

    once(
        "  function makeManager(club, season, sequence) {",
        "  function makeManager(club, season, sequence, careerSeed) {",
        "manager function signature"
    )
    once(
        "    const random = rng(`manager|${club}|${season}|${sequence}`);",
        "    const random = rng('manager|' + (careerSeed || 'FUTVERSE-MANAGER') + '|' + club + '|' + season + '|' + sequence);",
        "manager deterministic career seed"
    )
    once(
        "    return { id:`m${hash(`${club}|${season}|${sequence}`).toString(36)}`,",
        "    return { id:'m' + hash('manager-id|' + (careerSeed || 'FUTVERSE-MANAGER') + '|' + club + '|' + season + '|' + sequence).toString(36),",
        "career-specific manager ID"
    )
    once(
        "world.managers[club] = makeManager(club, season, 0);",
        "world.managers[club] = makeManager(club, season, 0, world.seed);",
        "initial manager career seed"
    )
    once(
        "if (!manager) manager = world.managers[club] = makeManager(club,season,0);",
        "if (!manager) manager = world.managers[club] = makeManager(club,season,0,world.seed);",
        "missing manager career seed"
    )
    once(
        "const replacement = makeManager(club,season,previous.changes+1);",
        "const replacement = makeManager(club,season,previous.changes+1,world.seed);",
        "replacement manager career seed"
    )

    once(
        "      apps:0, goals:0, assists:0, generated:true",
        "      apps:0, goals:0, assists:0, generated:true, dynamicPotentialAssigned:true",
        "initial squad potential marker"
    )
    once(
        "const player={id,name:`${first} ${last}`,club,birthSeason:season,age:birthAge,ageAtBirth:birthAge,position:pick(POSITIONS,r),nationality:countryForRegion(region),overall,potential,value:Math.round(Math.pow(overall,2)*.00042*100)/100,contractYears:2+Math.floor(r()*4),status:'academy',createdSeason:season,apps:0,goals:0,assists:0,generated:true};",
        "const player={id,name:`${first} ${last}`,club,birthSeason:season,age:birthAge,ageAtBirth:birthAge,position:pick(POSITIONS,r),nationality:countryForRegion(region),overall,potential,value:Math.round(Math.pow(overall,2)*.00042*100)/100,contractYears:2+Math.floor(r()*4),status:'academy',createdSeason:season,apps:0,goals:0,assists:0,generated:true,dynamicPotentialAssigned:true};",
        "youth potential marker"
    )
    once(
        "world = state.livingWorld = { version:VERSION, seed:'FUTVERSE-LIVING-WORLD-V1', initializedSeason:",
        "world = state.livingWorld = { version:VERSION, seed:createCareerSeed(state), potentialVersion:3, initializedSeason:",
        "new world seed and potential version"
    )

    ensure_anchor = "    world.players = Array.isArray(world.players) ? world.players.filter(player => player && !isPlaceholderClub(player.club)) : [];\n"
    ensure_patch = """    world.players = Array.isArray(world.players) ? world.players.filter(player => player && !isPlaceholderClub(player.club)) : [];
    const storedPotentialVersion = Number(world.potentialVersion)||0;
    if (storedPotentialVersion < 3) {
      // Existing players keep their exact stored potential, including saves without a version field.
      for (const player of world.players) {
        if (player && Number.isFinite(Number(player.potential))) player.dynamicPotentialAssigned = true;
      }
      if (!world.seed || world.seed === 'FUTVERSE-LIVING-WORLD-V1') world.seed = createCareerSeed(state);
      world.potentialVersion = 3;
    }
"""
    once(ensure_anchor, ensure_patch, "legacy save potential preservation")

    once(
        "    ensureSquads(world,state,competitions,season);\n    return world;",
        "    ensureSquads(world,state,competitions,season);\n    applyDynamicPotential(world);\n    return world;",
        "new and replenished squad assignment"
    )

    once(
        "    const replenished=ensureSquads(world,state,competitions,season+1);\n    squadCache.clear();",
        "    const replenished=ensureSquads(world,state,competitions,season+1);\n    applyDynamicPotential(world);\n    squadCache.clear();",
        "season-end replenishment assignment"
    )

    # Compact player record has one unused flag bit available (32).
    once(
        "const prefix=String(p.id||'p').startsWith('s')?2:1,status=STATUS_CODES[p.status]||0,generated=p.generated===false?0:16;",
        "const prefix=String(p.id||'p').startsWith('s')?2:1,status=STATUS_CODES[p.status]||0,generated=p.generated===false?0:16,potentialAssigned=p.dynamicPotentialAssigned===true?32:0;",
        "encode V3 assignment marker"
    )
    once(
        "view.setUint8(o+4,prefix|(status<<2)|generated);",
        "view.setUint8(o+4,prefix|(status<<2)|generated|potentialAssigned);",
        "persist V3 assignment flag"
    )
    once(
        "assists:view.getUint16(o+23,true),generated:(flags&16)!==0};",
        "assists:view.getUint16(o+23,true),generated:(flags&16)!==0,dynamicPotentialAssigned:(flags&32)!==0};",
        "restore V3 assignment flag"
    )
    once(
        "version:world.version, storageFormat:3, seed:world.seed, matchSequence:world.matchSequence||0, initializedSeason:",
        "version:world.version, storageFormat:3, seed:world.seed, potentialVersion:Number(world.potentialVersion)||3, matchSequence:world.matchSequence||0, initializedSeason:",
        "persist V3 world version"
    )
    once(
        "version:saved.version, matchSequence:saved.matchSequence||0, seed:saved.seed, initializedSeason:",
        "version:saved.version, potentialVersion:Number(saved.potentialVersion)||0, matchSequence:saved.matchSequence||0, seed:saved.seed, initializedSeason:",
        "hydrate V3 world version"
    )
else:
    # Compatibility path for a newer engine which already has a global V2/V3 function.
    # Do not blindly rewrite a version that is already V3.
    if "dynamic-potential-v3|" not in s:
        raise SystemExit("V3: newer engine has a non-V3 potential function; add a reviewed adapter instead of replacing it blindly.")

engine.write_text(s, encoding="utf-8")

# Invalidate the PWA cache when the engine implementation changes.
worker = project / "pwa" / "service-worker.js"
if worker.is_file():
    w = worker.read_text(encoding="utf-8")
    import re
    w = re.sub(r"futverse-pwa-v([0-9]+)", lambda match: "futverse-pwa-v" + str(int(match.group(1)) + 1), w, count=1)
    worker.write_text(w, encoding="utf-8")

print("Dynamic Potential V3 applied: legacy potentials preserved; new players assigned once; save marker persisted.")
