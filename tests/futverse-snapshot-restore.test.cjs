'use strict';
const assert=require('node:assert/strict');
const {validate,preview,restore}=require('../scripts/futverse-snapshot-restore.js');
const snapshot=entries=>JSON.stringify({schema:'futverse-storage-snapshot',version:1,createdAt:'2026-12-26T12:00:00Z',entries:entries.map(([key,value])=>({key,value}))});
class MemoryStorage{
 constructor(entries=[]){this.map=new Map(entries);this.failSetAt=0;this.setCalls=0;this.failClearAt=0;this.clearCalls=0;this.failRead=false;this.failGetAt=0;this.getCalls=0;this.silentSetAt=0;}
 get length(){return this.map.size;}
 key(i){return [...this.map.keys()][i]??null;}
 getItem(k){this.getCalls++;if(this.failRead||this.failGetAt===this.getCalls)throw Error('read');return this.map.has(k)?this.map.get(k):null;}
 setItem(k,v){this.setCalls++;if(this.failSetAt===this.setCalls)throw Error('write');if(this.silentSetAt===this.setCalls)return;this.map.set(k,String(v));}
 clear(){this.clearCalls++;if(this.failClearAt===this.clearCalls)throw Error('clear');this.map.clear();}
 entries(){return [...this.map.entries()];}
}
(async()=>{
 const original=[['footballUniverse2027',' { "formatVersion":19 } '],['unknown-extension','keep me'],['unicode-extension','São Paulo ⚽']];
 const target=[['footballUniverse2027','{"state":{"season":2028}}'],['futverseCareerSlotV1_second','{"state":{"season":2029}}'],['futverseCareerSlotsMetaV1','{"principal":{"name":"New"}}']];
 const rawTarget=snapshot(target);
 const p=preview(rawTarget);
 assert.equal(p.ok,true);assert.equal(p.summary.entryCount,3);assert.equal(p.summary.saveKeyCount,2);
 assert.equal(p.summary.metadataKeyCount,1);assert.equal(p.summary.unknownKeyCount,0);
 assert.equal(p.summary.replacesEntireLocalStorage,true);
 assert.equal(preview(snapshot([['unknown-extension','opaque']])).summary.unknownKeyCount,1);
 assert.equal(preview('{broken').code,'INVALID_JSON');
 assert.equal(validate(snapshot([])).ok,true,'Empty snapshot remains valid as a format; UI must explain full replacement.');
 let s=new MemoryStorage(original);
 assert.equal((await restore(rawTarget,s,async()=>true,false)).code,'NOT_CONFIRMED');
 assert.deepEqual(s.entries(),original);
 assert.equal((await restore('{bad',s,async()=>true,true)).code,'INVALID_JSON');
 assert.deepEqual(s.entries(),original);
 assert.equal((await restore(rawTarget,s,async()=>false,true)).code,'BACKUP_NOT_SAVED');
 assert.deepEqual(s.entries(),original);
 let backupText='';
 const success=await restore(rawTarget,s,async raw=>{backupText=raw;return true},true);
 assert.equal(success.ok,true);assert.deepEqual(s.entries(),target);
 const backup=validate(backupText);assert.equal(backup.ok,true);assert.deepEqual(backup.snapshot.entries,original.map(([key,value])=>({key,value})));
 s=new MemoryStorage(original);s.failSetAt=2;
 const failed=await restore(rawTarget,s,async()=>true,true);
 assert.equal(failed.code,'RESTORE_ROLLED_BACK');assert.deepEqual(s.entries(),original);
 s=new MemoryStorage(original);s.failClearAt=1;
 assert.equal((await restore(rawTarget,s,async()=>true,true)).code,'RESTORE_ROLLED_BACK');assert.deepEqual(s.entries(),original);
 s=new MemoryStorage(original);s.failRead=true;
 assert.equal((await restore(rawTarget,s,async()=>true,true)).code,'BACKUP_READ_FAILED');
 s=new MemoryStorage([['k'.repeat(1025),'value']]);
 const longKey=await restore(rawTarget,s,async()=>true,true);
 assert.equal(longKey.code,'EMERGENCY_BACKUP_TOO_LARGE');
 assert.equal(s.clearCalls,0,'Overlong current key must abort before mutation');
 s=new MemoryStorage([['oversized','x'.repeat(16*1024*1024+1)]]);
 const oversized=await restore(rawTarget,s,async()=>true,true);
 assert.equal(oversized.code,'EMERGENCY_BACKUP_TOO_LARGE');
 assert.equal(s.clearCalls,0,'Oversized current storage must abort before mutation');
 s={length:50001,key:()=>null,getItem:()=>null,clear(){throw Error('must not clear')},setItem(){throw Error('must not write')}};
 assert.equal((await restore(rawTarget,s,async()=>true,true)).code,'EMERGENCY_BACKUP_TOO_LARGE');
 s=new MemoryStorage(original);s.silentSetAt=2;
 const silentWrite=await restore(rawTarget,s,async()=>true,true);
 assert.equal(silentWrite.code,'RESTORE_ROLLED_BACK','A storage write silently ignored must be detected');
 assert.deepEqual(s.entries(),original,'Silent write mismatch must restore original values');
 s=new MemoryStorage(original);s.failGetAt=original.length+1;
 const verifyReadFailure=await restore(rawTarget,s,async()=>true,true);
 assert.equal(verifyReadFailure.code,'RESTORE_ROLLED_BACK','Read-back verification failure must roll back');
 assert.deepEqual(s.entries(),original,'Read-back failure must restore every original byte');
 s=new MemoryStorage(original);s.failSetAt=2;s.failGetAt=original.length+1;
 const rollbackReadFailure=await restore(rawTarget,s,async()=>true,true);
 assert.equal(rollbackReadFailure.code,'ROLLBACK_FAILED','A rollback whose read-back cannot be verified must be reported as critical');
 s=new MemoryStorage(original);s.failSetAt=2;s.failClearAt=2;
 assert.equal((await restore(rawTarget,s,async()=>true,true)).code,'ROLLBACK_FAILED');
 console.log('PASS snapshot restore transaction: preview, confirmation, validation, external backup gate, replacement, exact verification, rollback and critical rollback reporting.');
})().catch(e=>{console.error(e);process.exitCode=1});
