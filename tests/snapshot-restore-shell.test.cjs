'use strict';
const fs=require('fs'),path=require('path'),root=process.argv[2];
const html=fs.readFileSync(path.join(root,'pwa/index.html'),'utf8');
const api=html.match(/const api=\{([\s\S]*?)\};/);
if(!api)throw Error('FutverseShell API missing');
if(!api[1].includes('restoreStorageSnapshot:(raw,backup,confirmed)=>window.FutverseSnapshotRestore.restore(raw,localStorage,backup,confirmed)'))throw Error('Restore API not wired to real localStorage');
if(!html.includes('function restore(raw,storage,createEmergencyBackup,confirmed)'))throw Error('Restore transaction module not embedded');
if(!html.includes('ROLLBACK_FAILED')||!html.includes('BACKUP_NOT_SAVED'))throw Error('Fail-safe transaction outcomes missing');
console.log('PASS snapshot restore shell integration: native/PWA API requires explicit confirmation and external backup callback.');
