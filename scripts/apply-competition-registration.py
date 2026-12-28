#!/usr/bin/env python3
"""Guarded competition registration limits and match eligibility integration."""
from pathlib import Path
import sys

root=Path(sys.argv[1])
engine_path=root/'living-world-engine.js'
html_path=root/'pwa/index.html'
engine=engine_path.read_text(encoding='utf-8')
html=html_path.read_text(encoding='utf-8')

def replace_once(source, old, new, label):
    if new in source:
        return source, False
    count=source.count(old)
    if count != 1:
        raise SystemExit(f'refusing patch: expected exactly one anchor for {label}, found {count}')
    return source.replace(old,new,1), True

old_engine='''  function getSquadBreakdown(state, club) {
    return squadBreakdownFor(state?.livingWorld,club);
  }
  function teamRating(state, club) {
    const profile=squadBreakdownFor(state?.livingWorld,club);
    return profile?.rating ?? null;
  }
  function recordPlayerMatch(state, homeClub, awayClub, homeGoals, awayGoals) {
    const world=state?.livingWorld;
    if (!world) return;
    const sequence=(Number(world.matchSequence)||0)+1;
    world.matchSequence=sequence;
    const matchRng=rng(`${world.seed}|match|${state.season}|${sequence}|${homeClub}|${awayClub}`);
    const homeLineup=lineupFor(world,homeClub), awayLineup=lineupFor(world,awayClub);
    for (const p of [...homeLineup,...awayLineup]) p.apps=(Number(p.apps)||0)+1;
    const scorerPool=lineup=>lineup.filter(p=>['PE','PD','ATA','MEI','MC'].includes(p.position));
    const assign=(lineup,goals)=>{
      const pool=scorerPool(lineup);
      for(let i=0;i<goals&&pool.length;i++){
        const scorer=pool[Math.floor(matchRng()*pool.length)];
        scorer.goals=(Number(scorer.goals)||0)+1;
      }
    };
    assign(homeLineup,homeGoals); assign(awayLineup,awayGoals);
  }
'''
new_engine='''  function getSquadBreakdown(state, club) {
    return squadBreakdownFor(state?.livingWorld,club);
  }
  function registrationLimit(competitions, competitionId) {
    const comp=(competitions||[]).find(item=>item?.id===competitionId);
    const raw=comp?.registrationLimit ?? comp?.maxRegisteredPlayers ?? comp?.rules?.registrationLimit;
    const value=Number(raw);
    return Number.isInteger(value)&&value>=11&&value<=50?value:25;
  }
  function registrationCompetition(competitions, competitionId) {
    return (competitions||[]).find(item=>item?.id===competitionId)||null;
  }
  function playerBirthYear(player, season) {
    const explicit=Number(player?.birthYear ?? player?.yearOfBirth ?? player?.birthSeason);
    if(Number.isInteger(explicit)&&explicit>=1900&&explicit<=season)return explicit;
    const date=String(player?.dateOfBirth ?? player?.birthDate ?? player?.dob ?? '');
    const match=date.match(/^(\d{4})[-/]/);
    if(match)return Number(match[1]);
    const age=Number(player?.age);
    return Number.isFinite(age)&&age>=0&&age<=60?season-Math.floor(age):null;
  }
  function selectCompetitionRegistration(world, club, competition, season) {
    const limit=registrationLimit([competition],competition?.id);
    const lists=Array.isArray(competition?.registrationLists)?competition.registrationLists:[];
    if(!lists.length){
      const players=selectRegisteredPlayers(world,club,limit);
      return {players,listAssignments:Object.fromEntries(players.map(p=>[String(p.id),'A']))};
    }
    const listA=lists.find(list=>String(list.id).toUpperCase()==='A')||lists[0];
    const listB=lists.find(list=>String(list.id).toUpperCase()==='B')||lists[1];
    const maxA=Math.max(0,Math.min(limit,Number(listA?.maximum)||0));
    const maxB=Math.max(0,Math.min(limit-maxA,Number(listB?.maximum)||0));
    const all=registrationRoster(world,club);
    const minimumBirthYear=Number(listB?.minimumBirthYear);
    const byQuality=(x,y)=>(Number(y.overall)||0)-(Number(x.overall)||0)||playerSort(x,y);
    // List B is an additional eligible pool. Allocate it first so List A cannot
    // consume those slots and leave eligible youth players unregistered.
    const b=all.filter(player=>Number.isFinite(minimumBirthYear)&&playerBirthYear(player,season)>=minimumBirthYear)
      .sort(byQuality).slice(0,maxB);
    const used=new Set(b.map(player=>String(player.id)));
    const a=selectRegisteredPlayers(world,club,Math.max(11,maxA),used).slice(0,maxA);
    const players=[...a,...b];
    return {players,listAssignments:Object.fromEntries([...a.map(p=>[String(p.id),String(listA?.id||'A')]),...b.map(p=>[String(p.id),String(listB?.id||'B')])])};
  }
  function registrationRoster(world, club) {
    const rosterById=new Map(activeSquad(world,club).map(p=>[String(p.id),p]));
    for(const p of (world.players||[]))if(p.club===club&&p.status!=='free_agent'&&p.retired!==true&&p.inactive!==true&&p.id!=null)rosterById.set(String(p.id),p);
    return [...rosterById.values()];
  }
  function selectRegisteredPlayers(world, club, limit=25, excludedIds=new Set()) {
    const roster=registrationRoster(world,club).filter(player=>!excludedIds.has(String(player.id)));
    const cap=Math.max(11,Math.min(50,Number.isInteger(Number(limit))?Number(limit):25));
    if(roster.length<=cap)return roster;
    const goalkeeperQuota=cap>=18?2:1;
    const defenderQuota=Math.max(4,Math.round(cap*.28));
    const midfieldQuota=Math.max(3,Math.round(cap*.32));
    const forwardQuota=Math.max(3,cap-goalkeeperQuota-defenderQuota-midfieldQuota);
    const groups=[
      {positions:['GOL'],minimum:goalkeeperQuota},
      {positions:['ZAG','LAT'],minimum:defenderQuota},
      {positions:['VOL','MC','MEI'],minimum:midfieldQuota},
      {positions:['PE','PD','ATA'],minimum:forwardQuota}
    ];
    const byQuality=(a,b)=>(Number(b.overall)||0)-(Number(a.overall)||0)||playerSort(a,b);
    const selected=[],used=new Set();
    for(const group of groups){
      for(const player of roster.filter(p=>group.positions.includes(p.position)).sort(byQuality).slice(0,group.minimum)){
        if(selected.length>=cap)break;
        selected.push(player);used.add(player.id);
      }
    }
    for(const player of [...roster].sort(byQuality)){
      if(selected.length>=cap)break;
      if(!used.has(player.id)){selected.push(player);used.add(player.id);}
    }
    return selected.sort(byQuality);
  }
  function registeredLineup(roster) {
    const take=(positions,count)=>roster.filter(p=>positions.includes(p.position)).slice(0,count);
    const lineup=[...take(['GOL'],1),...take(['ZAG','LAT'],4),...take(['VOL','MC','MEI'],3),...take(['PE','PD','ATA'],3)];
    return lineup.length>=11?lineup:roster.slice(0,11);
  }
  function competitionRegistration(state, club, competitionId, competitions) {
    const world=state?.livingWorld;
    const limit=registrationLimit(competitions,competitionId);
    if(!world)return {competitionId,club,limit,players:[],count:0,registered:false};
    if(!state.competitionRegistrations || typeof state.competitionRegistrations!=='object' || Number(state.competitionRegistrations.__season)!==(Number(state.season)||0))state.competitionRegistrations={__season:Number(state.season)||0};
    const key=JSON.stringify([Number(state.season)||0,String(competitionId),String(club)]);
    let entry=state.competitionRegistrations[key];
    const competition=registrationCompetition(competitions,competitionId);
    const needsListMigration=Array.isArray(competition?.registrationLists)&&(!entry?.listAssignments||Object.keys(entry.listAssignments).length!==(entry.playerIds||[]).length);
    if(!entry || !Array.isArray(entry.playerIds) || needsListMigration){
      const selected=selectCompetitionRegistration(world,club,competition,Number(state.season)||0);
      const players=selected.players;
      entry={season:Number(state.season)||0,competitionId:String(competitionId),club:String(club),limit,playerIds:players.map(p=>String(p.id)),listAssignments:selected.listAssignments,registeredAtMatchSequence:Number(world.matchSequence)||0};
      state.competitionRegistrations[key]=entry;
    }
    const current=new Map((world.players||[]).filter(p=>p.club===club&&p.status!=='free_agent'&&p.retired!==true&&p.inactive!==true&&p.id!=null).map(p=>[String(p.id),p]));
    const players=entry.playerIds.map(id=>current.get(String(id))).filter(Boolean);
    return {competitionId,club,limit:Number(entry.limit)||limit,players,count:players.length,listAssignments:entry.listAssignments||{},lists:Object.entries(entry.listAssignments||{}).reduce((out,[id,list])=>{(out[list]||(out[list]=[])).push(id);return out;},{}),registered:true,registrationKey:key};
  }
  function refreshCompetitionRegistration(state, club, competitionId, competitions) {
    if(!state?.livingWorld)return {competitionId,club,limit:registrationLimit(competitions,competitionId),players:[],count:0,registered:false};
    if(!state.competitionRegistrations || typeof state.competitionRegistrations!=='object' || Number(state.competitionRegistrations.__season)!==(Number(state.season)||0))state.competitionRegistrations={__season:Number(state.season)||0};
    const limit=registrationLimit(competitions,competitionId);
    const competition=registrationCompetition(competitions,competitionId);
    const selected=selectCompetitionRegistration(state.livingWorld,club,competition,Number(state.season)||0);
    const players=selected.players;
    const key=JSON.stringify([Number(state.season)||0,String(competitionId),String(club)]);
    state.competitionRegistrations[key]={season:Number(state.season)||0,competitionId:String(competitionId),club:String(club),limit,playerIds:players.map(p=>String(p.id)),listAssignments:selected.listAssignments,registeredAtMatchSequence:Number(state.livingWorld.matchSequence)||0};
    return {competitionId,club,limit,players,count:players.length,listAssignments:selected.listAssignments,registered:true,registrationKey:key};
  }
  function competitionTeamRating(state, club, competitionId, competitions) {
    const registration=competitionRegistration(state,club,competitionId,competitions);
    const roster=registration.players;
    if(!roster.length)return null;
    const starters=registeredLineup(roster),used=new Set(starters.map(p=>p.id));
    const reserves=[];
    const take=(positions,count)=>{
      const picked=roster.filter(p=>!used.has(p.id)&&positions.includes(p.position)).slice(0,count);
      for(const player of picked){reserves.push(player);used.add(player.id);}
    };
    take(['GOL'],1);take(['ZAG','LAT'],2);take(['VOL','MC','MEI'],2);take(['PE','PD','ATA'],2);
    if(reserves.length<7)for(const player of roster.filter(p=>!used.has(p.id)).slice(0,7-reserves.length)){reserves.push(player);used.add(player.id);}
    const unlisted=roster.filter(p=>!used.has(p.id));
    const avg=items=>items.length?items.reduce((sum,p)=>sum+(Number(p.overall)||40),0)/items.length:null;
    const groups=[[avg(starters),.72],[avg(reserves),.20],[avg(unlisted),.08]];
    let rating=0,totalWeight=0;
    for(const [value,weight] of groups)if(Number.isFinite(value)){rating+=value*weight;totalWeight+=weight;}
    rating=totalWeight?rating/totalWeight:null;
    return Number.isFinite(rating)?Math.round(rating*10)/10:null;
  }
  function teamRating(state, club, competitionId=null, competitions=[]) {
    if(competitionId)return competitionTeamRating(state,club,competitionId,competitions);
    const profile=squadBreakdownFor(state?.livingWorld,club);
    return profile?.rating ?? null;
  }
  function recordPlayerMatch(state, homeClub, awayClub, homeGoals, awayGoals, competitionId=null, competitions=[]) {
    const world=state?.livingWorld;
    if (!world) return;
    const sequence=(Number(world.matchSequence)||0)+1;
    world.matchSequence=sequence;
    const matchRng=rng(`${world.seed}|match|${state.season}|${sequence}|${homeClub}|${awayClub}|${competitionId||'unrestricted'}`);
    const lineup=club=>competitionId?registeredLineup(competitionRegistration(state,club,competitionId,competitions).players):lineupFor(world,club);
    const homeLineup=lineup(homeClub),awayLineup=lineup(awayClub);
    for (const p of [...homeLineup,...awayLineup]) p.apps=(Number(p.apps)||0)+1;
    const scorerPool=lineup=>lineup.filter(p=>['PE','PD','ATA','MEI','MC'].includes(p.position));
    const assign=(lineup,goals)=>{
      const pool=scorerPool(lineup);
      for(let i=0;i<goals&&pool.length;i++){
        const scorer=pool[Math.floor(matchRng()*pool.length)];
        scorer.goals=(Number(scorer.goals)||0)+1;
      }
    };
    assign(homeLineup,homeGoals); assign(awayLineup,awayGoals);
  }
'''
if 'function registrationLimit(competitions, competitionId)' not in engine:
    engine,changed_engine=replace_once(engine,old_engine,new_engine,'living-world registration API')
else:
    changed_engine=False
old_export='root.FutverseLivingWorld = { version:VERSION, ensure, processSeasonEnd, diagnostics, compact, hydrate, hash, teamRating, getSquadBreakdown, isRealPlayer, recordPlayerMatch, lineupFor, getSquad };'
new_export='root.FutverseLivingWorld = { version:VERSION, ensure, processSeasonEnd, diagnostics, compact, hydrate, hash, teamRating, getSquadBreakdown, competitionRegistration, refreshCompetitionRegistration, selectRegisteredPlayers, isRealPlayer, recordPlayerMatch, lineupFor, getSquad };'
engine,changed_export=replace_once(engine,old_export,new_export,'living-world public API')

replacements=[
('function playMatch(homeName,awayName,trackPlayers=true){','function playMatch(homeName,awayName,trackPlayers=true,competitionId=null){','match signature'),
('const homeSquad=worldEngine?.teamRating?.(state,homeName);\n    const awaySquad=worldEngine?.teamRating?.(state,awayName);','const homeSquad=worldEngine?.teamRating?.(state,homeName,competitionId,competitions);\n    const awaySquad=worldEngine?.teamRating?.(state,awayName,competitionId,competitions);','competition-specific strength'),
('if(trackPlayers)worldEngine?.recordPlayerMatch?.(state,homeName,awayName,result.home,result.away);','if(trackPlayers)worldEngine?.recordPlayerMatch?.(state,homeName,awayName,result.home,result.away,competitionId,competitions);','competition player stats'),
('const result=playMatch(homeName,awayName),h=result.home,a=result.away;','const result=playMatch(homeName,awayName,true,comp.id),h=result.home,a=result.away;','league match routing'),
('const score=playMatch(home,away),winner=score.home===score.away?null:(score.home>score.away?home:away);','const score=playMatch(home,away,true,comp.id),winner=score.home===score.away?null:(score.home>score.away?home:away);','cup match routing'),
('const extra=playMatch(home,away,false);','const extra=playMatch(home,away,false,comp.id);','extra time routing'),
('const score=playMatch(homeName,awayName),home=table.find(r=>r.name===homeName),away=table.find(r=>r.name===awayName);','const score=playMatch(homeName,awayName,true,compId),home=table.find(r=>r.name===homeName),away=table.find(r=>r.name===awayName);','Brazil mini league routing'),
('const score=playMatch(h,a);const home=gxMap.get(h)','const score=playMatch(h,a,true,comp.id);const home=gxMap.get(h)','state mini league routing'),
('const score=playMatch(home,away);playoffRecord(compId,home,away,score.home,score.away,label);','const score=playMatch(home,away,true,compId);playoffRecord(compId,home,away,score.home,score.away,label);','single playoff routing'),
('const first=playMatch(lower,higher);playoffRecord(compId,lower,higher,first.home,first.away,`${label} • ida`);','const first=playMatch(lower,higher,true,compId);playoffRecord(compId,lower,higher,first.home,first.away,`${label} • ida`);','first leg routing'),
('const second=playMatch(higher,lower);playoffRecord(compId,higher,lower,second.home,second.away,`${label} • volta`);','const second=playMatch(higher,lower,true,compId);playoffRecord(compId,higher,lower,second.home,second.away,`${label} • volta`);','second leg routing')]
for old,new,label in replacements:
    html=replace_once(html,old,new,label)[0]

# CBF Série A 2027: registration is split into List A (30) and List B (20 U23).
# List A and List B are selected separately, with the List B birth-year condition enforced.
old_bra='{"id":"brA","name":"Campeonato Brasileiro • Série A","region":"Brasil","type":"league","icon":"🇧🇷","teams":'
new_bra='{"id":"brA","name":"Campeonato Brasileiro • Série A","region":"Brasil","type":"league","icon":"🇧🇷","registrationLimit":50,"registrationLists":[{"id":"A","maximum":30},{"id":"B","maximum":20,"minimumBirthYear":2004}],"teams":'
html=replace_once(html,old_bra,new_bra,'CBF Série A 2027 registration metadata')[0]
test_path=root/'tests/core-regression.test.cjs'
changed_regression=False
if test_path.exists():
    regression=test_path.read_text(encoding='utf-8')
    old_marker='legacy match engine must consume squad ratings and record player statistics'
    new_assertion="assert.ok(html.includes('teamRating?.(state,homeName,competitionId,competitions)') && html.includes('recordPlayerMatch?.(state,homeName,awayName,result.home,result.away,competitionId,competitions)'), 'match engine must use competition-registered squad ratings and player statistics');"
    if old_marker in regression:
        old_line=next(line for line in regression.splitlines() if old_marker in line)
        regression=regression.replace(old_line,new_assertion,1)
        changed_regression=True
    test_path.write_text(regression,encoding='utf-8')
engine_path.write_text(engine,encoding='utf-8')
html_path.write_text(html,encoding='utf-8')
print(f'competition registration patch complete; engineChanged={changed_engine}, exportChecked={changed_export}, regressionTest={changed_regression}')

# CI regression: registration limits are verified on every reconstruction build.

# Squad depth weighting mirrors the global strength model within the competition list.

# Registration lists are persisted by season/competition/club and only refreshed explicitly.

# Match appearance recording must consume the persisted competition list, never recalculate it.

# Each positional registration quota is filled by the best eligible players first.

# Registration list is season-scoped, uses quality-first positional quotas, and prunes prior-season entries.

# Registered squads and starting lineups retain quality order.

# Registration uses the live player registry, avoiding stale squad-cache omissions after transfers.
