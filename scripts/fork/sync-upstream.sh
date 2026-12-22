#!/usr/bin/env bash
# sync-upstream.sh — merge upstream/main and re-apply fork-only patches.
#
# Safe by design: refuses a dirty tree, never force-pushes, never auto-resolves
# conflicts and never discards uncommitted work. Run from any directory.
#
# Usage: scripts/fork/sync-upstream.sh
#
# Requires: git, python (or python3 with Pillow for icon generation).

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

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

if git diff --quiet main..upstream/main; then
    echo "Already up to date with upstream/main."
    exit 0
fi

echo "Incoming upstream commits:"
git log --oneline main..upstream/main

if ! git merge --no-edit upstream/main; then
    echo "Merge stopped (conflicts or git error). Resolve conflicts per AGENTS.md," >&2
    echo "commit, then run the scripts/fork/*.py re-apply scripts and --check modes." >&2
    exit 1
fi

PY="${PYTHON:-python3}"
if ! command -v "$PY" >/dev/null 2>&1; then
    PY=python
fi

for script in apply-brand apply-locales apply-metadata apply-site; do
    echo "==> $script.py"
    "$PY" "scripts/fork/$script.py"
done

echo "==> generate-appicon.py"
"$PY" scripts/fork/generate-appicon.py

for script in apply-brand apply-locales apply-metadata apply-site; do
    "$PY" "scripts/fork/$script.py" --check
done

echo "Done. Post-merge fork changes are uncommitted for review; do not push automatically."
