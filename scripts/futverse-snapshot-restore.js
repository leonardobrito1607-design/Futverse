'use strict';
(function(root){
  const LIMITS={maxBytes:64*1024*1024,maxEntries:50000,maxKeyLength:1024,maxValueLength:16*1024*1024};
  const LEGACY_SAVE_KEY='footballUniverse2027';
  const SLOT_PREFIX='futverseCareerSlotV1_';
  const META_KEYS=new Set(['futverseCareerSlotsMetaV1','futverseActiveCareerSlotV1','futverseEnterCareerV1']);
  function byteLength(value){return typeof TextEncoder!=='undefined'?new TextEncoder().encode(value).length:(typeof Buffer!=='undefined'?Buffer.byteLength(value,'utf8'):value.length);}
  function validate(raw){
    const fail=(code,message)=>({ok:false,code,message});
    if(typeof raw!=="string")return fail("NOT_TEXT","O arquivo precisa ser texto JSON.");
    if(byteLength(raw)>LIMITS.maxBytes)return fail("TOO_LARGE","O backup excede o limite permitido.");
    let x;try{x=JSON.parse(raw)}catch(_){return fail("INVALID_JSON","O arquivo não contém JSON válido.");}
    if(!x||typeof x!=="object"||Array.isArray(x))return fail("INVALID_ENVELOPE","Envelope inválido.");
    if(x.schema!=="futverse-storage-snapshot")return fail("UNKNOWN_SCHEMA","Este não é um backup completo do Futverse.");
    if(x.version!==1)return fail("UNKNOWN_VERSION","Versão de backup incompatível.");
    if(typeof x.createdAt!=="string"||!x.createdAt.trim())return fail("INVALID_DATE","Data do backup inválida.");
    if(!Array.isArray(x.entries))return fail("INVALID_ENTRIES","Lista de dados ausente.");
    if(x.entries.length>LIMITS.maxEntries)return fail("TOO_MANY_ENTRIES","Muitos registros no backup.");
    const seen=new Set(),entries=[];let total=0;
    for(let i=0;i<x.entries.length;i++){
      const e=x.entries[i];
      if(!e||typeof e!=="object"||Array.isArray(e))return fail("INVALID_ENTRY","Registro inválido na posição "+i+".");
      if(typeof e.key!=="string"||!e.key.trim()||e.key.length>LIMITS.maxKeyLength)return fail("INVALID_KEY","Chave inválida na posição "+i+".");
      if(seen.has(e.key))return fail("DUPLICATE_KEY","Chave duplicada: "+e.key+".");
      if(typeof e.value!=="string")return fail("INVALID_VALUE","Valor inválido na chave "+e.key+".");
      if(e.value.length>LIMITS.maxValueLength)return fail("VALUE_TOO_LARGE","Valor muito grande na chave "+e.key+".");
      total+=byteLength(e.value);if(total>LIMITS.maxBytes)return fail("TOTAL_VALUES_TOO_LARGE","Dados excedem o limite.");
      seen.add(e.key);entries.push({key:e.key,value:e.value});
    }
    return {ok:true,snapshot:{schema:x.schema,version:x.version,createdAt:x.createdAt,entries}};
  }
  function preview(raw){
    const checked=validate(raw);
    if(!checked.ok)return checked;
    const keys=checked.snapshot.entries.map(e=>e.key);
    const saveKeyCount=keys.filter(k=>k===LEGACY_SAVE_KEY||k.startsWith(SLOT_PREFIX)).length;
    const metadataKeyCount=keys.filter(k=>META_KEYS.has(k)).length;
    const known=new Set([LEGACY_SAVE_KEY,...META_KEYS]);
    const unknownKeyCount=keys.filter(k=>!known.has(k)&&!k.startsWith(SLOT_PREFIX)).length;
    return {ok:true,summary:{
      createdAt:checked.snapshot.createdAt,
      entryCount:keys.length,
      saveKeyCount,
      metadataKeyCount,
      unknownKeyCount,
      rawBytes:byteLength(raw),
      replacesEntireLocalStorage:true
    }};
  }
  function capture(storage){
    const entries=[];let totalBytes=0;
    if(storage.length>LIMITS.maxEntries)throw Object.assign(new Error("Muitos registros no armazenamento atual."),{code:"EMERGENCY_BACKUP_TOO_LARGE"});
    for(let i=0;i<storage.length;i++){
      const key=storage.key(i);if(typeof key!=="string")throw new Error("Falha ao enumerar armazenamento.");
      if(!key.trim()||key.length>LIMITS.maxKeyLength)throw Object.assign(new Error("Chave atual fora do limite seguro."),{code:"EMERGENCY_BACKUP_TOO_LARGE"});
      const value=storage.getItem(key);if(typeof value!=="string")throw new Error("Falha ao ler a chave "+key+".");
      if(value.length>LIMITS.maxValueLength)throw Object.assign(new Error("Valor atual fora do limite seguro."),{code:"EMERGENCY_BACKUP_TOO_LARGE"});
      totalBytes+=byteLength(key)+byteLength(value);
      if(totalBytes>LIMITS.maxBytes)throw Object.assign(new Error("Dados atuais excedem o limite seguro."),{code:"EMERGENCY_BACKUP_TOO_LARGE"});
      entries.push({key,value});
    }
    return entries;
  }
  function equalStorage(storage,entries){
    if(storage.length!==entries.length)return false;
    for(const e of entries)if(storage.getItem(e.key)!==e.value)return false;
    return true;
  }
  async function restore(raw,storage,createEmergencyBackup,confirmed){
    if(confirmed!==true)return {ok:false,code:"NOT_CONFIRMED",message:"A restauração exige confirmação explícita."};
    const checked=validate(raw);if(!checked.ok)return checked;
    if(!storage||typeof storage.clear!=="function"||typeof storage.setItem!=="function"||typeof storage.getItem!=="function"||typeof storage.key!=="function")
      return {ok:false,code:"STORAGE_UNAVAILABLE",message:"Armazenamento indisponível."};
    let previous;
    try{previous=capture(storage)}catch(e){if(e&&e.code==="EMERGENCY_BACKUP_TOO_LARGE")return {ok:false,code:"EMERGENCY_BACKUP_TOO_LARGE",message:"Os dados atuais excedem os limites do backup de segurança. Nada foi alterado."};return {ok:false,code:"BACKUP_READ_FAILED",message:"Não foi possível ler todos os dados atuais. Nada foi alterado."};}
    const emergencyRaw=JSON.stringify({schema:"futverse-storage-snapshot",version:1,createdAt:new Date().toISOString(),entries:previous});
    if(!validate(emergencyRaw).ok)return {ok:false,code:"EMERGENCY_BACKUP_TOO_LARGE",message:"Os dados atuais excedem o limite de backup seguro. Nada foi alterado."};
    if(typeof createEmergencyBackup!=="function")return {ok:false,code:"BACKUP_REQUIRED",message:"É obrigatório salvar um backup de segurança externo antes de restaurar."};
    let backupOk=false;
    try{backupOk=(await createEmergencyBackup(emergencyRaw))===true}catch(_){backupOk=false}
    if(!backupOk)return {ok:false,code:"BACKUP_NOT_SAVED",message:"O backup de segurança não foi confirmado. Nada foi alterado."};
    try{
      storage.clear();
      for(const e of checked.snapshot.entries)storage.setItem(e.key,e.value);
      if(!equalStorage(storage,checked.snapshot.entries))throw new Error("A conferência após a gravação falhou.");
      return {ok:true,code:"RESTORED",entryCount:checked.snapshot.entries.length};
    }catch(error){
      try{
        storage.clear();
        for(const e of previous)storage.setItem(e.key,e.value);
        if(!equalStorage(storage,previous))throw new Error("A conferência do rollback falhou.");
        return {ok:false,code:"RESTORE_ROLLED_BACK",message:"A restauração falhou; os dados anteriores foram recuperados."};
      }catch(rollbackError){
        return {ok:false,code:"ROLLBACK_FAILED",message:"Falha crítica: não foi possível confirmar a recuperação automática. Preserve o backup externo antes de fechar o aplicativo."};
      }
    }
  }
  const api={validate,preview,restore};
  root.FutverseSnapshotRestore=api;
  if(typeof module!=="undefined"&&module.exports)module.exports=api;
})(typeof globalThis!=="undefined"?globalThis:this);
