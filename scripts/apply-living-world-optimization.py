#!/usr/bin/env python3
"""Apply guarded, behavior-preserving single-pass indexes to known V17 engine."""
from pathlib import Path
import sys

target = Path(sys.argv[1])
source = target.read_text(encoding="utf-8")
changes = 0

replacements = [
("""    const existingIds = new Set(world.players.map(p=>p.id));
    const counts = squadCounts(world);
    const rosters = new Map();
    for(const p of world.players) if(p.status!=='free_agent'&&Number(p.age)<=35) {
      if(!rosters.has(p.club)) rosters.set(p.club,[]);
      rosters.get(p.club).push(p);
    }""", """    const existingIds = new Set();
    const counts = new Map();
    const rosters = new Map();
    // Build the ID, count and roster indexes in one pass. Keep the exact
    // eligibility predicates of the former two passes to preserve behavior.
    for(const p of world.players) {
      existingIds.add(p.id);
      if(p.club && p.status!=='free_agent' && Number(p.age)<=35) {
        counts.set(p.club,(counts.get(p.club)||0)+1);
      }
      if(p.status!=='free_agent' && Number(p.age)<=35) {
        if(!rosters.has(p.club)) rosters.set(p.club,[]);
        rosters.get(p.club).push(p);
      }
    }"""),
("""    for(const p of world.players) {
      if(!groups.has(p.club)) groups.set(p.club,[]);
      groups.get(p.club).push(p);
    }
    const keep=[], extras=[];
    const rank=(a,b)=>(Number(b.overall)||0)-(Number(a.overall)||0)+(Number(b.potential)||0)-(Number(a.potential)||0) || Number(a.age)-Number(b.age);
    const existingIds=new Set(world.players.map(p=>p.id));""", """    const existingIds=new Set();
    for(const p of world.players) {
      existingIds.add(p.id);
      if(!groups.has(p.club)) groups.set(p.club,[]);
      groups.get(p.club).push(p);
    }
    const keep=[], extras=[];
    const rank=(a,b)=>(Number(b.overall)||0)-(Number(a.overall)||0)+(Number(b.potential)||0)-(Number(a.potential)||0) || Number(a.age)-Number(b.age);"""),
("""    const regions=buildRegionIndex(competitions);
    const counts=squadCounts(world);
    const existingIds=new Set(world.players.map(p=>p.id));""", """    const regions=buildRegionIndex(competitions);
    const counts=new Map(),existingIds=new Set();
    for(const p of world.players) {
      existingIds.add(p.id);
      if(p.club && p.status!=='free_agent' && Number(p.age)<=35) counts.set(p.club,(counts.get(p.club)||0)+1);
    }""")
]

functionNames = ["ensureSquads", "trimPlayers", "generateYouth"]
for index, (old, new) in enumerate(replacements, start=1):
    if new in source:
        continue
    if old not in source:
        start = source.find("function " + functionNames[index - 1])
        print(source[start:start + 1500])
        raise SystemExit(f"refusing to modify unrecognized engine: optimization block {index} not found")
    source = source.replace(old, new, 1)
    changes += 1

if changes:
    target.write_text(source, encoding="utf-8")
    print(f"applied {changes} single-pass index optimization(s)")
else:
    print("all single-pass index optimizations already present; no-op")
