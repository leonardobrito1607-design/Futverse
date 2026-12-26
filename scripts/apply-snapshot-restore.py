#!/usr/bin/env python3
"""Integrate guarded snapshot preview and restore into the PWA/Android shell."""
from pathlib import Path
import sys

project = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
module = Path(__file__).with_name("futverse-snapshot-restore.js").read_text(encoding="utf-8")
html = project / "pwa/index.html"
source = html.read_text(encoding="utf-8")
api_anchor = "  const api={"
if "restoreStorageSnapshot:" not in source:
    if source.count(api_anchor) != 1:
        raise SystemExit("Refusing unrecognized FutverseShell API insertion point")
    api_start = source.index(api_anchor)
    source = source[:api_start] + module + "\\n" + source[api_start:]
    source = source.replace(api_anchor, api_anchor + "previewStorageSnapshot:raw=>window.FutverseSnapshotRestore.preview(raw),restoreStorageSnapshot:async(raw,backup,confirmed)=>{const result=await window.FutverseSnapshotRestore.restore(raw,localStorage,backup,confirmed);if(result&&result.code==='ROLLBACK_FAILED'){window.__FUTVERSE_STORAGE_WRITE_LOCKED__=true;storageUsable=false;}return result;},", 1)
elif "previewStorageSnapshot:" not in source:
    source = source.replace(api_anchor, api_anchor + "previewStorageSnapshot:raw=>window.FutverseSnapshotRestore.preview(raw),", 1)
if "if(preserveExistingSave||global.__FUTVERSE_STORAGE_WRITE_LOCKED__===true){storageAvailable=false;return false;}" not in source:
    if source.count("if(preserveExistingSave){storageAvailable=false;return false;}") != 1:
        raise SystemExit("Refusing unrecognized persist() lock insertion point")
    source = source.replace("if(preserveExistingSave){storageAvailable=false;return false;}", "if(preserveExistingSave||global.__FUTVERSE_STORAGE_WRITE_LOCKED__===true){storageAvailable=false;return false;}", 1)
html.write_text(source, encoding="utf-8")
print("Integrated read-only snapshot preview and guarded restore API into PWA shell.")
