#!/usr/bin/env bash
# Installs THIS plugin (grok-safety-net-plus) into the local Grok Build
# plugins directory. It does not install or modify any other tool.
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="${HOME}/.grok/plugins/grok-safety-net-plus"

mkdir -p "$DEST"
cp -R "$SRC/.cursor-plugin" "$SRC/plugin.json" "$SRC/hooks" \
      "$SRC/rulebooks" "$SRC/skills" "$SRC/README.md" \
      "$SRC/LICENSE" "$SRC/NOTICE.md" "$DEST/"

echo "Installed grok-safety-net-plus -> $DEST"
echo "Validate with: grok plugin validate \"$DEST\""
echo "Self-test the rulebooks from the source repo: python3 tests/run_tests.py"
