'use strict';
const fs=require('node:fs'),path=require('node:path');
const normalize=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().toLowerCase().replace(/[^a-z0-9]+/g,' ');
function validate({projectRoot,registryPath,snapshotPath,coachingPath}){
 const root=path.resolve(projectRoot||path.join(__dirname,'..'));
 const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
 const registry=read(registryPath||path.join(root,'data/rosters/sources-2027.json'));
 const snapshot=read(snapshotPath||path.join(root,'data/rosters/snapshots/2026-27/cbf-serie-a-preseason-official-page-snapshots.json'));
 const sourceMap=new Map(registry.sources.map(s=>[s.sourceId,s]));
 const seen=new Set(),identityGroups=new Map(),issues=[],records=[];
 for(const record of snapshot.records){
  const key=record.sourceRecordId;
  if(!key||seen.has(key))issues.push({severity:'error',record:key||null,issue:'missing_or_duplicate_source_record_id'});
  seen.add(key);
  const source=sourceMap.get(record.sourceId);
  if(!source)issues.push({severity:'error',record:key,issue:'source_id_not_in_registry'});
  else if(source.url!==record.sourceUrl)issues.push({severity:'error',record:key,issue:'source_url_mismatch'});
  if(!record.playerDisplayName)issues.push({severity:'error',record:key,issue:'missing_display_name'});
  if(!record.snapshotDate||!record.snapshotSeason)issues.push({severity:'error',record:key,issue:'missing_snapshot_date_or_season'});
  const identityKey=normalize(record.officialClubName)+'|'+normalize(record.playerDisplayName);
  if(!identityGroups.has(identityKey))identityGroups.set(identityKey,[]);
  identityGroups.get(identityKey).push(key);
  const eligible=!!(
   record.clubCanonicalId &&
   record.playerCanonicalId &&
   record.playerFullName &&
   record.recordStatus==='verified_for_engine_import' &&
   record.importStatus==='approved_for_engine' &&
   source && source.confidence==='primary'
  );
  records.push({sourceRecordId:key,officialClubName:record.officialClubName,playerDisplayName:record.playerDisplayName,eligibleForEngineImport:eligible,blockers:[
   ...(!record.clubCanonicalId?['club_canonical_id_unresolved']:[]),
   ...(!record.playerCanonicalId?['player_canonical_id_unresolved']:[]),
   ...(!record.playerFullName?['full_player_identity_unconfirmed']:[]),
   ...(record.recordStatus!=='verified_for_engine_import'?['record_not_verified_for_engine']:[]),
   ...(record.importStatus!=='approved_for_engine'?['import_not_approved']:[]),
   ...(!source||source.confidence!=='primary'?['primary_source_not_verified']:[])
  ]});
 }
 const duplicates=[...identityGroups.entries()].filter(([,ids])=>ids.length>1).map(([key,ids])=>({key,sourceRecordIds:ids}));
 const resolvedCoachingPath=coachingPath||path.join(root,'data/rosters/coaching-staff-snapshots/2027/preseason-official-announcements.json');
 const coaching=fs.existsSync(resolvedCoachingPath)?read(resolvedCoachingPath):null;
 const coachingCount=(coaching?.snapshots||[]).reduce((n,s)=>n+1+(s.staffMembers||[]).length+(s.technicalCoordinator?1:0),0);
 return {
  schemaVersion:1,generatedAt:new Date().toISOString(),
  privacy:{networkRequests:false,privateSavesRead:false,secretsRead:false,localStorageAccessed:false},
  snapshot:{path:path.relative(root,snapshotPath||path.join(root,'data/rosters/snapshots/2026-27/cbf-serie-a-preseason-official-page-snapshots.json')),clubs:snapshot.teams.length,observedPlayerRecords:records.length},
  summary:{
   registeredSources:registry.sources.length,
   observedPlayerRecords:records.length,
   verifiedForEngineImport:records.filter(r=>r.eligibleForEngineImport).length,
   blockedPendingIdentity:records.filter(r=>!r.eligibleForEngineImport).length,
   duplicateNameGroups:duplicates.length,
   hardDataIssues:issues.length,
   coachingSnapshots:coaching?.snapshots?.length||0,
   coachingPeopleObserved:coachingCount
  },
  importPolicy:{
   requireClubCanonicalId:true,requirePlayerCanonicalId:true,requireFullPlayerIdentity:true,
   requireVerifiedRecordStatus:true,requireExplicitApproval:true,autoMergeByDisplayName:false,
   autoImportEnabled:false
  },
  blockers:records.filter(r=>!r.eligibleForEngineImport).map(r=>({sourceRecordId:r.sourceRecordId,officialClubName:r.officialClubName,playerDisplayName:r.playerDisplayName,blockers:r.blockers})),
  duplicateNameGroups:duplicates,
  issues,
  records
 };
}
function main(){
 const args=process.argv.slice(2),arg=k=>{const i=args.indexOf(k);return i<0?null:args[i+1];};
 const root=path.resolve(arg('--project-root')||path.join(__dirname,'..'));
 const out=path.resolve(arg('--out')||path.join(root,'data/rosters/import-validation-report.json'));
 const report=validate({
  projectRoot:root,
  registryPath:path.resolve(root,'data/rosters/sources-2027.json'),
  snapshotPath:path.resolve(root,'data/rosters/snapshots/2026-27/cbf-serie-a-preseason-official-page-snapshots.json'),
  coachingPath:path.resolve(root,'data/rosters/coaching-staff-snapshots/2027/preseason-official-announcements.json')
 });
 fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 console.log(JSON.stringify({ok:report.summary.hardDataIssues===0,summary:report.summary,policy:report.importPolicy},null,2));
 if(report.summary.hardDataIssues>0)process.exitCode=1;
}
if(require.main===module)main();
module.exports={validate,normalize};
