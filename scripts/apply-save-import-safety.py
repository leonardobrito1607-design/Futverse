#!/usr/bin/env python3
"""Guarded, idempotent hardening of V19 save-file import persistence."""
from pathlib import Path
import sys

path = Path(sys.argv[1] if len(sys.argv) > 1 else "pwa/index.html")
source = path.read_text(encoding="utf-8")
old = """  function importSaveFile(file){
    return new Promise((resolve,reject)=>{
      const reader=new FileReader();reader.onload=()=>{try{const info=restoreSaveData(JSON.parse(String(reader.result)));recoverySaveRaw=null;preserveExistingSave=false;persist();resolve(info);}catch(error){reject(error);}};reader.onerror=()=>reject(new Error('Não foi possível ler o arquivo.'));reader.readAsText(file);
    });
  }
"""
new = """  function importSaveFile(file){
    return new Promise((resolve,reject)=>{
      const reader=new FileReader();reader.onload=()=>{
        const raw=String(reader.result??'');
        const previous={state,competitions,globalClubDirectoryCache,migrationMessage,storageAvailable,recoverySaveRaw,preserveExistingSave};
        let info;
        try{info=restoreSaveData(JSON.parse(raw));}
        catch(error){reject(error);return;}
        if(!persist()){
          state=previous.state;competitions=previous.competitions;globalClubDirectoryCache=previous.globalClubDirectoryCache;
          migrationMessage=previous.migrationMessage;recoverySaveRaw=raw;preserveExistingSave=true;storageAvailable=false;
          reject(new Error('O save foi validado, mas não pôde ser gravado. O arquivo importado foi preservado para exportação e a carreira anterior foi restaurada em memória.'));
          return;
        }
        recoverySaveRaw=null;preserveExistingSave=false;resolve(info);
      };
      reader.onerror=()=>reject(new Error('Não foi possível ler o arquivo.'));
      reader.readAsText(file);
    });
  }
"""
if new in source:
    print("Save-import safety patch already applied.")
elif old in source:
    source = source.replace(old, new)
    path.write_text(source, encoding="utf-8")
    print("Applied save-import safety patch.")
else:
    raise SystemExit(f"Refusing to modify unrecognized importSaveFile implementation: {path}")

old_persist = """  function persist(){
    if(preserveExistingSave){storageAvailable=false;return false;}
    try{global.localStorage.setItem(STORAGE_KEY,JSON.stringify(serializeSave()));storageAvailable=true;global.FutverseShell?.syncCurrentSave?.(state);return true;}
    catch(error){storageAvailable=false;return false;}
  }
"""
new_persist = """  function persist(){
    if(preserveExistingSave){storageAvailable=false;return false;}
    try{global.localStorage.setItem(STORAGE_KEY,JSON.stringify(serializeSave()));storageAvailable=true;}
    catch(error){storageAvailable=false;return false;}
    try{global.FutverseShell?.syncCurrentSave?.(state);}
    catch(error){console.warn('Futverse save metadata sync failed after data commit.',error);}
    return true;
  }
"""
if new_persist in source:
    print("Save persistence commit-boundary guard already applied.")
elif old_persist in source:
    source = source.replace(old_persist, new_persist)
    path.write_text(source, encoding="utf-8")
    print("Applied save persistence commit-boundary guard.")
else:
    raise SystemExit(f"Refusing to modify unrecognized persist() implementation: {path}")
