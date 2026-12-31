const fs=require('fs'),path=require('path'),assert=require('node:assert/strict');
const root=process.argv[2],base=path.join(root,'android/app/src/main/java/com/futverse/app/presentation');
const screen=fs.readFileSync(path.join(base,'NativeCareerSectionScreen.kt'),'utf8');
const table=fs.readFileSync(path.join(base,'NativeCompetitionStandingsTable.kt'),'utf8');
assert.match(screen,/val position:Int=-1/);
assert.match(screen,/Text\("Central de competições"/,'competition hub must use the correct native title');
assert.doesNotMatch(screen,/Mundo do futebol/,'legacy World of Football label must be removed');
assert.match(screen,/item\.optInt\("goalsFor",-1\)/);
assert.match(screen,/COMPETIÇÃO  ▾/,'competition selector must remain visible above the table');
assert.match(screen,/DropdownMenuItem\(text=\{Text\("GOLS E ESTATÍSTICAS"\)\}/,'championship information menu must open statistics');
assert.match(screen,/NativeCompetitionTable\(data,onBack,onOpen,onNavigate\)/,'statistics menu must be wired to native navigation');
assert.match(screen,/onClick=onBack/,'competition selector must return to country and competition list');
for(const label of ['NACIONAIS','INTERNACIONAIS','INTERCONTINENTAIS','TODOS OS PAÍSES','LIGAS','COPAS','ESTADUAIS','COMPETIÇÕES']) assert.ok(screen.includes(label),'missing native competition navigation '+label);
assert.match(screen,/NativeCompetitionNavigationState/);
assert.match(screen,/CompetitionChoiceCard/);
assert.match(screen,/PRÓXIMA ↓/);
assert.match(screen,/↑ ANTERIOR/);
assert.match(screen,/NativeCompetitionStandingsTable\(data\.items/);
for(const token of ['position:index+1','played:row.p','wins:row.w','goalsFor:row.gf','zone:zoneForPosition(comp,index+1,row.name),region:comp.region']) {
 const html=fs.readFileSync(path.join(root,'pwa/index.html'),'utf8');
 assert.ok(html.includes(token),'missing structured standings field '+token);
}
for(const token of ['zone-intl-primary','zone-intl-secondary','zone-intl-europa','zone-intl-conference','zone-brazil-secondary','zone-promotion-playoff','zone-direct-relegation']) assert.ok(table.includes(token),'missing qualification zone '+token);
for(const token of ['Libertadores','Pré-Libertadores','Champions League','Vaga continental principal','Europa League','Conference League','Sul-Americana','Playoff','Rebaixamento','ZONAS DA COMPETIÇÃO']) assert.ok(table.includes(token),'missing zone legend '+token);
for(const token of ['"PJ"','"V"','"E"','"D"','"GP"','"GC"','"SG"','"PTS"']) assert.ok(table.includes(token),'missing table stat '+token);
assert.match(table,/sortedBy\{it\.position\}/);
assert.doesNotMatch(table,/horizontalScroll|rememberScrollState/,'the complete national table must fit the landscape app viewport');
for(const width of ['Head("#",20.dp)','Head("PJ",24.dp)','Head("V",18.dp)','Head("E",18.dp)','Head("D",18.dp)','Head("GP",22.dp)','Head("GC",22.dp)','Head("SG",22.dp)','Head("PTS",30.dp,']) {
 assert.ok(table.includes(width),'standings column must fit a compact landscape phone: '+width);
}
assert.ok(table.includes('Modifier.size(16.dp)'),'crest must remain compact on small landscape screens');
assert.ok(table.includes('TextOverflow.Ellipsis'),'long club names must remain readable without overflowing the compact table');

assert.match(table,/item\.goalsFor-item\.goalsAgainst/);
assert.match(table,/item\.points/);
const html=fs.readFileSync(path.join(root,'pwa/index.html'),'utf8');
assert.ok(html.includes("const inferredScope=c.kind==='state'?'state':"),'state championships must be classified separately from national leagues');
const careerGenerator=fs.readFileSync(path.join(root,'scripts/apply-native-career-sections.py'),'utf8');
for(const field of ['position:index+1','played:row.p','wins:row.w','draws:row.d','losses:row.l','goalsFor:row.gf','goalsAgainst:row.ga','points:row.pts','zone:zoneForPosition(comp,index+1,row.name)','region:comp.region']) {
 assert.ok(careerGenerator.includes(field),'native competition-detail snapshot must include structured field '+field);
}
assert.ok(html.includes("registeredCountries=new Set(globalClubDirectory().map(club=>String(club.country||'').trim())"),'country selector must use registered club countries');
assert.ok(html.includes("scope:inferredScope,region,competitionType:c.type"),'competition snapshots must carry the metadata consumed by the native country selector');
assert.ok(html.includes("scope:'country',region:country,competitionType:'country'"),'all registered countries must be included even if competition coverage is sparse');
console.log('Native competition experience contract passed: structured stats, zone colors, compact layout and back handling.');
