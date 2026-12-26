#!/usr/bin/env python3
"""Guarded repair: keep every club's minimum positional squad template intact."""
from pathlib import Path
import sys
target=Path(sys.argv[1]); source=target.read_text(encoding="utf-8")
old="""  function ensureSquads(world, state, competitions, season, regionIndex) {
    const regions = regionIndex || buildRegionIndex(competitions);
    const existingIds = new Set();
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
    }
    const clubs = registeredClubs(competitions);
    const added = [];
    for (const club of clubs) {
      let current = counts.get(club)||0;
      const roster=rosters.get(club)||[];
      let index = 0;
      while (current < SQUAD_TARGET && world.players.length < MAX_PLAYERS) {
        const player = makeSquadPlayer(club, season, index++, state, competitions, existingIds,nextSquadPosition(roster),regions);
        world.players.push(player); added.push(player); roster.push(player); rosters.set(club,roster); current++; counts.set(club,current);
      }
    }
    if (added.length) {
      world.totals.generated = (Number(world.totals.generated)||0) + added.length;
      world.totals.initialSquadPlayers = (Number(world.totals.initialSquadPlayers)||0) + added.length;
      clearSquadCaches();
    }
    return added;
  }"""
new="""  function ensureSquads(world, state, competitions, season, regionIndex) {
    const regions = regionIndex || buildRegionIndex(competitions);
    const existingIds = new Set();
    const counts = new Map();
    const rosters = new Map();
    for(const p of world.players) {
      existingIds.add(p.id);
      if(p.club && p.status!=='free_agent' && Number(p.age)<=35) {
        counts.set(p.club,(counts.get(p.club)||0)+1);
        if(!rosters.has(p.club)) rosters.set(p.club,[]);
        rosters.get(p.club).push(p);
      }
    }
    const targetPositions = new Map();
    for(const position of SQUAD_POSITIONS) targetPositions.set(position,(targetPositions.get(position)||0)+1);
    const clubs = registeredClubs(competitions);
    const added = [];
    for(const club of clubs) {
      let current=counts.get(club)||0, index=0;
      const roster=rosters.get(club)||[];
      const positionCounts=new Map();
      for(const player of roster) positionCounts.set(player.position,(positionCounts.get(player.position)||0)+1);
      const releaseSurplusGenerated = () => {
        const candidate=roster.filter(player=>player.status!=='free_agent' && !isRealPlayer(player) &&
          (positionCounts.get(player.position)||0)>(targetPositions.get(player.position)||0))
          .sort((a,b)=>(Number(a.overall)||0)-(Number(b.overall)||0) || (Number(b.age)||0)-(Number(a.age)||0))[0];
        if(!candidate) return false;
        candidate.status='free_agent'; candidate.freeAgentSince=season;
        positionCounts.set(candidate.position,(positionCounts.get(candidate.position)||1)-1);
        current--;
        return true;
      };
      const addPlayer = position => {
        if(world.players.length>=MAX_PLAYERS) return false;
        const player=makeSquadPlayer(club,season,index++,state,competitions,existingIds,position,regions);
        world.players.push(player); added.push(player); roster.push(player);
        positionCounts.set(position,(positionCounts.get(position)||0)+1);
        current++;
        return true;
      };
      // Keep the complete 18-player positional template after transfers and retirements.
      for(const [position,target] of targetPositions) {
        while((positionCounts.get(position)||0)<target && world.players.length<MAX_PLAYERS) {
          if(current>=SQUAD_TARGET) releaseSurplusGenerated();
          if(!addPlayer(position)) break;
        }
      }
      while(current<SQUAD_TARGET && world.players.length<MAX_PLAYERS) {
        const activeRoster=roster.filter(player=>player.status!=='free_agent' && Number(player.age)<=35);
        const position=nextSquadPosition(activeRoster);
        if(!addPlayer(position)) break;
      }
      rosters.set(club,roster); counts.set(club,current);
    }
    if(added.length) {
      world.totals.generated=(Number(world.totals.generated)||0)+added.length;
      world.totals.initialSquadPlayers=(Number(world.totals.initialSquadPlayers)||0)+added.length;
      clearSquadCaches();
    }
    return added;
  }"""
if new in source: print("already applied; no-op")
elif old not in source: raise SystemExit("refusing to modify unrecognized ensureSquads implementation")
else: target.write_text(source.replace(old,new,1),encoding="utf-8"); print("applied positional-balance repair")
