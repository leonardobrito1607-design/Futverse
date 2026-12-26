const fs=require('fs'),path=require('path'),root=process.argv[2];
const html=fs.readFileSync(path.join(root,'pwa/index.html'),'utf8');
for(const [ok,msg] of [
 [html.includes('const api={'),'FutverseShell API missing'],
 [html.includes('previewStorageSnapshot:raw=>window.FutverseSnapshotRestore.preview(raw)'),'Read-only snapshot preview API missing'],
 [html.includes('restoreStorageSnapshot:async(raw,backup,confirmed)=>{const result=await window.FutverseSnapshotRestore.restore(raw,localStorage,backup,confirmed);'),'Restore API missing'],
 [html.includes('window.__FUTVERSE_STORAGE_WRITE_LOCKED__=true;storageUsable=false;'),'Critical rollback must lock persistence'],
 [html.includes('function preview(raw)'),'Snapshot preview module missing'],
 [html.includes('})(typeof globalThis!==\"undefined\"?globalThis:this);\\n\\n  const api={')===false && html.includes('})(typeof globalThis!==\"undefined\"?globalThis:this);\\n\\n  const api={'),'Snapshot module must be separated from shell API by real line breaks'],
 [html.includes('ROLLBACK_FAILED'),'Critical rollback status missing'],
 [html.includes('BACKUP_NOT_SAVED'),'External backup gate missing'],
 [html.includes('global.__FUTVERSE_STORAGE_WRITE_LOCKED__===true'),'Persist must honor critical lock']
]) if(!ok) throw Error(msg);
console.log('PASS snapshot restore shell integration, read-only preview, and critical persistence lock.');
