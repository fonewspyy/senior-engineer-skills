#!/bin/sh
# Tests for scripts/nohell-check.py — diffs with known answers (Phase 3 exit criterion 1)
#
# Every case builds a fresh temp repo, adds a diff with a known answer, and asserts two things:
#   the expected exit code · the IDs that must / must not appear in the report
# Always both directions, because a test that only checks "caught" can fool itself (CONTRIBUTING)
#
#   sh scripts/test-nohell-check.sh
set -u

ROOT=$(cd "$(dirname "$0")/.." && pwd)
CHECK="$ROOT/scripts/nohell-check.py"
YAML="$ROOT/skills/anti-pattern-check/hell-rules.yaml"
PY=${PY:-python}
pass=0; fail=0

setup() {                       # build a temp repo with one initial commit
  T=$(mktemp -d)
  mkdir -p "$T/skills/anti-pattern-check" "$T/scripts"
  cp "$YAML" "$T/skills/anti-pattern-check/"
  cp "$CHECK" "$T/scripts/"
  ( cd "$T" && git init -q && git config user.email t@t && git config user.name t && git config core.autocrlf false \
    && printf 'SELECT 1;\n' > base.sql && git add -A && git commit -qm base )
}

# check <case name> <expected exit> <ID that must appear|-> <ID that must not appear|->
check() {
  name=$1; want=$2; must=$3; mustnot=$4
  out=$( cd "$T" && $PY scripts/nohell-check.py --base HEAD 2>&1 ); rc=$?
  ok=1
  # A traceback also exits 1, the same as "a blocking rule hit" => a case expecting 1 would pass
  # while the tool is broken. It really happened: keep.append() got too few values and 6 cases still said ok
  if printf '%s' "$out" | grep -q 'Traceback'; then
    ok=0; why="the tool crashed (Traceback); this is not a check result"
  fi
  [ "$rc" = "$want" ] || { ok=0; why="exit=$rc, expected $want"; }
  if [ "$must" != "-" ] && ! printf '%s' "$out" | grep -q "$must"; then
    ok=0; why="$must not in the report"
  fi
  if [ "$mustnot" != "-" ] && printf '%s' "$out" | grep -q "$mustnot"; then
    ok=0; why="found $mustnot, which must not be there"
  fi
  if [ "$ok" = 1 ]; then
    pass=$((pass+1)); printf 'ok    %s\n' "$name"
  else
    fail=$((fail+1)); printf 'FAIL  %s — %s\n' "$name" "$why"
    printf '%s\n' "$out" | sed 's/^/        /'
  fi
  rm -rf "$T"
}

# 1 — adding NOLOCK to a .sql file must block (SQL-15 = P1)
setup
printf 'SELECT a FROM t WITH (NOLOCK);\n' >> "$T/base.sql"
( cd "$T" && git add -A )
check 'NOLOCK on an added line -> block' 1 'SQL-15' '-'

# 2 — adding SELECT * must block (SQL-05 = P1)
setup
printf 'SELECT * FROM orders;\n' >> "$T/base.sql"
( cd "$T" && git add -A )
check 'SELECT * on an added line -> block' 1 'SQL-05' '-'

# 3 — NOLOCK in a file outside the glob (**/*.sql) must not be reported
setup
printf 'Example in a document: SELECT a FROM t WITH (NOLOCK)\n' > "$T/doc.md"
( cd "$T" && git add -A )
check 'NOLOCK in .md (outside the glob) -> not reported' 0 '-' 'SQL-15'

# 4 — NOLOCK already existed, the diff changes another line: not reported (diff-only does not judge old code)
setup
printf 'SELECT a FROM t WITH (NOLOCK);\n' >> "$T/base.sql"
( cd "$T" && git add -A && git commit -qm "existing NOLOCK" )
printf 'SELECT 2;\n' >> "$T/base.sql"
( cd "$T" && git add -A )
check 'NOLOCK on an old line, another line changed -> not reported' 0 '-' 'SQL-15'

# 5 — allow_comment must exempt (SQL-04 declares nohell-allow: SQL-04)
setup
printf 'EXEC (@sql); -- nohell-allow: SQL-04\n' >> "$T/base.sql"
( cd "$T" && git add -A )
check 'allow_comment exempts SQL-04' 0 '-' 'SQL-04'
setup
printf 'EXEC (@sql);\n' >> "$T/base.sql"
( cd "$T" && git add -A )
check 'no allow_comment -> SQL-04 reported' 1 'SQL-04' '-'

# 6 — a multiline rule (SQL-26) must match across lines, not die silently
#     SQL-26 is P2 and gate.block_on = [P1] => the right result is WARN + exit 0, not block
setup
printf 'WHILE (@i < 10)\nBEGIN\n  UPDATE t SET a = 1;\nEND\n' >> "$T/base.sql"
( cd "$T" && git add -A )
check 'multiline SQL-26 matches across lines (P2 -> warn)' 0 'WARN   SQL-26' '-'

# 7 — a pattern that does not compile must exit 2, never be swallowed as 0
setup
$PY - "$T/skills/anti-pattern-check/hell-rules.yaml" <<'PY'
import io, sys
p = sys.argv[1]
s = io.open(p, encoding='utf-8').read()
old = 'pattern: "(?i)(WITH'
i = s.index(old)
j = s.index('"', i + len('pattern: "'))
s = s[:i] + 'pattern: "(?i)(unclosed' + s[j:]
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
PY
printf 'SELECT 3;\n' >> "$T/base.sql"
( cd "$T" && git add -A )
check 'broken pattern -> exit 2 (not swallowed)' 2 'failed to run' '-'

# 7b — skip_comments: a commented-out SELECT * is not reported (SQL-05 declares skip_comments)
setup
printf -- '--SELECT * FROM OldTable;\n' >> "$T/base.sql"
( cd "$T" && git add -A )
check 'skip_comments skips commented-out code' 0 '-' 'SQL-05'

# 7c — but real code with a trailing comment on the same line is still reported (both directions)
setup
printf 'SELECT * FROM Orders; -- real code, not a comment\n' >> "$T/base.sql"
( cd "$T" && git add -A )
check 'skip_comments does not swallow real code with a trailing comment' 1 'SQL-05' '-'

# 8 — .nohellignore must exempt the named file
setup
printf 'base.sql\n' > "$T/.nohellignore"
printf 'SELECT a FROM t WITH (NOLOCK);\n' >> "$T/base.sql"
( cd "$T" && git add -A )
check '.nohellignore exempts the named file' 0 '-' 'SQL-15'

# 9 — .nohellignore must not sweep in files it does not name (both directions)
setup
printf 'other/path.sql\n' > "$T/.nohellignore"
printf 'SELECT a FROM t WITH (NOLOCK);\n' >> "$T/base.sql"
( cd "$T" && git add -A )
check '.nohellignore does not sweep in other files' 1 'SQL-15' '-'

printf '\npassed %d · failed %d\n' "$pass" "$fail"
[ "$fail" = 0 ] || exit 1
