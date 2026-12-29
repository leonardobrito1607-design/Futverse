#!/usr/bin/env python3
"""Enforce 26 senior professionals per club; retain excess records in world storage."""
from pathlib import Path
import sys
f=Path(sys.argv[1])/'living-world-engine.js'; s=f.read_text(encoding='utf-8')
if 'function isSeniorProfessional(player)' in s:
 s=s.replace('const names=new Set(clubs||world.clubs||[]); let excess=0,restored=0;','const names=new Set([...(world.clubs||[]),...(clubs||[])]); let excess=0,restored=0;')
 f.write_text(s,encoding='utf-8'); print('26-player cap already present; world-club reconciliation verified.'); raise SystemExit(0)
def patch(old,new,label):
 global s
 if new in s:return
 if s.count(old)!=1: raise SystemExit(f'Unsafe anchor for {label}: {s.count(old)}')
 s=s.replace(old,new,1)
patch("""  function squadCounts(world) {
    const counts=new Map();
    for(const p of world.players||[]) if(p.club && p.status!=='free_agent' && Number(p.age)<=35) counts.set(p.club,(counts.get(p.club)||0)+1);
    return counts;
  }""","""  const SENIOR_SQUAD_LIMIT=26;
  function isSeniorProfessional(p) { return !!p && p.status==='professional' && p.retired!==true && p.inactive!==true && Number(p.age)>=16 && Number(p.age)<=35 && !!p.club; }
  function reconcileSeniorSquads(world,clubs,season) {
    if(!world||!Array.isArray(world.players)) return {clubs:0,excess:0,restored:0};
    const names=new Set([...(world.clubs||[]),...(clubs||[])]); let excess=0,restored=0;
    for(const club of names) {
      const roster=world.players.filter(p=>p.club===club&&isSeniorProfessional(p));
      roster.sort((a,b)=>Number(isRealPlayer(b))-Number(isRealPlayer(a))||(Number(b.overall)||0)-(Number(a.overall)||0)||(Number(a.age)||0)-(Number(b.age)||0)||String(a.id).localeCompare(String(b.id)));
      roster.forEach((p,i)=>{if(i<SENIOR_SQUAD_LIMIT){if(p.squadStatus==='excess')restored++;delete p.squadStatus;}else{if(p.squadStatus!=='excess')excess++;p.squadStatus='excess';}});
    }
    clearSquadCaches(); return {clubs:names.size,excess,restored};
  }
  function squadCounts(world) {
    const counts=new Map();
    for(const p of world.players||[]) if(isSeniorProfessional(p)&&p.squadStatus!=='excess') counts.set(p.club,(counts.get(p.club)||0)+1);
    return counts;
  }""","senior roster rule");
patch("        if (!player || player.status==='free_agent' || Number(player.age)<16 || Number(player.age)>35) continue;","        if (!isSeniorProfessional(player) || player.squadStatus==='excess') continue;","active squad");
patch("      if(p.club && p.status!=='free_agent' && Number(p.age)<=35) {\n        counts.set(p.club,(counts.get(p.club)||0)+1);","      if(isSeniorProfessional(p) && p.squadStatus!=='excess') {\n        counts.set(p.club,(counts.get(p.club)||0)+1);","squad counts");
patch("      const roster=rosters.get(club)||[];\n      const positionCounts=new Map();","      const roster=(rosters.get(club)||[]).filter(p=>isSeniorProfessional(p)&&p.squadStatus!=='excess');\n      const positionCounts=new Map();","squad generator");
patch("const rosterById=new Map(activeSquad(world,club).map(p=>[String(p.id),p]));\n    for(const p of (world.players||[]))if(p.club===club&&p.status!=='free_agent'&&p.retired!==true&&p.inactive!==true&&p.id!=null)rosterById.set(String(p.id),p);","const rosterById=new Map(activeSquad(world,club).map(p=>[String(p.id),p]));\n    for(const p of (world.players||[]))if(p.club===club&&isSeniorProfessional(p)&&p.squadStatus!=='excess'&&p.id!=null)rosterById.set(String(p.id),p);","registration filter");
patch("(world.players||[]).filter(p=>p.club===club&&p.status!=='free_agent'&&p.retired!==true&&p.inactive!==true&&p.id!=null)","(world.players||[]).filter(p=>p.club===club&&isSeniorProfessional(p)&&p.squadStatus!=='excess'&&p.id!=null)","locked registration");
patch("    ensureSquads(world,state,competitions,season,regions);\n    applyDynamicPotential(world);","    reconcileSeniorSquads(world,active,season);\n    ensureSquads(world,state,competitions,season,regions);\n    reconcileSeniorSquads(world,active,season);\n    applyDynamicPotential(world);","career migration");
patch("    const transfers=runTransferMarket(world,state,competitions,season,random);\n    const replenished=ensureSquads(world,state,competitions,season+1,buildRegionIndex(competitions));","    const transfers=runTransferMarket(world,state,competitions,season,random);\n    reconcileSeniorSquads(world,registeredClubs(competitions),season+1);\n    const replenished=ensureSquads(world,state,competitions,season+1,buildRegionIndex(competitions));\n    reconcileSeniorSquads(world,registeredClubs(competitions),season+1);","transfer reconciliation");
patch("    const realExtras=extras.filter(isRealPlayer).sort(rank);\n    const generatedExtras=extras.filter(p=>!isRealPlayer(p)).sort(rank);\n    const capacity=Math.max(0,PLAYER_TARGET-keep.length-realExtras.length);\n    const retained=keep.concat(realExtras,generatedExtras.slice(0,capacity));","    const excessExtras=extras.filter(p=>p.squadStatus==='excess');\n    const realExtras=extras.filter(p=>p.squadStatus!=='excess'&&isRealPlayer(p)).sort(rank);\n    const generatedExtras=extras.filter(p=>p.squadStatus!=='excess'&&!isRealPlayer(p)).sort(rank);\n    const capacity=Math.max(0,PLAYER_TARGET-keep.length-realExtras.length-excessExtras.length);\n    const retained=keep.concat(realExtras,excessExtras,generatedExtras.slice(0,capacity));","database retention");
patch("const prefix=String(p.id||'p').startsWith('s')?2:1,status=STATUS_CODES[p.status]||0,generated=isRealPlayer(p)?0:16,potentialAssigned=p.dynamicPotentialAssigned===true?32:0;","const prefix=String(p.id||'p').startsWith('s')?2:1,status=STATUS_CODES[p.status]||0,generated=isRealPlayer(p)?0:16,potentialAssigned=p.dynamicPotentialAssigned===true?32:0,excess=p.squadStatus==='excess'?64:0;","compact flag");
patch("view.setUint8(o+4,prefix|(status<<2)|generated|potentialAssigned);","view.setUint8(o+4,prefix|(status<<2)|generated|potentialAssigned|excess);","encode flag");
patch("status:CODE_STATUSES[(flags>>2)&3]||'professional',createdSeason,","status:CODE_STATUSES[(flags>>2)&3]||'professional',...(flags&64?{squadStatus:'excess'}:{}),createdSeason,","decode flag");
patch("    const sizes=clubs.map(club=>counts.get(club)||0);","    const sizes=clubs.map(club=>counts.get(club)||0);\n    const excessPlayers=(world?.players||[]).filter(p=>p.squadStatus==='excess').length;","diagnostics");
patch("squadTarget:SQUAD_TARGET,clubsWithFullSquads:full,","squadTarget:SQUAD_TARGET,seniorSquadLimit:SENIOR_SQUAD_LIMIT,excessPlayers,clubsWithFullSquads:full,","diagnostic fields");
patch("version:VERSION, ensure, processSeasonEnd, diagnostics, compact, hydrate, hash, teamRating,","version:VERSION, ensure, processSeasonEnd, diagnostics, compact, hydrate, hash, reconcileSeniorSquads, isSeniorProfessional, teamRating,","public API");
f.write_text(s,encoding='utf-8'); print('Installed global 26-player senior squad cap; overflow records remain stored.');
