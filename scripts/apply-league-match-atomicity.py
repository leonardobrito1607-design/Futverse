#!/usr/bin/env python3
"""Prevent league fixtures from recording player stats before table validation."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
path=root/'pwa/index.html'
source=path.read_text(encoding='utf-8')
old='''  function recordLeagueMatch(comp,homeName,awayName,round,groupName='',tableIndex=null,tableRef=null){
    const result=playMatch(homeName,awayName,true,comp.id),h=result.home,a=result.away;
    updateClubForm(homeName,h,a);updateClubForm(awayName,a,h);
    const table=tableRef||(groupName?(state.groups[comp.id].find(g=>g.name===groupName)?.standings||[]):(state.standings[comp.id]||[]));
    const home=tableIndex?tableIndex.get(homeName):table.find(row=>row.name===homeName);
    const away=tableIndex?tableIndex.get(awayName):table.find(row=>row.name===awayName);
    if(!home||!away)return false;
'''
new='''  function recordLeagueMatch(comp,homeName,awayName,round,groupName='',tableIndex=null,tableRef=null){
    const table=tableRef||(groupName?(state.groups[comp.id].find(g=>g.name===groupName)?.standings||[]):(state.standings[comp.id]||[]));
    const home=tableIndex?tableIndex.get(homeName):table.find(row=>row.name===homeName);
    const away=tableIndex?tableIndex.get(awayName):table.find(row=>row.name===awayName);
    // Validate both standings rows before simulating anything. A malformed fixture
    // must not create player appearances, goals, form changes or match-sequence gaps.
    if(!home||!away)return false;
    const result=playMatch(homeName,awayName,true,comp.id),h=result.home,a=result.away;
    updateClubForm(homeName,h,a);updateClubForm(awayName,a,h);
'''
if new not in source:
    if source.count(old)!=1: raise SystemExit(f'Expected one recordLeagueMatch anchor; found {source.count(old)}')
    source=source.replace(old,new,1)
    path.write_text(source,encoding='utf-8')
    print('Applied league match atomicity guard.')
else:
    print('League match atomicity guard already present.')
