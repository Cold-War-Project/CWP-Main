#!/usr/bin/env bash
# One-time per clone (worktrees share it): turn on the privacy hooks and a noreply commit identity.
#   .claude/tools/privacy_setup.sh
# Hooks live in .githooks (committed); core.hooksPath replaces .git/hooks, so a per-clone pre-push
# installed earlier by forge/pre-push --install is superseded. Rule: docs/agents/privacy.md.
set -euo pipefail
top=$(git rev-parse --show-toplevel)
chmod +x "$top"/.githooks/* "$top"/.claude/tools/privacy_check.py
git config core.hooksPath .githooks
email=$(git config user.email || true)
if ! python3 -I "$top/.claude/tools/privacy_check.py" --identity >/dev/null 2>&1; then
  git config user.name "Claude"
  git config user.email "noreply@anthropic.com"
  echo "commit identity was missing or personal; set to Claude <noreply@anthropic.com>"
fi
python3 -I "$top/.claude/tools/privacy_check.py" --identity
echo "privacy hooks on (core.hooksPath=.githooks). Optional private patterns: ~/.config/cwp-privacy/extra.txt"
