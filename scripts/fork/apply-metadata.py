#!/usr/bin/env python3
"""Apply the fork-owned App Store metadata from `fork/metadata.json`.

Upstream's `fastlane/metadata/` texts, upstream support email/phone and paid
subscription marketing are not licensed for the fork (see TRADEMARKS.md).
This script overwrites every managed metadata text with the fork's own
French/English/Japanese/... copy and deletes stale upstream `.txt` files.
Run it after every upstream merge; it is idempotent and writes LF only.

Usage:
  python3 scripts/fork/apply-metadata.py          # apply metadata
  python3 scripts/fork/apply-metadata.py --check  # verify only, no writes
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "fork" / "metadata.json"
TARGET = ROOT / "fastlane" / "metadata"


def main() -> int:
    check_only = "--check" in sys.argv
    meta: dict[str, str] = json.loads(SOURCE.read_text(encoding="utf-8"))
    pending: list[str] = []

    for rel, text in sorted(meta.items()):
        path = TARGET / rel
        data = text.encode("utf-8")
        if not path.is_file() or path.read_bytes() != data:
            pending.append(rel)
            if not check_only:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)

    removed: list[str] = []
    if TARGET.is_dir():
        for path in sorted(TARGET.rglob("*.txt")):
            rel = path.relative_to(TARGET).as_posix()
            if rel in meta:
                continue
            removed.append(rel)
            if not check_only:
                path.unlink()

    if check_only:
        for rel in pending:
            print(f"would update: fastlane/metadata/{rel}")
        for rel in removed:
            print(f"would remove: fastlane/metadata/{rel}")
        if pending or removed:
            print(f"FAILED: {len(pending)} pending, {len(removed)} stale metadata file(s)")
            return 1
        print(f"OK: fork metadata in sync ({len(meta)} files)")
        return 0

    for rel in pending:
        print(f"updated: fastlane/metadata/{rel}")
    for rel in removed:
        print(f"removed: fastlane/metadata/{rel}")
    print(f"Applied fork metadata: {len(pending)} updated, {len(removed)} removed, {len(meta)} total files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
