#!/usr/bin/env python3
"""Apply the behavior-preserving single-pass squad index optimization."""
from pathlib import Path
import sys

target = Path(sys.argv[1])
source = target.read_text(encoding="utf-8")
old = """    const existingIds = new Set(world.players.map(p=>p.id));
    const counts = squadCounts(world);
    const rosters = new Map();
    for(const p of world.players) if(p.status!=='free_agent'&&Number(p.age)<=35) {
      if(!rosters.has(p.club)) rosters.set(p.club,[]);
      rosters.get(p.club).push(p);
    }"""
new = """    const existingIds = new Set();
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
    }"""
if new in source:
    print("optimization already present; no-op")
elif old in source:
    target.write_text(source.replace(old, new, 1), encoding="utf-8")
    print("single-pass squad indexing applied")
else:
    start = source.find("function ensureSquads")
    print("Expected source block not found. Actual ensureSquads excerpt:")
    print(source[start:start + 1200])
    raise SystemExit("refusing to modify an unrecognized engine version")
