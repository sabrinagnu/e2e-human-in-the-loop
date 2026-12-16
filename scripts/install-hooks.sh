#!/usr/bin/env bash
# install-hooks.sh — copies the hooks in .githooks/ to .git/hooks/, which git does not version.
# Run it once after cloning:  bash scripts/install-hooks.sh
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="${REPO_DIR}/.githooks"
DST="${REPO_DIR}/.git/hooks"

if [ ! -d "$DST" ]; then
    echo "ERROR: ${DST} not found. Are you inside a git repository?"
    exit 1
fi

for hook in pre-commit commit-msg; do
    cp "${SRC}/${hook}" "${DST}/${hook}"
    chmod +x "${DST}/${hook}"
    echo "  installed: ${hook}"
done

echo "✅ Git hooks installed in ${DST}"
