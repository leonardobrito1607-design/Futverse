#!/usr/bin/env python3
"""Apply career-seeded dynamic potential to the reconstructed Futverse engine."""
from pathlib import Path
import sys
project = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
engine = project / "living-world-engine.js"
if not engine.is_file():
    raise SystemExit(f"Living World engine not found: {engine}")
s = engine.read_text(encoding="utf-8")
if "function createCareerSeed(state)" not in s:
    anchor = "  function rng(seed) { let x = hash(seed) || 0x9e3779b9; return function () { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; return (x >>> 0) / 4294967296; }; }\n"
    addition = """  function createCareerSeed(state) {
    const supplied=state?.careerSeed||state?.careerId||state?.saveId||state?.id;
    if(supplied!=null && String(supplied).trim()) return `FUTVERSE-CAREER-${String(supplied)}`;
    let entropy='';
    try { const bytes=new Uint32Array(4); if(root.crypto?.getRandomValues) { root.crypto.getRandomValues(bytes); entropy=Array.from(bytes,x=>x.toString(36)).join('-'); } } catch(_) {}
    if(!entropy) entropy=`${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}-${Math.random().toString(36).slice(2)}`;
    state.careerSeed=`FUTVERSE-CAREER-${entropy}`;
    return state.careerSeed;
  }
  function applyDynamicPotential(world) {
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
    if anchor not in s: raise SystemExit("Could not locate RNG anchor")
    s = s.replace(anchor, anchor + addition, 1)
s = s.replace("function makeManager(club, season, sequence) {\n    const random = rng(`manager|${club}|${season}|${sequence}`);",
              "function makeManager(club, season, sequence, careerSeed) {\n    const random = rng(`manager|${careerSeed||'FUTVERSE-LEGACY'}|${club}|${season}|${sequence}`);")
s = s.replace("world = state.livingWorld = { version:VERSION, seed:'FUTVERSE-LIVING-WORLD-V1', initializedSeason:",
              "world = state.livingWorld = { version:VERSION, seed:createCareerSeed(state), potentialVersion:0, initializedSeason:")
if "if(!world.seed || world.seed==='FUTVERSE-LIVING-WORLD-V1') world.seed=createCareerSeed(state);" not in s:
    anchor = "    world.clubs = Array.isArray(world.clubs) ? world.clubs.filter(name => !isPlaceholderClub(name)) : [];"
    if anchor not in s: raise SystemExit("Could not locate world normalization anchor")
    s = s.replace(anchor, "    if(!world.seed || world.seed==='FUTVERSE-LIVING-WORLD-V1') world.seed=createCareerSeed(state);\n" + anchor, 1)
if "applyDynamicPotential(world);" not in s:
    anchor = "    world.clubs.sort((a,b)=>a.localeCompare(b,'pt-BR'));"
    if anchor not in s: raise SystemExit("Could not locate club sorting anchor")
    s = s.replace(anchor, anchor + "\n    applyDynamicPotential(world);", 1)
s = s.replace("makeManager(club, season, 0);", "makeManager(club, season, 0, world.seed);")
s = s.replace("makeManager(club,season,0);", "makeManager(club,season,0,world.seed);")
s = s.replace("makeManager(club,season,previous.changes+1);", "makeManager(club,season,previous.changes+1,world.seed);")
s = s.replace("version:world.version, storageFormat:3, seed:world.seed, matchSequence:",
              "version:world.version, storageFormat:3, seed:world.seed, potentialVersion:world.potentialVersion||0, matchSequence:")
s = s.replace("version:saved.version, matchSequence:saved.matchSequence||0, seed:saved.seed, initializedSeason:",
              "version:saved.version, matchSequence:saved.matchSequence||0, seed:saved.seed, potentialVersion:saved.potentialVersion||0, initializedSeason:")
for token in ["function createCareerSeed(state)", "function applyDynamicPotential(world)", "applyDynamicPotential(world);", "potentialVersion:world.potentialVersion||0"]:
    if token not in s: raise SystemExit("Patch verification failed: " + token)
engine.write_text(s, encoding="utf-8")
service_worker = project / 'pwa' / 'service-worker.js'
if service_worker.is_file():
    worker_text = service_worker.read_text(encoding='utf-8')
    worker_text = worker_text.replace("futverse-pwa-v9", "futverse-pwa-v11")
    service_worker.write_text(worker_text, encoding='utf-8')
print("Career seed, dynamic potential and PWA cache version applied:", engine)
