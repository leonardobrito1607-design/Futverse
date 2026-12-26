const fs=require('fs'),path=require('path'),root=process.argv[2];
const html=fs.readFileSync(path.join(root,'pwa/index.html'),'utf8');
for(const [ok,msg] of [
 [html.includes('const api={'),'FutverseShell API missing'],
 [html.includes('previewStorageSnapshot:raw=>window.FutverseSnapshotRestore.preview(raw)'),'Read-only snapshot preview API missing'],
 [html.includes('restoreStorageSnapshot:async(raw,backup,confirmed)=>{const result=await window.FutverseSnapshotRestore.restore(raw,localStorage,backup,confirmed);'),'Restore API missing'],
 [html.includes('window.__FUTVERSE_STORAGE_WRITE_LOCKED__=true;storageUsable=false;'),'Critical rollback must lock persistence'],
 [html.includes('window.__FUTVERSE_STORAGE_RESTORE_IN_PROGRESS__=true;try{const result=await window.FutverseSnapshotRestore.restore(raw,localStorage,backup,confirmed);'),'Restore must hold a transaction lock while awaiting external backup'],
 [html.includes("code:'RESTORE_IN_PROGRESS'"),'Concurrent restore requests must be rejected'],
 [html.includes('global.__FUTVERSE_STORAGE_RESTORE_IN_PROGRESS__===true'),'Normal persistence must be blocked while restore is pending'],
 [html.includes('finally{window.__FUTVERSE_STORAGE_RESTORE_IN_PROGRESS__=false;}'),'Temporary restore lock must always be released'],
 [html.includes('function preview(raw)'),'Snapshot preview module missing'],
 [html.includes('})(typeof globalThis!=="undefined"?globalThis:this);\\n\\n  const api={')===false && html.includes('})(typeof globalThis!=="undefined"?globalThis:this);\n\n  const api={'),'Snapshot module must be separated from shell API by real newline'],
 [html.includes('ROLLBACK_FAILED'),'Critical rollback status missing'],
 [html.includes('BACKUP_NOT_SAVED'),'External backup gate missing'],
 [html.includes('global.__FUTVERSE_STORAGE_WRITE_LOCKED__===true'),'Persist must honor critical lock']
]) if(!ok) throw Error(msg);
console.log('PASS snapshot restore shell integration, read-only preview, and critical persistence lock.');
