#!/usr/bin/env bash
# Tests for check-version-pins.sh — every way it should "go loud" must really go loud.
#
# Why this exists: the first version of check-version-pins.sh was silent two ways, and the second
# printed FAIL on screen and returned exit 0 because the flag lived in a subshell. Both were caught
# by trying it by hand in a shell, evidence that vanished with the session => now a repeatable test.
#
# Do not hard-code a version number in this test — read it from CHANGELOG as the checker does.
#    (test-build-summary.sh once hard-coded 483 and went silent when the catalog grew to 488.)
#
# Every case runs on a copy in a temp folder, never on the repo's own files.
# ROOT may point at another tree (for example a fixture) instead of this repo.
#
#   bash scripts/test-version-pins.sh
set -uo pipefail

ROOT=${ROOT:-$(cd "$(dirname "$0")/.." && pwd)}
SELF=$(cd "$(dirname "$0")" && pwd)
pass=0
fail=0
T=$(mktemp -d)
mkdir -p "$T/scripts"
cp "$SELF/check-version-pins.sh" "$T/scripts/"
for f in README.md README.th.md CHANGELOG.md; do
  [ -f "$ROOT/$f" ] || { echo "FAIL  $ROOT/$f not found — cannot build the test tree"; rm -rf "$T"; exit 1; }
  cp "$ROOT/$f" "$T/"
done
SNAP=$(mktemp -d)
cp "$T/README.md" "$T/README.th.md" "$T/CHANGELOG.md" "$SNAP/"

restore() { cp "$SNAP/README.md" "$SNAP/README.th.md" "$SNAP/CHANGELOG.md" "$T/"; }
run_rc() { bash "$T/scripts/check-version-pins.sh" >/dev/null 2>&1; echo $?; }

check() {                 # $1 case name · $2 expected exit · $3 actual rc
  if [ "$3" = "$2" ]; then printf 'ok    %s\n' "$1"; pass=$((pass + 1))
  else printf 'FAIL  %s — exit %s, expected %s\n' "$1" "$3" "$2"; fail=$((fail + 1)); fi
}

PIN_RE='(--branch|--pin) v[0-9]|senior-engineer-skills\.git#v[0-9]'

# 0 — the real state must pass, or the remaining cases mean nothing
check "the real state passes" 0 "$(run_rc)"

# 1 — a file missing entirely must go loud, not be skipped silently
for f in README.md README.th.md; do
  mv "$T/$f" "$SNAP/moved"
  check "$f missing entirely" 1 "$(run_rc)"
  mv "$SNAP/moved" "$T/$f"
done

# 2 — the file is there but its install block was deleted (the first version said OK 4 points here)
sed -i -E "/$PIN_RE/d" "$T/README.md"
check "install block deleted from README.md" 1 "$(run_rc)"
restore

# 3 — one wrong pin (the second version printed FAIL but returned 0, flag in a subshell)
cur=$(grep -oE '^## \[[0-9]+\.[0-9]+\.[0-9]+\]' "$T/CHANGELOG.md" | head -1 | tr -d '#[] ')
if [ -z "$cur" ]; then
  printf 'FAIL  cannot set up case 3 — no version heading in CHANGELOG\n'; fail=$((fail + 1))
else
  sed -i "0,/--pin v$cur/s//--pin v9.9.9/" "$T/README.th.md"
  if cmp -s "$T/README.th.md" "$SNAP/README.th.md"; then
    printf 'FAIL  cannot set up case 3 — README.th.md has no "--pin v%s"\n' "$cur"; fail=$((fail + 1))
  else
    check "one wrong pin" 1 "$(run_rc)"
  fi
  restore
fi

# 4 — the two languages drift apart (different numbers of points)
sed -i -E '0,/senior-engineer-skills\.git#v[0-9]+\.[0-9]+\.[0-9]+/s///' "$T/README.md"
check "the two READMEs have different numbers of points" 1 "$(run_rc)"
restore

# 5 — a pin still naming the old repo is not a pin of this repo, so the count drifts and it goes loud
sed -i -E '0,/senior-engineer-skills\.git#v/s//nohell-skill.git#v/' "$T/README.th.md"
check "a pin under the old repo name (nohell-skill) is caught" 1 "$(run_rc)"
restore

# 6 — the version heading reworded until the checker cannot read a version
sed -i -E 's/^## \[([0-9]+\.[0-9]+\.[0-9]+)\]/## \1/' "$T/CHANGELOG.md"
check "CHANGELOG version heading reworded" 1 "$(run_rc)"
restore

# 7 — old release history in CHANGELOG must not count as a register
#     (the first checker flagged v0.9.0/v1.0.0 under old headings, which are records, never touched)
nhead=$(grep -cE '^## \[[0-9]+\.[0-9]+\.[0-9]+\]' "$T/CHANGELOG.md")
old=$(awk '/^## \[[0-9]+\.[0-9]+\.[0-9]+\]/{n++} n>=2' "$T/CHANGELOG.md" | grep -cE "$PIN_RE" || true)
if [ "$nhead" -ge 2 ] && [ "$old" -gt 0 ] && [ "$(run_rc)" = 0 ]; then
  printf 'ok    old release history is not counted as a register\n'; pass=$((pass + 1))
else
  printf 'FAIL  old release history counted as a register, or CHANGELOG has no older heading with a pin (headings %s, old pins %s)\n' "$nhead" "$old"
  fail=$((fail + 1))
fi

rm -rf "$T" "$SNAP"
printf '\npassed %d · failed %d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
