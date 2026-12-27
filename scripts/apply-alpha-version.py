#!/usr/bin/env python3
"""Stamp the reconstructed Android project with the requested Futverse 1.0 Alpha identity."""
from __future__ import annotations

import re
import sys
from pathlib import Path

TARGET_CODE = "10"
TARGET_NAME = "1.0 Alpha"

def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: apply-alpha-version.py <android/app/build.gradle.kts>")
    path = Path(sys.argv[1])
    if not path.is_file():
        raise SystemExit(f"Gradle app config not found: {path}")
    source = path.read_text(encoding="utf-8")
    code_pattern = re.compile(r"(?m)^(\s*versionCode\s*=\s*)\d+(\s*)$")
    name_pattern = re.compile(r'(?m)^(\s*versionName\s*=\s*)"[^"]*"([ \t]*)$')
    if len(code_pattern.findall(source)) != 1:
        raise SystemExit("Expected exactly one versionCode assignment in app/build.gradle.kts")
    if len(name_pattern.findall(source)) != 1:
        raise SystemExit("Expected exactly one versionName assignment in app/build.gradle.kts")
    updated = code_pattern.sub(lambda m: m.group(1) + TARGET_CODE + m.group(2), source)
    updated = name_pattern.sub(lambda m: m.group(1) + '"' + TARGET_NAME + '"' + m.group(2), updated)
    if "versionCode = " + TARGET_CODE not in updated or 'versionName = "' + TARGET_NAME + '"' not in updated:
        raise SystemExit("Could not stamp Futverse 1.0 Alpha metadata")
    path.write_text(updated, encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
