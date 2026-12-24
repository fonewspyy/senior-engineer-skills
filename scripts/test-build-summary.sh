#!/bin/sh
# Tests for scripts/build-summary.py — cases with known answers.
#
# This script *overwrites documents across the repo*, so it needs tests, not a visual check each time.
# Every case copies the repo into a temp folder and always asserts both directions:
#   wrong must be caught · right must be left untouched — a test that only checks "caught" can fool
#   itself (CONTRIBUTING).
#
# Three of these cases come from real bugs found on one day (B26 B29 B30), not invented ones.
#
#   sh scripts/test-build-summary.sh
#   ROOT=/path/to/tree sh scripts/test-build-summary.sh   # run against another tree, e.g. a fixture
set -u

ROOT=${ROOT:-$(cd "$(dirname "$0")/.." && pwd)}
SELF=$(cd "$(dirname "$0")" && pwd)
PY=${PY:-python}
SKILL=skills/anti-pattern-check/SKILL.md
pass=0; fail=0

setup() {
  T=$(mktemp -d); SNAP=$(mktemp -d)
  mkdir -p "$T/scripts" "$T/skills/anti-pattern-check"
  cp "$SELF/build-summary.py" "$T/scripts/"
  for f in HELL-CATALOG.md hell-rules.yaml SKILL.md; do
    cp "$ROOT/skills/anti-pattern-check/$f" "$T/skills/anti-pattern-check/"
  done
  # The READMEs carry declarations too, but the cases below do not depend on them.
  for f in README.md README.th.md CONTRIBUTING.md BACKLOG.md; do
    [ -f "$ROOT/$f" ] && cp "$ROOT/$f" "$T/"
  done
  snap
}
snap()      { rm -rf "$SNAP"; mkdir -p "$SNAP"; cp -a "$T/." "$SNAP/"; }
cleanup()   { rm -rf "$T" "$SNAP"; }
docheck()   { ( cd "$T" && $PY scripts/build-summary.py --check 2>&1 ); }
dobuild()   { ( cd "$T" && $PY scripts/build-summary.py 2>&1 ); }
unchanged() { diff -r -q "$T" "$SNAP" >/dev/null 2>&1; }

ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
no()  { fail=$((fail + 1)); printf 'FAIL  %s — %s\n' "$1" "$2"; }

# 1 — what is already right must pass and must not be touched
setup
out=$(docheck); rc=$?
if [ "$rc" != 0 ]; then no "already right must pass" "exit=$rc | $out"
else dobuild > /dev/null
  if unchanged; then ok "already right: passes and touches nothing"
  else no "already right must touch nothing" "build overwrote files with nothing wrong"; fi
fi
cleanup

# 2 — a wrong per-stack number must be caught · fixed back exactly · and *the key must not be
#     overwritten by the number*. The last is what a dict fact breaks most easily, because the
#     match holds more than the number.
setup
cur=$(grep -oE '^\| `ML` \| [0-9]+ \|' "$T/$SKILL" | grep -oE '[0-9]+')
if [ -z "$cur" ]; then
  no "per-stack row '| \`ML\` | N |' not found in $SKILL" "the table was reworded — this test is going silent; fix the test"
else
  sed -i "s/| \`ML\` | $cur |/| \`ML\` | 99 |/" "$T/$SKILL"
  out=$(docheck); rc=$?
  if [ "$rc" = 0 ]; then no "a wrong per-stack number must be caught" "check passed with a wrong number"
  elif ! printf '%s' "$out" | grep -q 'entries per stack'; then
    no "a wrong per-stack number must be caught" "reported the wrong thing: $out"
  else
    dobuild > /dev/null
    if ! grep -q "| \`ML\` | $cur |" "$T/$SKILL"; then
      no "a per-stack number must be fixed back" "$(grep '| `ML` |' "$T/$SKILL")"
    elif ! unchanged; then
      no "a fixed per-stack number must be exactly as before" "$(diff -r "$SNAP" "$T" | head -4)"
    else ok "wrong per-stack number: caught, fixed back exactly, key not overwritten"; fi
  fi
fi
cleanup

# 3 — a wrong grand total in prose must be caught and fixed (this is B26, silent for two releases)
setup
# Trap: 483 was once hard-coded here; when the catalog grew to 488 `sed` matched nothing, nothing
#    was made wrong, --check rightly passed, and the test read that as "not caught" and failed.
#    A test that guards numbers must not hard-code one — read the real value, then make it wrong.
cur=$(grep -oE '[0-9]+ entries across ' "$T/$SKILL" | head -1 | grep -oE '[0-9]+')
if [ -z "$cur" ]; then
  no "phrase 'NNN entries across' not found in $SKILL" "the phrase was reworded — this test is going silent; fix the test"
else
  sed -i "s/$cur entries across /999 entries across /" "$T/$SKILL"
  out=$(docheck); rc=$?
  if [ "$rc" = 0 ]; then no "a wrong total must be caught" "check passed with a wrong number"
  else
    dobuild > /dev/null
    if unchanged; then ok "wrong total in prose: caught and fixed back exactly"
    else no "a fixed total must be exactly as before" "$(diff -r "$SNAP" "$T" | head -4)"; fi
  fi
fi
cleanup

# 4 — an evidence record must not be touched, even when it really holds outdated figures (B29)
#     BACKLOG quotes the old wrong text "447 entries across 28 categories" verbatim. If the
#     generator overwrote it, the record would claim the once-wrong text was right.
#     The record is made here, so the case does not depend on what BACKLOG.md says today.
#     Trap: this case once compared with `diff <(printf '%s' "$before") ...`, a process
#        substitution = a bashism in a file that declares `#!/bin/sh`, and the workflow really calls
#        it with `sh`. On Ubuntu `sh` is dash -> `Syntax error: "(" unexpected`, killing the whole
#        script at case 4. On the dev machine (Git Bash) `sh` is bash, so it passed — invisible
#        unless checked with dash. Use the $SNAP that setup already made.
setup
printf '\n## B26\n\nThe README said "447 entries across 28 categories".\n' >> "$T/BACKLOG.md"
snap
dobuild > /dev/null
if cmp -s "$SNAP/BACKLOG.md" "$T/BACKLOG.md"; then ok "the evidence record (BACKLOG) is not touched"
else no "an evidence record must not be touched" "$(diff "$SNAP/BACKLOG.md" "$T/BACKLOG.md" | head -4)"; fi
cleanup

# 5 — a phrase reworded until no pattern hits it must go loud and *touch no file*
#     The failure mode worse than a wrong number is a quiet checker, because nobody knows what it
#     cannot see.
setup
sed -i -E 's/ entries \([0-9]+%\)/ entries/' "$T/$SKILL"
snap
out=$(docheck); rc=$?
if cmp -s "$T/$SKILL" "$ROOT/$SKILL"; then
  no "cannot set up case 5" "'NNN entries (NN%)' not found in $SKILL — fix the test"
elif [ "$rc" = 0 ]; then no "a vanished phrase must be reported" "check passed though the pattern no longer hits"
elif ! printf '%s' "$out" | grep -q 'below the floor'; then
  no "a vanished phrase must report 'below the floor'" "reported the wrong thing: $out"
else
  dobuild > /dev/null
  if unchanged; then ok "phrase reworded out of reach: loud, and no file touched"
  else no "a vanished phrase must touch no file" "$(diff -r "$SNAP" "$T" | head -4)"; fi
fi
cleanup

printf '\npassed %d · failed %d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
