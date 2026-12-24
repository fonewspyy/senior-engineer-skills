#!/bin/sh
# Check that HELL-CATALOG.md and the files that refer to it still agree with each other.
# This repo forbids SSOT-01 to others, so it must not commit it itself.
set -u

CATALOG="${1:-skills/anti-pattern-check/HELL-CATALOG.md}"
fail=0
say() { printf '%s\n' "$*"; }
bad() { say "FAIL  $*"; fail=1; }

[ -f "$CATALOG" ] || { say "FAIL  $CATALOG not found"; exit 1; }

ids=$(grep -oE '^\| [A-Z]+-[0-9]+' "$CATALOG" | sed 's/^| //')
total=$(printf '%s\n' "$ids" | grep -c .)
ncat=$(printf '%s\n' "$ids" | sed 's/-[0-9]*$//' | sort -u | grep -c .)
p1=$(grep -cE '^\| [A-Z]+-[0-9]+ \| P1 ' "$CATALOG")
p2=$(grep -cE '^\| [A-Z]+-[0-9]+ \| P2 ' "$CATALOG")
p3=$(grep -cE '^\| [A-Z]+-[0-9]+ \| P3 ' "$CATALOG")
skillmd=$(dirname "$CATALOG")/SKILL.md

# 1, 2 — (retired 2026-08-24 — moved to scripts/build-summary.py)
#     The title figure and the figure at the end of each category heading follow from the catalog,
#     so they are generated, not asserted. Every declared number, in the catalog and in the docs,
#     now has one owner: build-summary.py.

# 3 — no duplicate IDs
dupes=$(printf '%s\n' "$ids" | sort | uniq -d | tr '\n' ' ')
[ -z "$dupes" ] || bad "duplicate IDs: $dupes"

# 4 — numbers in each category run from 01 with no gaps
gaps=$(printf '%s\n' "$ids" | sort -t- -k1,1 -k2,2n | awk -F- '
  { if ($1 != p) { p = $1; e = 1 }
    if ($2 + 0 != e) printf "%s-%02d ", $1, e
    e = $2 + 1 }')
[ -z "$gaps" ] || bad "numbering gaps (expected): $gaps"

# 5 — every entry has a level P1/P2/P3
noprio=$(grep -E '^\| [A-Z]+-[0-9]+ \|' "$CATALOG" \
         | grep -vE '^\| [A-Z]+-[0-9]+ \| P[123] \|' \
         | grep -oE '^\| [A-Z]+-[0-9]+' | sed 's/^| //' | tr '\n' ' ')
[ -z "$noprio" ] || bad "no level P1/P2/P3: $noprio"

# 6 — every row has all 6 cells, and "Rule instead" and "Applies to" are not empty
#     Cells may hold an escaped pipe (\|) that is not a separator; strip it before counting.
#     index() rather than a regex, because [\] in gawk also matches an unescaped pipe.
thin=$(awk '
  /^\| [A-Z]+-[0-9]+ \|/ {
    out = ""; rest = $0
    bs = sprintf("%c", 92)          # a backslash without an escape that can get lost on the way
    while ((at = index(rest, bs "|")) > 0) {
      out = out substr(rest, 1, at - 1)
      rest = substr(rest, at + 2)
    }
    out = out rest
    n = split(out, f, "|")
    gsub(/^[ \t]+|[ \t]+$/, "", f[6])
    gsub(/^[ \t]+|[ \t]+$/, "", f[7])
    if (n != 8 || f[6] == "" || f[7] == "") { gsub(/^[ \t]+|[ \t]+$/, "", f[2]); printf "%s ", f[2] }
  }' "$CATALOG")
[ -z "$thin" ] || bad "rows missing a cell, or with an empty 'Rule instead' / 'Applies to': $thin"

# 7 — every ID that a skill or doc cites exists in the catalog
#     CONSOLIDATIONS.example.yaml uses year-bound cycle numbers (SSOT-2026-001), a different
#     namespace, so it is excluded.
if [ -d skills ]; then
  prefixes=$(printf '%s\n' "$ids" | sed 's/-[0-9]*$//' | sort -u | tr '\n' '|' | sed 's/|$//')
  # docs/proposals *propose* new entries, so by definition they cite IDs the catalog does not
  # have yet. This check exists to catch citations of deleted or mistyped entries in documents that
  # declare the *current state*, not to catch proposals (the same distinction as SKIP_DIRS in
  # build-summary.py). Without the exclusion every proposal turns CI red and people stop writing
  # proposals as files.
  refs=$(grep -rhowE "($prefixes)-[0-9]+" skills docs \
         --include='*.md' --include='*.yaml' --include='*.sql' \
         --exclude-dir='proposals' \
         --exclude='CONSOLIDATIONS.example.yaml' --exclude="$(basename "$CATALOG")" \
         2>/dev/null | sort -u)
  dangling=$(printf '%s\n' "$refs" | grep -v '^$' \
             | grep -vxF "$(printf '%s\n' "$ids" | sort -u)" | tr '\n' ' ')
  [ -z "$dangling" ] || bad "IDs cited but not in the catalog: $dangling"
fi

# 8 — (retired 2026-08-24 — moved to scripts/build-summary.py)
#     This used to be five assertions that the numbers the docs declare still matched reality.
#     build-summary.py owns that now, and it fixes them instead of only reporting. Its FACTS table
#     is the one place that says which number must match what.
#     Number 8 is not reused, following the catalog's retirement rule (CONTRIBUTING.md).

# 9 — a pattern that uses lookahead/lookbehind must declare engine: pcre2
#     Otherwise a runner on Rust regex / grep -E fails to parse it and the gate goes silent,
#     which passes everything.
rules="$(dirname "$CATALOG")/hell-rules.yaml"
if [ -f "$rules" ]; then
  unmarked=$(awk '
    /^  - id: / { if (id != "" && look && !pcre) printf "%s ", id; id = $3; look = 0; pcre = 0; next }
    /engine: pcre2/ { pcre = 1 }
    /pattern:/ {
      if (index($0, "(?=") || index($0, "(?!") || index($0, "(?<")) look = 1
    }
    END { if (id != "" && look && !pcre) printf "%s ", id }
  ' "$rules")
  [ -z "$unmarked" ] || bad "pattern uses lookaround but does not declare engine: pcre2 — the gate goes silent on plain rg/grep: $unmarked"
fi

# 10 — the token-size claim of the always-loaded file must still match its real size
#      English text ≈ 4 bytes per token.
if [ -f "$skillmd" ]; then
  declared=$(grep -oE 'always loaded, ~[0-9]+–[0-9]+k' "$skillmd" | grep -oE '[0-9]+–[0-9]+')
  if [ -n "$declared" ]; then
    lo=${declared%%–*}; hi=${declared##*–}
    est=$(( $(wc -c < "$skillmd") / 4000 ))
    if [ "$est" -lt "$lo" ] || [ "$est" -gt "$hi" ]; then
      bad "$skillmd claims ~${lo}–${hi}k tokens but its real size suggests ~${est}k"
    fi
  fi
fi

# 11 — every "Applies to" value is in the allowed set, or the router cannot filter by stack
#      The allowed set is the catalog contract in docs/design/v2-principles.md §5.
badstack=$(awk -v ok="|everywhere|RDBMS|SQL Server|SP shops|web|TS/JS|.NET|mobile|ML|PII|" '
  /^\| [A-Z]+-[0-9]+ \|/ {
    out = ""; rest = $0
    bs = sprintf("%c", 92)
    while ((at = index(rest, bs "|")) > 0) {
      out = out substr(rest, 1, at - 1)
      rest = substr(rest, at + 2)
    }
    out = out rest
    n = split(out, f, "|")
    if (n == 8) {
      v = f[7]; gsub(/^[ \t]+|[ \t]+$/, "", v)
      if (index(ok, "|" v "|") == 0) { gsub(/^[ \t]+|[ \t]+$/, "", f[2]); printf "%s(%s) ", f[2], v }
    }
  }' "$CATALOG")
[ -z "$badstack" ] || bad "'Applies to' holds values outside the allowed set: $badstack"

# 12 — severity in hell-rules.yaml follows the catalog; two sources may not disagree.
#      And (12b) the id of a rule that cites a catalog entry must name an entry that exists.
#      A rule with a mistyped id, or one citing a deleted entry, is *completely silent* — the old
#      validator said OK. Measured 2026-08-25: adding `- id: ZZZ-99` to the rules file still gave
#      OK (B28).
#      `PR-CHECKLIST` is a real rule that cites no catalog entry, so ids not shaped [A-Z]+-NN are
#      exempt. Done in the same loop, not a new pass, because this awk already holds both sides.
if [ -f "$rules" ]; then
  sevmiss=$(awk '
    FNR == NR {
      if ($0 ~ /^\| [A-Z]+-[0-9]+ \| P[123] \|/) {
        split($0, f, "|"); id = f[2]; sv = f[3]
        gsub(/^[ 	]+|[ 	]+$/, "", id); gsub(/^[ 	]+|[ 	]+$/, "", sv)
        cat[id] = sv
      }
      next
    }
    /^  - id: / {
      cur = $3
      if (cur ~ /^[A-Z]+-[0-9]+$/ && cat[cur] == "") orphan = orphan cur " "
      next
    }
    /^    severity: / { if (cur != "" && cat[cur] != "" && cat[cur] != $2) printf "%s(rule %s/catalog %s) ", cur, $2, cat[cur]; cur = "" }
    END { if (orphan != "") printf "\nORPHAN %s", orphan }
  ' "$CATALOG" "$rules")
  orphans=$(printf '%s' "$sevmiss" | sed -n 's/^ORPHAN //p')
  sevonly=$(printf '%s' "$sevmiss" | grep -v '^ORPHAN ' | tr -d '\n')
  [ -z "$sevonly" ] || bad "severity in hell-rules does not match the catalog: $sevonly"
  [ -z "$orphans" ] || bad "rules cite IDs that are not in the catalog (mistyped, or the entry was deleted): $orphans"
fi

# 13 — a pattern that matches across lines (it must match a \n) must declare multiline: true
#      Same reason as check 9: plain rg fails to parse it, and if the runner swallows the error the
#      gate reports 0 while real hits exist — measured: SQL-26 lost 11 hits in 7 files.
#      Strip [^...] first, because [^\n] *excludes* a newline rather than matching it, so it needs no -U.
if [ -f "$rules" ]; then
  nomulti=$(awk '
    /^  - id: / { if (id != "" && need && !ml) printf "%s ", id; id = $3; need = 0; ml = 0; next }
    /multiline: true/ { ml = 1 }
    /pattern:/ {
      bs = sprintf("%c", 92)
      esc = bs bs "n"                          # the three raw characters in the file
      s = $0
      while ((a = index(s, "[^")) > 0) {       # strip negated classes first
        rest = substr(s, a + 2)
        b = index(rest, "]")
        if (b == 0) break
        s = substr(s, 1, a - 1) substr(rest, b + 1)
      }
      if (index(s, esc) > 0) need = 1
    }
    END { if (id != "" && need && !ml) printf "%s ", id }
  ' "$rules")
  [ -z "$nomulti" ] || bad "pattern matches across lines but does not declare multiline: true — the gate goes silent on plain rg: $nomulti"
fi

# 14 — every "Applies to" value in use must appear in both lists readers filter with *before*
#      reading rows: the catalog legend (people reading rows themselves) and the `Applies to` table
#      in SKILL.md (the agent filters before opening the catalog). The two are copies on purpose,
#      loaded at different times, but must always be equally complete.
#      Check 11 asks whether each value *used* is allowed; this asks the reverse: an allowed value
#      in real use must be announced to the reader. It really happened: `mobile` and `ML` shipped
#      two commits while the legend still ended at `.NET`, and `PII` vanished from both READMEs.
#      Whether the number next to each is right is a different question, owned by build-summary.py.
if [ -f "$skillmd" ]; then
  gap=$(awk '
    FNR == NR {
      if ($0 ~ /^## /) head = 1
      if (!head) legend = legend $0 "\n"
      if ($0 ~ /^\| [A-Z]+-[0-9]+ \|/) {
        out = ""; rest = $0
        bs = sprintf("%c", 92)
        while ((at = index(rest, bs "|")) > 0) {
          out = out substr(rest, 1, at - 1)
          rest = substr(rest, at + 2)
        }
        out = out rest
        if (split(out, f, "|") == 8) {
          v = f[7]; gsub(/^[ \t]+|[ \t]+$/, "", v); val[v] = 1
        }
      }
      next
    }
    { skill = skill $0 "\n" }
    END {
      q = sprintf("%c", 96)
      for (v in val) {
        if (index(legend, q v q) == 0) a = a v " "
        if (index(skill,  q v q) == 0) b = b v " "
      }
      if (a != "") printf "catalog legend is missing: %s", a
      if (b != "") printf "the Applies to table in SKILL.md is missing: %s", b
    }' "$CATALOG" "$skillmd")
  [ -z "$gap" ] || bad "'Applies to' values in real use are missing from a list readers filter with — $gap"
fi

if [ "$fail" -eq 0 ]; then
  say "OK    $total entries · $ncat categories · P1 $p1 · P2 $p2 · P3 $p3 · all consistent"
else
  say ""
  say "The catalog disagrees with itself — fix it before committing"
fi
exit "$fail"
