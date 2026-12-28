#!/usr/bin/env python3
"""Prevent duplicate season-end calls from mutating an already processed world."""
from pathlib import Path
import sys

target = Path(sys.argv[1])
source = target.read_text(encoding="utf-8")
old = """  function processSeasonEnd(state, competitions, promotionMoves) {
    const world=ensure(state,competitions), season=Number(state.season)||2027;
    if(world.lastProcessedSeason===season) return {ok:true,skipped:true,season,generated:0,transfers:0,managerChanges:0,retired:0};
"""
new = """  function processSeasonEnd(state, competitions, promotionMoves) {
    if(!state || typeof state !== 'object') throw new Error('Estado do Futverse inválido.');
    const season=Number(state.season)||2027;
    const existingWorld=state.livingWorld;
    // Check idempotency before ensure(): ensure() reconciles squads and ages
    // against state.season, so calling it first can mutate an already
    // processed season when a duplicate request arrives before UI rollover.
    if(existingWorld && Number(existingWorld.version)===VERSION && Number(existingWorld.lastProcessedSeason)===season)
      return {ok:true,skipped:true,season,generated:0,transfers:0,managerChanges:0,retired:0};
    const world=ensure(state,competitions);
"""
if new in source:
    print("Season-end idempotency guard already present.")
elif source.count(old) == 1:
    target.write_text(source.replace(old, new, 1), encoding="utf-8")
    print("Applied season-end idempotency guard.")
else:
    raise SystemExit(f"Refusing patch: expected one processSeasonEnd anchor, found {source.count(old)}")
