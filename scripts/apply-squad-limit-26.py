#!/usr/bin/env python3
"""Enforce the Futverse-wide 26-player senior club squad limit."""
from pathlib import Path
import sys

path = Path(sys.argv[1])
s = path.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    if new in s:
        return
    if s.count(old) != 1:
        raise SystemExit(f"26-player squad patch: {label}: expected one anchor, found {s.count(old)}")
    s = s.replace(old, new, 1)

once("  const SQUAD_SOFT_CAP = 20;",
     "  const SQUAD_LIMIT = 26;\n  const SQUAD_SOFT_CAP = SQUAD_LIMIT;",
     "global cap constant")

once("""  function squadCounts(world) {
    const counts=new Map();
    for(const p of world.players||[]) if(p.club && p.status!=='free_agent' && Number(p.age)<=35) counts.set(p.club,(counts.get(p.club)||0)+1);
    return counts;
  }""", """  function squadCounts(world) {
    const counts=new Map();
    for(const p of world.players||[]) {
      const age=Number(p.age);
      if(p.club && p.status!=='free_agent' && p.retired!==true && p.inactive!==true && age>=16 && age<=35)
        counts.set(p.club,(counts.get(p.club)||0)+1);
    }
    return counts;
  }""", "senior squad counter")

start=s.find("  function ensureSquads(world, state, competitions, season, regionIndex) {")
end=s.find("  function isRealPlayer(player) {",start)
if start<0 or end<0:
    raise SystemExit("26-player squad patch: ensureSquads boundaries not found")
new_ensure = """  function ensureSquads(world, state, competitions, season, regionIndex) {
    const regions=regionIndex||buildRegionIndex(competitions);
    const existingIds=new Set(),counts=new Map(),rosters=new Map();
    for(const p of world.players) {
      existingIds.add(p.id);
      const age=Number(p.age);
      if(p.club&&p.status!=='free_agent'&&p.retired!==true&&p.inactive!==true&&age>=16&&age<=35) {
        counts.set(p.club,(counts.get(p.club)||0)+1);
        if(!rosters.has(p.club))rosters.set(p.club,[]);
        rosters.get(p.club).push(p);
      }
    }
    const targetPositions=new Map();
    for(const position of SQUAD_POSITIONS)targetPositions.set(position,(targetPositions.get(position)||0)+1);
    const added=[];
    let released=0;
    for(const club of registeredClubs(competitions)) {
      let current=counts.get(club)||0,index=0;
      const roster=rosters.get(club)||[],positionCounts=new Map();
      for(const player of roster)positionCounts.set(player.position,(positionCounts.get(player.position)||0)+1);
      const releaseLowest=()=>{
        const candidate=roster.filter(player=>player.status!=='free_agent'&&player.retired!==true&&player.inactive!==true&&Number(player.age)>=16&&Number(player.age)<=35)
          .sort((a,b)=>{
            const as=(positionCounts.get(a.position)||0)>(targetPositions.get(a.position)||0)?0:1;
            const bs=(positionCounts.get(b.position)||0)>(targetPositions.get(b.position)||0)?0:1;
            if(as!==bs)return as-bs;
            const ar=Number(isRealPlayer(a)),br=Number(isRealPlayer(b));
            if(ar!==br)return ar-br;
            const aq=(Number(a.overall)||0)+(Number(a.potential)||0)*.25;
            const bq=(Number(b.overall)||0)+(Number(b.potential)||0)*.25;
            return aq-bq||(Number(b.age)||0)-(Number(a.age)||0)||String(a.id).localeCompare(String(b.id));
          })[0];
        if(!candidate)return false;
        candidate.status='free_agent';candidate.freeAgentSince=season;
        positionCounts.set(candidate.position,Math.max(0,(positionCounts.get(candidate.position)||1)-1));
        current--;released++;
        return true;
      };
      while(current>SQUAD_LIMIT&&releaseLowest()){}
      const addPlayer=position=>{
        if(world.players.length>=MAX_PLAYERS||current>=SQUAD_LIMIT)return false;
        const player=makeSquadPlayer(club,season,index++,state,competitions,existingIds,position,regions);
        world.players.push(player);added.push(player);roster.push(player);
        positionCounts.set(position,(positionCounts.get(position)||0)+1);current++;
        return true;
      };
      for(const [position,target] of targetPositions) {
        while((positionCounts.get(position)||0)<target&&world.players.length<MAX_PLAYERS) {
          if(current>=SQUAD_TARGET&&!releaseLowest())break;
          if(!addPlayer(position))break;
        }
      }
      while(current<SQUAD_TARGET&&world.players.length<MAX_PLAYERS) {
        const active=roster.filter(player=>player.status!=='free_agent'&&Number(player.age)>=16&&Number(player.age)<=35);
        if(!addPlayer(nextSquadPosition(active)))break;
      }
      rosters.set(club,roster);counts.set(club,current);
    }
    if(added.length||released)clearSquadCaches();
    if(added.length) {
      world.totals.generated=(Number(world.totals.generated)||0)+added.length;
      world.totals.initialSquadPlayers=(Number(world.totals.initialSquadPlayers)||0)+added.length;
    }
    return added;
  }
"""
s=s.slice(0,start)+new_ensure+s.slice(end);
once("""  function activeSquad(world, club) {
    if (!world || typeof world !== 'object') return [];
    let index=squadIndexCache.get(world);
    if (!index) {
      index=new Map();
      for (const player of world.players||[]) {
        if (!player || player.status==='free_agent' || Number(player.age)<16 || Number(player.age)>35) continue;
        if (!index.has(player.club)) index.set(player.club,[]);
        index.get(player.club).push(player);
      }
      squadIndexCache.set(world,index);
    }
    return (index.get(club)||[]).slice().sort(playerSort);
  }""", """  function activeSquad(world, club) {
    if(!world||typeof world!=='object')return [];
    let index=squadIndexCache.get(world);
    if(!index) {
      index=new Map();
      for(const player of world.players||[]) {
        const age=Number(player?.age);
        if(!player||player.status==='free_agent'||player.retired===true||player.inactive===true||age<16||age>35)continue;
        if(!index.has(player.club))index.set(player.club,[]);
        index.get(player.club).push(player);
      }
      squadIndexCache.set(world,index);
    }
    return (index.get(club)||[]).slice().sort(playerSort).slice(0,SQUAD_LIMIT);
  }""", "active squad cap")
once("""  function registrationRoster(world, club) {
    const rosterById=new Map(activeSquad(world,club).map(p=>[String(p.id),p]));
    for(const p of (world.players||[]))if(p.club===club&&p.status!=='free_agent'&&p.retired!==true&&p.inactive!==true&&p.id!=null)rosterById.set(String(p.id),p);
    return [...rosterById.values()];
  }""", """  function registrationRoster(world, club) {
    const rosterById=new Map(activeSquad(world,club).map(p=>[String(p.id),p]));
    for(const p of (world.players||[]))if(p.club===club&&p.status!=='free_agent'&&p.retired!==true&&p.inactive!==true&&p.id!=null)rosterById.set(String(p.id),p);
    return [...rosterById.values()].sort(playerSort).slice(0,SQUAD_LIMIT);
  }""", "registration selection cap")
once("""  function renewContracts(world, state, season, random) {
    let renewed=0;
    for(const player of world.players) {
      if(player.status!=='free_agent' || Number(player.freeAgentSince)!==season || !player.club) continue;
      const profile=state.profiles?.[player.club]||{};""", """  function renewContracts(world, state, season, random) {
    let renewed=0;
    const counts=squadCounts(world);
    for(const player of world.players) {
      if(player.status!=='free_agent' || Number(player.freeAgentSince)!==season || !player.club) continue;
      if((counts.get(player.club)||0)>=SQUAD_LIMIT)continue;
      const profile=state.profiles?.[player.club]||{};""", "renewal capacity")
once("""        delete player.freeAgentSince;
        renewed++;
      }""", """        delete player.freeAgentSince;
        counts.set(player.club,(counts.get(player.club)||0)+1);
        renewed++;
      }""", "renewal count")
once("    const sellers=new Set(),buyers=new Set(),deals=[],buyerEligibilityCache=new Map();",
     "    const sellers=new Set(),buyers=new Set(),deals=[],buyerEligibilityCache=new Map();\n    const buyerSquadCounts=squadCounts(world);",
     "transfer capacity counts")
once("      const buyersPool=eligibleBuyers.filter(x=>x.club!==player.club&&!buyers.has(x.club));",
     "      const buyersPool=eligibleBuyers.filter(x=>x.club!==player.club&&!buyers.has(x.club)&&(buyerSquadCounts.get(x.club)||0)<SQUAD_LIMIT);",
     "transfer destination capacity")
once("      const from=player.club; player.club=buyer.club; player.status='professional'; player.contractYears=3+Math.floor(random()*3); player.value=price;",
     "      const from=player.club; player.club=buyer.club; player.status='professional'; player.contractYears=3+Math.floor(random()*3); player.value=price;\n      buyerSquadCounts.set(from,Math.max(0,(buyerSquadCounts.get(from)||0)-1));\n      buyerSquadCounts.set(buyer.club,(buyerSquadCounts.get(buyer.club)||0)+1);",
     "transfer capacity bookkeeping")
once("squadTarget:SQUAD_TARGET,clubsWithFullSquads:full",
     "squadTarget:SQUAD_TARGET,squadLimit:SQUAD_LIMIT,clubsOverSquadLimit:sizes.filter(n=>n>SQUAD_LIMIT).length,clubsWithFullSquads:full",
     "squad limit diagnostics")
path.write_text(s,encoding="utf-8")
print("Futverse global 26-player club-squad limit applied.")
