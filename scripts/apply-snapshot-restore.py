#!/usr/bin/env python3
"""Integrate guarded snapshot preview and restore into the PWA/Android shell."""
from pathlib import Path
import sys

project = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
module = Path(__file__).with_name("futverse-snapshot-restore.js").read_text(encoding="utf-8")
html = project / "pwa/index.html"
source = html.read_text(encoding="utf-8")
api_anchor = "  const api={getActiveId:activeId,"
if "function preview(raw)" not in source:
    if source.count(api_anchor) != 1:
        raise SystemExit("Refusing unrecognized FutverseShell API insertion point")
    source = source.replace(api_anchor, module + "\n" + api_anchor, 1)
if "previewStorageSnapshot:" not in source:
    if source.count(api_anchor) != 1:
        raise SystemExit("Refusing unrecognized snapshot preview insertion point")
    source = source.replace(api_anchor, api_anchor + "previewStorageSnapshot:raw=>window.FutverseSnapshotRestore.preview(raw),", 1)
if "__FUTVERSE_STORAGE_RESTORE_IN_PROGRESS__===true)return" not in source:
    if source.count(api_anchor) != 1:
        raise SystemExit("Refusing unrecognized FutverseShell API for restore wrapper")
    api_start = source.index(api_anchor)
    api_end = source.index("};", api_start)
    guarded_restore = "restoreStorageSnapshot:async(raw,backup,confirmed)=>{if(window.__FUTVERSE_STORAGE_RESTORE_IN_PROGRESS__===true)return {ok:false,code:'RESTORE_IN_PROGRESS',message:'Já existe uma restauração em andamento.'};window.__FUTVERSE_STORAGE_RESTORE_IN_PROGRESS__=true;try{const result=await window.FutverseSnapshotRestore.restore(raw,localStorage,backup,confirmed);if(result&&result.code==='ROLLBACK_FAILED'){window.__FUTVERSE_STORAGE_WRITE_LOCKED__=true;storageUsable=false;}return result;}finally{window.__FUTVERSE_STORAGE_RESTORE_IN_PROGRESS__=false;}}"
    source = source[:api_end] + "," + guarded_restore + source[api_end:]
lock_new = "if(preserveExistingSave||global.__FUTVERSE_STORAGE_WRITE_LOCKED__===true||global.__FUTVERSE_STORAGE_RESTORE_IN_PROGRESS__===true){storageAvailable=false;return false;}"
lock_old = "if(preserveExistingSave||global.__FUTVERSE_STORAGE_WRITE_LOCKED__===true){storageAvailable=false;return false;}"
lock_base = "if(preserveExistingSave){storageAvailable=false;return false;}"
if lock_new not in source:
    if source.count(lock_old) == 1:
        source = source.replace(lock_old, lock_new, 1)
    elif source.count(lock_base) == 1:
        source = source.replace(lock_base, lock_new, 1)
    else:
        raise SystemExit("Refusing unrecognized persist() lock insertion point")
html.write_text(source, encoding="utf-8")
print("Integrated read-only snapshot preview, serialized restore API, and guarded persistence into PWA shell.")
