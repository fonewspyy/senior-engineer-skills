#!/bin/sh
# Gate against machine paths and personal data leaking into the repo — this repo is **public**
#
# Why it exists: this repo produces documents full of evidence from real measurements, which
# naturally carry full paths, user names and session ids. Measured 2026-09-13: the machine owner's
# user name had leaked at 4 points in 3 documents without anyone noticing
# (not a credential, but machine data the owner never asked to publish)
#
#   sh scripts/check-no-local-paths.sh
#
# The patterns catch **the shape of a path**, not any one person's name, so they work on every machine
set -eu
cd "$(dirname "$0")/.."

fail=0
report() {
  printf 'found %s\n' "$1"
  printf '%s\n' "$2" | sed 's/^/  /'
  fail=1
}

# 1. Windows/POSIX home paths with a real user name
#    Placeholders are exempt, e.g. C:\Users\<user>\ or /home/<user>/
hits=$(git grep -n -I -E '([A-Za-z]:[\\/]+Users[\\/]+|/home/|/Users/)[A-Za-z0-9_.-]+' -- . \
  | grep -v -E '<user>|<USER|<CLAUDE_CONFIG_DIR>|<pools-dir>|<TEMP>|Users[\\/]+(x|you|me|someone)\b' \
  | grep -v '^scripts/check-no-local-paths.sh:' || true)
[ -n "$hits" ] && report 'home paths with a real user name (use <user> instead)' "$hits"

# 2. claude-orchestrator pool layout with a real pool name
hits=$(git grep -n -I -E '\.claude-pools[\\/]+[A-Za-z0-9_]+' -- . \
  | grep -v -E '<pool>|<pools-dir>' \
  | grep -v '^scripts/check-no-local-paths.sh:' || true)
[ -n "$hits" ] && report '.claude-pools paths with a real pool name (use <pool> instead)' "$hits"

# 3. Claude Code session ids (full uuid v4) — they identify the machine owner's sessions
hits=$(git grep -n -I -E '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}' -- . \
  | grep -v '^scripts/check-no-local-paths.sh:' || true)
[ -n "$hits" ] && report 'full uuids (probably session ids — use <session-id> instead)' "$hits"

# 4. credential shapes that must never be in the repo
hits=$(git grep -n -I -E 'sk-ant-[A-Za-z0-9_-]{8,}|ORCHESTRATOR_TOKEN=[^<$"'"'"']' -- . \
  | grep -v '^scripts/check-no-local-paths.sh:' || true)
[ -n "$hits" ] && report '**token/credential shapes**' "$hits"

if [ "$fail" -eq 0 ]; then
  echo 'OK    no machine paths, user names, session ids or credential shapes in tracked files'
  exit 0
fi
echo
echo 'This repo is public — replace them with placeholders and run again'
echo 'If the reference is truly needed, write it in a generic form, e.g. <CLAUDE_CONFIG_DIR>/projects/<project-slug>'
exit 1
