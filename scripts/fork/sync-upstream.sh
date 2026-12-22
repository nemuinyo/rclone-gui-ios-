#!/usr/bin/env bash
# sync-upstream.sh — merge upstream/main, re-apply fork patches, and verify.
#
# Safe by design: refuses a dirty tree during merge, never force-pushes, never
# auto-resolves conflicts, and never discards uncommitted work.
#
# Usage:
#   scripts/fork/sync-upstream.sh                 # fetch + merge + reapply + verify
#   scripts/fork/sync-upstream.sh --reapply-only  # reapply + verify after manual merge
#
# Requires: git, python3 (or python; Pillow optional for icon regeneration).

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

REAPPLY_ONLY=0
for arg in "$@"; do
    case "$arg" in
        --reapply-only)
            REAPPLY_ONLY=1
            ;;
        -h|--help)
            sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
            exit 0
            ;;
        *)
            echo "ERROR: unknown argument: $arg" >&2
            exit 1
            ;;
    esac
done

PY="${PYTHON:-python3}"
if ! command -v "$PY" >/dev/null 2>&1; then
    PY=python
fi
if ! command -v "$PY" >/dev/null 2>&1; then
    echo "ERROR: python3/python not found." >&2
    exit 1
fi

if [[ "$REAPPLY_ONLY" -eq 0 ]]; then
    if [[ -n "$(git status --porcelain)" ]]; then
        echo "ERROR: working tree is dirty. Commit or ask the user how to proceed first." >&2
        git status --short >&2
        exit 1
    fi

    branch="$(git branch --show-current)"
    if [[ "$branch" != "main" ]]; then
        echo "ERROR: current branch is '$branch' (expected main). Ask the user before switching." >&2
        exit 1
    fi

    if ! git remote get-url upstream >/dev/null 2>&1; then
        git remote add upstream https://github.com/VitalysRDT/rclone-gui-ios.git
        echo "Added upstream remote."
    fi

    git fetch upstream --prune

    if git merge-base --is-ancestor upstream/main main; then
        echo "Already up to date with upstream/main."
        exit 0
    fi

    echo "Incoming upstream commits:"
    git log --oneline main..upstream/main

    if ! git merge --no-edit upstream/main; then
        cat >&2 <<'EOF'

Merge stopped due to conflicts or a git error.
- Resolve each conflicted file per AGENTS.md (do NOT blindly use --ours/--theirs).
- Upstream-removed marketing paths (docs/* not in fork/docs/, web/,
  scripts/build-site.mjs, linkedin-*.md) can usually keep deletion via `git rm`.
- After resolving and running `git add` + `git commit --no-edit`, run:
    scripts/fork/sync-upstream.sh --reapply-only
EOF
        exit 1
    fi
fi

for script in apply-brand apply-locales apply-metadata apply-site; do
    echo "==> $script.py"
    "$PY" "scripts/fork/$script.py"
done

echo "==> generate-appicon.py"
if "$PY" -c "import PIL" >/dev/null 2>&1; then
    "$PY" scripts/fork/generate-appicon.py
else
    echo "WARN: Pillow is not installed; skipped icon regeneration (existing icons kept)." >&2
fi

echo "==> Running fork checks"
for script in apply-brand apply-locales apply-metadata apply-site; do
    "$PY" "scripts/fork/$script.py" --check
done

echo "==> Checking rclone version pins, JSON catalogs, and LF endings"
"$PY" - <<'PYEOF'
import json
import pathlib
import re
import sys

errors: list[str] = []

def extract(path: str, pattern: str, label: str) -> str | None:
    text = pathlib.Path(path).read_text(encoding="utf-8")
    m = re.search(pattern, text, re.MULTILINE)
    if not m:
        errors.append(f"rclone pin missing: {label} ({path})")
        return None
    return m.group(1)

pins = {
    "scripts/build-rclone.sh": extract(
        "scripts/build-rclone.sh", r'RCLONE_TAG="\$\{1:-(v[0-9.]+)\}"', "RCLONE_TAG"
    ),
    "build-ipa.yml default": extract(
        ".github/workflows/build-ipa.yml", r'default:\s*"(v[0-9.]+)"', "rclone_tag default"
    ),
    "build-ipa.yml fallback": extract(
        ".github/workflows/build-ipa.yml", r"inputs\.rclone_tag \|\| '(v[0-9.]+)'", "rclone_tag fallback"
    ),
    "scripts/rclone-bridge/go.mod": extract(
        "scripts/rclone-bridge/go.mod", r'^\s*github\.com/rclone/rclone\s+(v[0-9.]+)', "go.mod"
    ),
}
unique_pins = {v for v in pins.values() if v is not None}
if len(unique_pins) != 1:
    errors.append(f"rclone version pin mismatch: {pins}")
else:
    print(f"OK: rclone pins aligned ({next(iter(unique_pins))})")

json_files = sorted(pathlib.Path(".").rglob("*.xcstrings")) + sorted(pathlib.Path(".").rglob("*.storekit"))
for f in json_files:
    try:
        json.loads(f.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"invalid JSON {f.as_posix()}: {exc}")
print(f"OK: validated {len(json_files)} JSON catalog/StoreKit file(s)")

text_targets: list[pathlib.Path] = []
for rel in ("README.md", "AGENTS.md", "UPDATE_PROMPT.md", "CONTRIBUTING.md", "NOTICE.md", "TRADEMARKS.md", "TRANSPARENCY.md"):
    p = pathlib.Path(rel)
    if p.is_file():
        text_targets.append(p)
for folder in ("fork", "scripts/fork", ".github/workflows"):
    p = pathlib.Path(folder)
    if p.is_dir():
        text_targets.extend(sorted(x for x in p.rglob("*") if x.is_file() and x.suffix not in (".png", ".jpg")))

crlf_files = [p.as_posix() for p in text_targets if b"\r\n" in p.read_bytes()]
if crlf_files:
    errors.append(f"CRLF detected in: {', '.join(crlf_files)}")
else:
    print(f"OK: LF endings verified on {len(text_targets)} fork/doc/workflow file(s)")

if errors:
    for err in errors:
        print(f"ERROR: {err}", file=sys.stderr)
    sys.exit(1)
PYEOF

echo "Done. Review changes with 'git status' / 'git diff' before committing; do not push automatically."
