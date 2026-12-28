'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const sha256=b=>crypto.createHash('sha256').update(b).digest('hex');
const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'');
function pngSize(b){return b.length>=24&&b.toString('hex',0,8)==='89504e470d0a1a0a'?{width:b.readUInt32BE(16),height:b.readUInt32BE(20)}:null;}
function loadApi(indexPath){
 const html=fs.readFileSync(indexPath,'utf8');
 const scripts=[...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script\s*>/gi)];
 const source=scripts.map(x=>x[1]).find(x=>x.includes('const DB =')&&x.includes('const API={'));
 if(!source)throw new Error('Futverse inline DB/API script not found');
 const module={exports:{}};
 return new Function('module','exports',source+'\n;return module.exports;')(module,module.exports);
}
function audit(projectRoot){
 const pwa=path.join(projectRoot,'pwa'),indexPath=path.join(pwa,'index.html'),registryPath=path.join(pwa,'local-fallback-art-registry.json');
 if(!fs.existsSync(indexPath)||!fs.existsSync(registryPath))throw new Error('PWA index or fallback art registry missing');
 const api=loadApi(indexPath),registry=JSON.parse(fs.readFileSync(registryPath,'utf8'));
 const diag=api.getLogoDiagnostics(),details=api.getLogoAuditDetails(),directory=api.getClubDirectory();
 const aliasMap=new Map();
 for(const c of details.clubLookups){const k=norm(c.name);if(!aliasMap.has(k))aliasMap.set(k,[]);aliasMap.get(k).push(c.name);}
 const aliases=[...aliasMap.entries()].filter(([,v])=>new Set(v).size>1).map(([normalizedName,names])=>({normalizedName,names:[...new Set(names)].sort()}));
 const clubFallbacks=Object.entries(registry.clubs||{}),stateFallbacks=Object.entries(registry.states||{});
 const hashes=new Map(),files=[];
 for(const [key,rel] of [...clubFallbacks,...stateFallbacks]){
  const file=path.join(pwa,rel);
  if(!fs.existsSync(file)){files.push({key,path:rel,exists:false,official:false});continue;}
  const b=fs.readFileSync(file),hash=sha256(b),size=pngSize(b);
  if(!hashes.has(hash))hashes.set(hash,[]);
  hashes.get(hash).push(rel);
  files.push({key,path:rel,exists:true,official:false,sha256:hash,dimensions:size,bytes:b.length});
 }
 const duplicateGroups=[...hashes.entries()].filter(([,v])=>v.length>1).map(([sha,paths])=>({sha256:sha,count:paths.length,paths:paths.sort()}));
 const clubs=details.clubLookups.map(c=>{
  let url='';try{url=api.logoForClub(c.name)||'';}catch(_){}
  let host=null;try{if(url)host=new URL(url).hostname;}catch(_){}
  return {displayName:c.name,country:c.country||null,normalizedName:norm(c.name),catalogSlug:c.catalogSlug||null,hasConfiguredImageOrBackup:!!c.hasStatic,primaryUrl:url||null,primaryHost:host,sharedParentBadge:!!c.hasParent,localFallback:registry.clubs?.[norm(c.name)]||null,fallbackOfficial:false,rightsStatus:'not_independently_verified'};
 });
 const hostCounts={};for(const c of clubs)if(c.primaryHost)hostCounts[c.primaryHost]=(hostCounts[c.primaryHost]||0)+1;
 const competitions=details.competitions.map(c=>{let host=null;try{if(c.source)host=new URL(c.source).hostname;}catch(_){}return{id:c.id,name:c.name,url:c.source||null,host,externalConfigured:!!c.external,fallbackAvailable:!!c.localFallback,rightsStatus:c.source?'not_independently_verified':'not_applicable'};});
 const states=details.stateCompetitionMarks.map(s=>({id:s.id,name:s.name,status:s.status||'unclassified',url:s.source||null,sourceConfigured:!!s.image,localFallback:registry.states?.[s.id]||null,rightsStatus:'not_independently_verified'}));
 return {
  schemaVersion:1,generatedAt:new Date().toISOString(),
  source:{path:'pwa/index.html',sha256:sha256(fs.readFileSync(indexPath))},
  privacy:{networkRequests:false,remoteImagesDownloaded:false,privateSavesRead:false,secretsRead:false},
  policy:{localFallbackArtIsOfficial:false,remoteUrlIsProofOfVisualMatch:false,redistributionRightsAutomaticallyGranted:false},
  summary:{
   competitionEntries:diag.competitionEntries,rawUniqueClubLookupNames:diag.realClubs,normalizedClubDirectoryNames:directory.length,
   normalizedAliasCollisionGroups:aliases.length,clubLogoNameMappings:diag.clubLogoSourceMappings,
   clubsWithConfiguredImageOrBackup:diag.clubsWithConfiguredImage,clubsWithoutConfiguredImageOrBackup:diag.missingClubs.length,
   primaryClubUrls:clubs.filter(c=>c.primaryUrl).length,primaryClubUrlHosts:hostCounts,
   pngSuffixConfiguredCount:diag.clubsWithPng,nonPngSuffixConfiguredCount:diag.clubsWithNonPngImage,sharedParentBadgeClubs:diag.sharedParentBadgeClubs,
   localClubFallbackPngs:clubFallbacks.length,localStateFallbackPngs:stateFallbacks.length,
   localFallbackRegistryOfficial:registry.official===true,localFallbackFiles:files.length,missingFallbackFiles:files.filter(x=>!x.exists).length,
   uniqueFallbackFileHashes:hashes.size,duplicateHashGroups:duplicateGroups.length,duplicateExtraFiles:duplicateGroups.reduce((n,g)=>n+g.count-1,0),
   competitions:diag.competitionTotal,competitionsWithExternalSource:diag.competitionExternalImages,competitionsWithFallback:diag.competitionFallbackEmblems,
   stateCompetitions:diag.stateCompetitionsTotal,stateMarksWithConfiguredImage:diag.stateOfficialImageMarks,stateWithoutConfirmedImage:diag.stateWithoutConfirmedImage,
   externalRights:'not_independently_verified'
  },
  normalizedAliasGroups:aliases,
  findings:[
   {severity:'critical',id:'CLUB-LOOKUP-USES-NAMES-NOT-CANONICAL-IDS',evidence:'The image lookup catalogue is display-name based; two normalized aliases collapse in the directory.',impact:'Homonyms and aliases can resolve to the wrong badge.',recommendation:'Introduce canonical club IDs with country/association namespace and an explicit alias registry.'},
   {severity:'high',id:'LOCAL-PLACEHOLDERS-NOT-OFFICIAL',evidence:'Registry kind='+registry.kind+'; official='+registry.official+'; '+clubFallbacks.length+' club and '+stateFallbacks.length+' state PNG placeholders.',impact:'Fallback art may be mistaken for official identity.',recommendation:'Keep fallbacks labelled as generated placeholder art; never count as official crest coverage.'},
   {severity:'high',id:'REMOTE-ASSET-RIGHTS-UNVERIFIED',evidence:diag.clubsWithConfiguredImage+' club image/backup mappings and '+diag.competitionExternalImages+' competition image mappings.',impact:'A public URL does not grant redistribution rights.',recommendation:'Record license/permission per asset and avoid bundling until confirmed.'},
   {severity:'high',id:'REMOTE-ASSET-VISUAL-MATCH-UNVERIFIED',evidence:clubs.filter(c=>c.primaryUrl).length+' primary URLs can be resolved from code; no HTTP/image comparison was performed.',impact:'Links may be stale, blocked, wrong or outdated.',recommendation:'Use reviewed visual verification keyed by canonical IDs.'},
   {severity:'medium',id:'PARENT-BADGE-SHARING',evidence:diag.sharedParentBadgeClubs+' reserve/B/U23 teams explicitly reuse parent marks.',impact:'Can be valid institutional identity but not a unique team emblem.',recommendation:'Retain parent/child badge relationship and distinguish team from institution.'},
   {severity:'medium',id:'STATE-EMBLEM-CURRENTNESS-INCOMPLETE',evidence:diag.stateOfficialImageMarks+' image-backed marks and '+diag.stateWithoutConfirmedImage+' without confirmed image among '+diag.stateCompetitionsTotal+'.',impact:'Some records are historical, PDF-only, artwork or carry sponsor material.',recommendation:'Verify each 2027 federation mark and rights/terms before replacement.'},
   {severity:'medium',id:'COMPETITION-FALLBACK-AUTHENTICITY',evidence:diag.competitionExternalImages+' external source mappings and '+diag.competitionFallbackEmblems+' fallback emblems.',impact:'A visible fallback is not proof of official competition identity.',recommendation:'Separate official tournament logo metadata from generated UI fallback.'}
  ],
  clubs,competitions,stateCompetitions:states,localFallbackFiles:files,duplicateFallbackGroups:duplicateGroups
 };
}
function main(){
 const args=process.argv.slice(2),arg=k=>{const i=args.indexOf(k);return i<0?null:args[i+1];};
 const root=path.resolve(arg('--project-root')||process.cwd()),out=path.resolve(arg('--out')||path.join(root,'crest-assets-audit.json'));
 const report=audit(root);fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 console.log(JSON.stringify({ok:true,summary:report.summary,findings:report.findings.map(x=>({id:x.id,severity:x.severity}))},null,2));
}
if(require.main===module)main();
module.exports={audit,loadApi,sha256,pngSize};
