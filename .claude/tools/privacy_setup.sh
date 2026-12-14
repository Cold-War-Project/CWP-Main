#!/usr/bin/env bash
# One-time per clone (worktrees share it; re-run after this tool or the allowlist changes upstream):
#   .claude/tools/privacy_setup.sh
# Copies the hooks, the checker and the allowlist into the clone's git dir and points core.hooksPath
# there by absolute path. So the checks run on EVERY branch and worktree (even ones without .githooks),
# and a branch cannot weaken its own check. Rule: docs/agents/privacy.md.
set -euo pipefail
src=$(cd "$(dirname "$0")/../.." && pwd)
dest="$(git rev-parse --path-format=absolute --git-common-dir)/cwp-hooks"
mkdir -p "$dest"
install -m 755 "$src"/.githooks/* "$dest"/
install -m 755 "$src/.claude/tools/privacy_check.py" "$dest/privacy_check.py"
install -m 644 "$src/.claude/tools/privacy_allow.txt" "$dest/privacy_allow.txt"
git config core.hooksPath "$dest"
if ! python3 -I "$dest/privacy_check.py" --identity >/dev/null 2>&1; then
  git config user.name "Claude"
  git config user.email "noreply@anthropic.com"
  echo "commit identity was missing or personal; set to Claude <noreply@anthropic.com>"
fi
python3 -I "$dest/privacy_check.py" --identity
echo "privacy hooks on (core.hooksPath=$dest). Optional private patterns: ~/.config/cwp-privacy/extra.txt"
