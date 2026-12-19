#!/usr/bin/env bash
# The install commands "in use now" must all pin the same version, and it must be the newest
# version in CHANGELOG.md.
#
# Keep **registers** apart from **records** — the point where the first version of this checker went wrong.
#    Registers (must match the current version; may be overwritten):
#      · README.md / README.th.md — the install command lines
#      · CHANGELOG.md — only the head, **before** the first version heading
#    Records (never touch):
#      · CHANGELOG.md under a `## [x.y.z]` heading — copies of the command as of that release
#      · versions of other tools, such as "GitHub CLI v2.90.0", which are not pins of this repo
#
# Why not tie it to a git tag: the tag does not exist yet when the release commit is made, so it
# cannot be checked at the moment the check matters. The newest heading in CHANGELOG decides what
# is about to ship, so the check ties to that.
#
# Trap: **the first version of this file went silent two ways** (caught in self-review 2026-08-26):
#    delete README.md entirely -> exit 0 · delete only the install block -> `OK 4 points` exit 0,
#    because it counted "the total over all files": one file giving 0 while another gave 4 still passed.
#    => count **per file** and use structural invariants, not hard-coded numbers
#       (hard-coding "the README must have 3 points" is the same bug test-build-summary once had).
#       Invariants used: both READMEs have the same, non-zero number of points · the CHANGELOG head
#       has at least one.
set -uo pipefail
cd "$(dirname "$0")/.."

fail() { echo "FAIL  $1"; exit 1; }

for f in CHANGELOG.md README.md README.th.md; do
  [ -f "$f" ] || fail "$f not found — the file was moved or renamed; this checker would go silent if it did not say so"
done

want=$(grep -oE '^## \[[0-9]+\.[0-9]+\.[0-9]+\]' CHANGELOG.md | head -1 | tr -d '#[] ')
[ -n "$want" ] || fail "no version heading found in CHANGELOG.md — the format changed and this checker is going silent"

# Only lines that install this repo — versions of other tools are not caught
PIN='(--branch|--pin) v[0-9]+\.[0-9]+\.[0-9]+|senior-engineer-skills\.git#v[0-9]+\.[0-9]+\.[0-9]+'

# CHANGELOG head = everything before the first version heading
changelog_head() { awk '/^## \[[0-9]+\.[0-9]+\.[0-9]+\]/{exit} {print}' CHANGELOG.md; }

# Trap: an earlier version ran the checks inside `$(...)`, a subshell, so the bad flag never came
#    back. It printed FAIL on screen and returned exit 0 — the worst kind of silence, because CI
#    reads the exit code, not the screen. => the deciding loop stays in the main shell only.
pins_of() {               # $1 report name · $2 content — prints "name<TAB>line" per point found
  printf '%s' "$2" | grep -E "$PIN" 2>/dev/null | while IFS= read -r l; do
    printf '%s\t%s\n' "$1" "$l"
  done
}

reg=$( { pins_of "README.md" "$(cat README.md)"
         pins_of "README.th.md" "$(cat README.th.md)"
         pins_of "CHANGELOG.md (head)" "$(changelog_head)"; } )

n_en=$(printf '%s\n' "$reg" | grep -c '^README\.md	' || true)
n_th=$(printf '%s\n' "$reg" | grep -c '^README\.th\.md	' || true)
n_cl=$(printf '%s\n' "$reg" | grep -c '^CHANGELOG\.md ' || true)

bad=0
while IFS=$'\t' read -r name line; do
  [ -z "${line:-}" ] && continue
  got=$(printf '%s' "$line" | grep -oE 'v[0-9]+\.[0-9]+\.[0-9]+' | head -1)
  [ "$got" = "v$want" ] || { echo "FAIL  $name pins $got, not v$want"; bad=1; }
done < <(printf '%s\n' "$reg")

[ "$n_en" -gt 0 ] || fail "README.md has no install command line at all — the block was deleted or reworded"
[ "$n_th" -gt 0 ] || fail "README.th.md has no install command line at all — the block was deleted or reworded"
[ "$n_cl" -gt 0 ] || fail "the CHANGELOG.md head has no install command — the phrase was reworded"
[ "$n_en" = "$n_th" ] || fail "README.md has $n_en points but README.th.md has $n_th — the two languages have drifted apart"

[ "$bad" -eq 0 ] || exit 1
echo "OK    $((n_en + n_th + n_cl)) pins agree · v$want  (en $n_en · th $n_th · changelog $n_cl)"
