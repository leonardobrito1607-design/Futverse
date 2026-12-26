#!/usr/bin/env python3
"""Integrate the guarded snapshot restore transaction into the PWA/Android shell."""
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
    source = source[:api_start] + module + "\n" + source[api_start:]
    source = source.replace(api_anchor, api_anchor + "restoreStorageSnapshot:(raw,backup,confirmed)=>window.FutverseSnapshotRestore.restore(raw,localStorage,backup,confirmed),", 1)
html.write_text(source, encoding="utf-8")
print("Integrated guarded snapshot restore API into PWA shell.")
